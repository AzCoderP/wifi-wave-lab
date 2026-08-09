"""Real Wi-Fi scanner and analyzer (ethical, read-only).

Platform support:
- Linux: uses `iwlist` / `iw` if available
- Windows: uses `netsh wlan show networks` (limited)
- macOS: uses CoreWLAN via `airport` if available

Returns AP list with RSSI, channel, band, security.
Provides channel congestion analysis and recommendations.
"""

from __future__ import annotations

import platform
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AccessPoint:
    ssid: str
    bssid: str | None = None
    channel: int | None = None
    rssi: int | None = None  # dBm
    security: str | None = None
    band: str | None = None  # "2.4", "5", "6"
    width: str | None = None  # "20", "40", "80", "160"


@dataclass
class ScanResult:
    success: bool
    aps: list[AccessPoint] = field(default_factory=list)
    error: str | None = None
    platform: str = ""
    adapter_info: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "success": self.success,
            "aps": [
                {
                    "ssid": ap.ssid,
                    "bssid": ap.bssid,
                    "channel": ap.channel,
                    "rssi": ap.rssi,
                    "security": ap.security,
                    "band": ap.band,
                    "width": ap.width,
                }
                for ap in self.apis
            ],
            "error": self.error,
            "platform": self.platform,
            "adapter_info": self.adapter_info,
        }


def _run_cmd(cmd: list[str], timeout: int = 15) -> tuple[int, str, str]:
    """Run command and return (returncode, stdout, stderr)."""
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return -1, "", "command not found"
    except subprocess.TimeoutExpired:
        return -2, "", "timeout"
    except Exception as e:
        return -3, "", str(e)


def _classify_band(channel: int | None) -> str | None:
    if channel is None:
        return None
    if 1 <= channel <= 14:
        return "2.4"
    elif 36 <= channel <= 177:
        return "5"
    elif channel >= 1:
        # WiFi 6E channels
        return "6"
    return None


def _scan_linux_iwlist() -> ScanResult:
    """Scan using iwlist (deprecated but widely available)."""
    if not shutil.which("iwlist"):
        return ScanResult(success=False, error="iwlist not found", platform="linux")

    code, out, err = _run_cmd(["sudo", "iwlist", "scanning"])
    if code != 0:
        # Try without sudo (may work in some setups)
        code, out, err = _run_cmd(["iwlist", "scanning"])

    if code != 0 or not out.strip():
        return ScanResult(success=False, error=err or "no scan results", platform="linux")

    aps: list[AccessPoint] = []
    current_ap: dict[str, Any] = {}

    for line in out.split("\n"):
        line = line.strip()
        if "Cell " in line and "Address:" in line:
            if current_ap.get("ssid"):
                aps.append(AccessPoint(**current_ap))
            current_ap = {}
            match = re.search(r"Address:\s*([A-F0-9:]+)", line, re.IGNORECASE)
            if match:
                current_ap["bssid"] = match.group(1)
        elif "ESSID:" in line:
            match = re.search(r'ESSID:"([^"]*)"', line)
            if match:
                current_ap["ssid"] = match.group(1)
        elif "Channel:" in line:
            match = re.search(r"Channel:\s*(\d+)", line)
            if match:
                ch = int(match.group(1))
                current_ap["channel"] = ch
                current_ap["band"] = _classify_band(ch)
        elif "Signal level=" in line or "Quality=" in line:
            # Extract signal level
            match = re.search(r"Signal level=(-?\d+)", line)
            if match:
                current_ap["rssi"] = int(match.group(1))
        elif "Encryption key:" in line:
            current_ap["security"] = "open" if "off" in line.lower() else "enabled"
        elif "IE:" in line or "WPA" in line or "RSN" in line:
            if "WPA3" in line:
                current_ap["security"] = "WPA3"
            elif "WPA2" in line:
                current_ap["security"] = "WPA2"
            elif "WPA" in line:
                current_ap["security"] = "WPA"

    if current_ap.get("ssid"):
        aps.append(AccessPoint(**current_ap))

    return ScanResult(success=True, aps=aps, platform="linux")


def _scan_linux_iw() -> ScanResult:
    """Scan using modern `iw` command."""
    if not shutil.which("iw"):
        return ScanResult(success=False, error="iw not found", platform="linux")

    # Get interface name
    code, out, _ = _run_cmd(["iw", "dev"])
    if code != 0:
        return ScanResult(success=False, error="cannot get interfaces", platform="linux")

    iface_match = re.search(r"Interface\s+(\S+)", out)
    if not iface_match:
        return ScanResult(success=False, error="no wireless interface", platform="linux")

    iface = iface_match.group(1)

    code, out, err = _run_cmd(["sudo", "iw", "dev", iface, "scan"])
    if code != 0:
        code, out, err = _run_cmd(["iw", "dev", iface, "scan"])

    if code != 0 or not out.strip():
        return ScanResult(success=False, error=err or "no scan results", platform="linux")

    aps: list[AccessPoint] = []
    current: dict[str, Any] = {}

    for line in out.split("\n"):
        line = line.strip()
        if line.startswith("BSS "):
            if current.get("ssid"):
                aps.append(AccessPoint(**current))
            current = {"bssid": line.split()[1]}
        elif line.startswith("SSID:"):
            current["ssid"] = line.split(":", 1)[1].strip()
        elif line.startswith("signal:"):
            match = re.search(r"(-?\d+)", line)
            if match:
                current["rssi"] = int(match.group(1))
        elif line.startswith("DS Parameter set: channel"):
            match = re.search(r"channel\s+(\d+)", line)
            if match:
                ch = int(match.group(1))
                current["channel"] = ch
                current["band"] = _classify_band(ch)
        elif "WPA" in line or "RSN" in line:
            if "WPA3" in line:
                current["security"] = "WPA3"
            elif "WPA2" in line:
                current["security"] = "WPA2"
            elif "WPA" in line:
                current["security"] = "WPA"

    if current.get("ssid"):
        aps.append(AccessPoint(**current))

    return ScanResult(success=True, aps=aps, platform="linux")


def _scan_windows_netsh() -> ScanResult:
    """Scan using Windows netsh command."""
    if platform.system() != "Windows":
        return ScanResult(success=False, error="not Windows", platform="windows")

    code, out, err = _run_cmd(["netsh", "wlan", "show", "networks", "mode=Bssid"])
    if code != 0:
        return ScanResult(success=False, error=err or "scan failed", platform="windows")

    aps: list[AccessPoint] = []
    current_ssid = None
    current_bssid = None
    current_channel = None
    current_signal = None
    current_auth = None

    for line in out.split("\n"):
        line = line.strip()
        if line.startswith("SSID "):
            if current_ssid and current_bssid:
                aps.append(
                    AccessPoint(
                        ssid=current_ssid,
                        bssid=current_bssid,
                        channel=current_channel,
                        rssi=current_signal,
                        security=current_auth,
                    )
                )
            match = re.search(r'SSID\s+\d+:\s*(.+)', line)
            if match:
                current_ssid = match.group(1).strip()
            current_bssid = None
            current_channel = None
            current_signal = None
            current_auth = None
        elif line.startswith("BSSID "):
            match = re.search(r'BSSID\s+\d+:\s*([A-F0-9:]+)', line, re.IGNORECASE)
            if match:
                current_bssid = match.group(1)
        elif "Channel" in line:
            match = re.search(r'Channel:\s*(\d+)', line)
            if match:
                current_channel = int(match.group(1))
        elif "Signal" in line:
            match = re.search(r'Signal:\s*(\d+)', line)
            if match:
                # Convert percentage to approximate dBm
                pct = int(match.group(1))
                current_signal = -100 + int(pct * 0.6)  # rough approximation
        elif "Authentication" in line:
            match = re.search(r'Authentication:\s*(.+)', line)
            if match:
                current_auth = match.group(1).strip()

    if current_ssid and current_bssid:
        aps.append(
            AccessPoint(
                ssid=current_ssid,
                bssid=current_bssid,
                channel=current_channel,
                rssi=current_signal,
                security=current_auth,
            )
        )

    return ScanResult(success=True, aps=aps, platform="windows")


def _scan_macos_airport() -> ScanResult:
    """Scan using macOS airport utility."""
    if platform.system() != "Darwin":
        return ScanResult(success=False, error="not macOS", platform="macos")

    # Find airport binary
    airport_paths = [
        "/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport",
        "/usr/local/bin/airport",
    ]
    airport_cmd = None
    for p in airport_paths:
        if shutil.which(p):
            airport_cmd = p
            break

    if not airport_cmd:
        return ScanResult(success=False, error="airport not found", platform="macos")

    code, out, err = _run_cmd(["sudo", airport_cmd, "-s"])
    if code != 0:
        code, out, err = _run_cmd([airport_cmd, "-s"])

    if code != 0 or not out.strip():
        return ScanResult(success=False, error=err or "no results", platform="macos")

    aps: list[AccessPoint] = []
    lines = out.strip().split("\n")[1:]  # skip header

    for line in lines:
        parts = line.split()
        if len(parts) < 5:
            continue
        ssid = parts[0]
        bssid = parts[1] if len(parts) > 1 else None
        rssi = int(parts[2]) if len(parts) > 2 and parts[2].lstrip("-").isdigit() else None
        channel_str = parts[3] if len(parts) > 3 else None
        channel = int(channel_str.split(",")[0]) if channel_str else None

        auth = parts[4] if len(parts) > 4 else None

        aps.append(
            AccessPoint(
                ssid=ssid,
                bssid=bssid,
                channel=channel,
                rssi=rssi,
                security=auth,
                band=_classify_band(channel),
            )
        )

    return ScanResult(success=True, aps=aps, platform="macos")


def scan_wifi() -> ScanResult:
    """Perform Wi-Fi scan based on platform."""
    system = platform.system()

    if system == "Linux":
        # Try modern iw first, fallback to iwlist
        result = _scan_linux_iw()
        if not result.success:
            result = _scan_linux_iwlist()
        return result
    elif system == "Windows":
        return _scan_windows_netsh()
    elif system == "Darwin":
        return _scan_macos_airport()
    else:
        return ScanResult(success=False, error=f"unsupported platform: {system}", platform=system.lower())


def analyze_congestion(aps: list[AccessPoint]) -> dict[str, Any]:
    """Analyze channel congestion from scanned APs."""
    channel_counts: dict[int, int] = {}
    band_counts: dict[str, int] = {"2.4": 0, "5": 0, "6": 0}

    for ap in aps:
        if ap.channel:
            channel_counts[ap.channel] = channel_counts.get(ap.channel, 0) + 1
        if ap.band and ap.band in band_counts:
            band_counts[ap.band] += 1

    # Find least congested channels per band
    best_24 = min((ch for ch in range(1, 15)), key=lambda c: channel_counts.get(c, 0), default=6)
    best_5 = min((ch for ch in [36, 40, 44, 48, 149, 153, 157, 161]), key=lambda c: channel_counts.get(c, 0), default=36)

    recommendations = []
    if band_counts["2.4"] > 5:
        recommendations.append(f"2.4 GHz çox tıxacdır ({band_counts['2.4']} AP). 5 GHz istifadə et.")
    if channel_counts.get(6, 0) > 3:
        recommendations.append(f"Kanal 6 çox istifadə olunur. Kanal {best_24} tövsiyədir.")
    if band_counts["5"] < band_counts["2.4"]:
        recommendations.append("5 GHz daha az tıxaclıdır, sürət üçün uyğundur.")

    return {
        "total_aps": len(aps),
        "band_distribution": band_counts,
        "channel_usage": channel_counts,
        "best_channel_24": best_24,
        "best_channel_5": best_5,
        "recommendations": recommendations,
    }


def run_wifi_analysis() -> dict[str, Any]:
    """Main entry point for Wi-Fi analysis."""
    scan_result = scan_wifi()

    if not scan_result.success:
        return {
            "success": False,
            "error": scan_result.error or "scan failed",
            "platform": scan_result.platform,
            "message": "Wi-Fi skanı uğursuz. Admin icazəsi və ya adapter problemi ola bilər.",
            "fallback_advice": [
                "Router admin panelinə daxil ol (adətən 192.168.1.1).",
                "Wi-Fi Analyzer app (Android) ilə kanal tövsiyələri al.",
                "5 GHz bandına keçməyi nəzərdən keçir.",
            ],
        }

    congestion = analyze_congestion(scan_result.apis) if scan_result.apis else {}

    return {
        "success": True,
        "platform": scan_result.platform,
        "adapter_info": scan_result.adapter_info,
        "access_points": [
            {
                "ssid": ap.ssid,
                "bssid": ap.bssid,
                "channel": ap.channel,
                "rssi": ap.rssi,
                "security": ap.security,
                "band": ap.band,
            }
            for ap in scan_result.apis
        ],
        "total_aps": len(scan_result.apis),
        "congestion_analysis": congestion,
        "recommendations": congestion.get("recommendations", []),
        "ethics_note": "Yalnız passiv skan. Heç bir paket göndərilmir.",
    }
