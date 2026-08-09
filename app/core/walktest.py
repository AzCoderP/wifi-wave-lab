"""
Real Walktest Module - Faktiki Wi-Fi Ölçmələri
İstifadəçi otaqda gəzərək müxtəlif nöqtələrdə real siqnal gücünü (RSSI) qeyd edir.
"""
import json
import os
import subprocess
import platform
import re
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
WALKTEST_FILE = DATA_DIR / "walktest_history.json"

class WalktestSession:
    def __init__(self):
        self.measurements: List[Dict] = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
    def get_current_wifi_signal(self) -> Optional[int]:
        """
        Cihazın hazırda bağlı olduğu Wi-Fi şəbəkəsinin signal gücünü (RSSI) alır.
        Qaytarır: dBm mənfisi ədəd (məs: -65) və ya None (xəta olarsa).
        """
        system = platform.system()
        try:
            if system == "Linux":
                # Linux: iwconfig və ya iw
                try:
                    result = subprocess.run(
                        ["iw", "dev", "wlan0", "link"], 
                        capture_output=True, text=True, timeout=5
                    )
                    if result.returncode == 0:
                        match = re.search(r"signal:\s+(-?\d+)\s+dBm", result.stdout)
                        if match:
                            return int(match.group(1))
                except:
                    pass
                # Fallback: iwconfig
                try:
                    result = subprocess.run(
                        ["iwconfig"], capture_output=True, text=True, timeout=5
                    )
                    match = re.search(r"Signal level=(-?\d+)", result.stdout)
                    if match:
                        return int(match.group(1))
                except:
                    pass
                    
            elif system == "Darwin":  # macOS
                # macOS: networksetup və ya AirPort utility
                try:
                    result = subprocess.run(
                        ["/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport", "-I"],
                        capture_output=True, text=True, timeout=5
                    )
                    match = re.search(r"agrCtlRSSI:\s+(-?\d+)", result.stdout)
                    if match:
                        return int(match.group(1))
                except:
                    pass

            elif system == "Windows":
                # Windows: netsh wlan show interfaces
                try:
                    result = subprocess.run(
                        ["netsh", "wlan", "show", "interfaces"],
                        capture_output=True, text=True, timeout=5, encoding='utf-8', errors='ignore'
                    )
                    match = re.search(r"Signal\s*:\s+(\d+)%", result.stdout)
                    if match:
                        percent = int(match.group(1))
                        # Faizi təxmini dBm-ə çevirmə (standart konversiya)
                        # 100% ~= -30dBm, 0% ~= -90dBm
                        if percent >= 70:
                            return -30 - ((100 - percent) * 0.3)
                        elif percent >= 30:
                            return -50 - ((70 - percent) * 0.5)
                        else:
                            return -70 - ((30 - percent) * 0.6)
                except:
                    pass
            
            return None
        except Exception as e:
            print(f"Walktest Error: {e}")
            return None

    def add_measurement(self, x: float, y: float, custom_rssi: Optional[int] = None) -> Dict:
        """
        Koordinatları və siqnal gücünü qeyd edir.
        Əgər custom_rssi verilməyibsə, sistem avtomatik oxumağa çalışır.
        """
        rssi = custom_rssi
        auto_detected = False
        
        if rssi is None:
            rssi = self.get_current_wifi_signal()
            auto_detected = True
            
        if rssi is None:
            # Əgər avtomatik oxuma alınmazsa, istifadəçidən soruşmaq üçün UI tərəfdə placeholder istifadə olunur
            # Burada test məqsədli default dəyər qaytarmırıq, None qaytarırıq ki, UI xəbərdarlıq etsin.
            pass

        measurement = {
            "x": x,
            "y": y,
            "rssi": rssi,
            "timestamp": datetime.now().isoformat(),
            "auto_detected": auto_detected
        }
        
        if rssi is not None:
            self.measurements.append(measurement)
            
        return measurement

    def save_session(self):
        """Sessiyanı JSON fayla yadda saxlayır."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        
        history = []
        if WALKTEST_FILE.exists():
            try:
                with open(WALKTEST_FILE, "r") as f:
                    history = json.load(f)
            except:
                history = []
        
        session_data = {
            "session_id": self.session_id,
            "measurements": self.measurements,
            "created_at": datetime.now().isoformat()
        }
        
        history.append(session_data)
        # Son 20 sessiyanı saxla
        history = history[-20:]
        
        with open(WALKTEST_FILE, "w") as f:
            json.dump(history, f, indent=2)
            
        return session_data

    def get_interpolated_heatmap(self, width: int = 100, height: int = 100, resolution: int = 5) -> List[List[Dict]]:
        """
        Ölçülən nöqtələr əsasında Inverse Distance Weighting (IDW) alqoritmi ilə
        bütün otaq üçün heatmap yaradır.
        """
        if not self.measurements:
            return []
            
        grid = []
        step = resolution
        
        for y in range(0, height, step):
            row = []
            for x in range(0, width, step):
                estimated_rssi = self._estimate_rssi(x, y)
                row.append({
                    "x": x,
                    "y": y,
                    "rssi": estimated_rssi
                })
            grid.append(row)
        return grid

    def _estimate_rssi(self, x: float, y: float) -> Optional[float]:
        """IDW alqoritmi ilə nöqtənin siqnalını təxmin edir."""
        if not self.measurements:
            return None
            
        total_weight = 0
        weighted_sum = 0
        
        for m in self.measurements:
            if m['rssi'] is None:
                continue
                
            dx = x - m['x']
            dy = y - m['y']
            dist = (dx**2 + dy**2)**0.5
            
            if dist == 0:
                return float(m['rssi'])
                
            # Tərs məsafə çəkisi (uzaqlaşdıqca təsir azalır)
            weight = 1.0 / (dist**2)
            weighted_sum += m['rssi'] * weight
            total_weight += weight
            
        if total_weight == 0:
            return None
            
        return weighted_sum / total_weight

# Singleton instance
_active_session = WalktestSession()

def get_active_session() -> WalktestSession:
    return _active_session
