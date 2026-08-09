"""Speedtest və tarixçi (history) funksiyası."""

from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import speedtest  # type: ignore[import-untyped]


def get_history_path() -> Path:
    """Tarixçe faylının yolunu qaytarır."""
    base = Path(__file__).resolve().parent.parent
    history_dir = base / "data"
    history_dir.mkdir(exist_ok=True)
    return history_dir / "speedtest_history.json"


def load_history() -> List[Dict[str, Any]]:
    """Tarixçəni fayldan yükləyir."""
    path = get_history_path()
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_history(history: List[Dict[str, Any]]) -> None:
    """Tarixçəni fayla saxlayır."""
    path = get_history_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def run_speedtest() -> Dict[str, Any]:
    """
    Speedtest keçirir və nəticəni tarixçəyə əlavə edir.
    Yalnız bu cihazın internet sürətini yoxlayır — etik və təhlükəsiz.
    """
    started = time.perf_counter()
    
    try:
        st = speedtest.Speedtest()
        st.get_best_server()
        
        download_speed = st.download()  # bits per second
        upload_speed = st.upload()      # bits per second
        ping_result = st.results.ping
        
        elapsed = round((time.perf_counter() - started) * 1000, 1)
        
        # Mbps-ə çevir
        download_mbps = round(download_speed / 1_000_000, 2)
        upload_mbps = round(upload_speed / 1_000_000, 2)
        
        result = {
            "success": True,
            "download_mbps": download_mbps,
            "upload_mbps": upload_mbps,
            "ping_ms": ping_result,
            "server": st.results.server.get("name", "Unknown"),
            "isp": st.results.client.get("isp", "Unknown"),
            "timestamp": datetime.now().isoformat(),
            "elapsed_ms": elapsed,
        }
        
        # Tarixçəyə əlavə et
        history = load_history()
        history.append(result)
        
        # Son 50 nəticəni saxla (çox şişməsin)
        if len(history) > 50:
            history = history[-50:]
        
        save_history(history)
        
        return result
        
    except Exception as exc:
        return {
            "success": False,
            "error": str(exc),
            "timestamp": datetime.now().isoformat(),
        }


def get_speedtest_history(limit: int = 10) -> Dict[str, Any]:
    """Son nəticələri qaytarır."""
    history = load_history()
    
    # Ən sonuncudan başlayaraq limit sayda götür
    recent = history[-limit:] if history else []
    
    return {
        "count": len(history),
        "recent": recent,
        "has_data": len(history) > 0,
    }
