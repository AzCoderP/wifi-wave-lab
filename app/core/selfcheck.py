"""Local-only connectivity self-check (own machine / public DNS). Ethical."""

from __future__ import annotations

import platform
import socket
import subprocess
import time
from typing import Any


def _ping_host(host: str, count: int = 2) -> dict[str, Any]:
    system = platform.system().lower()
    if system == "windows":
        cmd = ["ping", "-n", str(count), host]
    else:
        cmd = ["ping", "-c", str(count), host]
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=12,
            creationflags=subprocess.CREATE_NO_WINDOW if system == "windows" else 0,
        )
        ms = round((time.perf_counter() - started) * 1000 / max(count, 1), 1)
        ok = proc.returncode == 0
        return {
            "host": host,
            "ok": ok,
            "approx_roundtrip_ms": ms if ok else None,
            "detail": "reachable" if ok else "unreachable or filtered",
        }
    except Exception as exc:  # noqa: BLE001
        return {"host": host, "ok": False, "approx_roundtrip_ms": None, "detail": str(exc)}


def _dns_lookup(name: str) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        infos = socket.getaddrinfo(name, 443, proto=socket.IPPROTO_TCP)
        ms = round((time.perf_counter() - started) * 1000, 1)
        addrs = sorted({i[4][0] for i in infos})[:5]
        return {"name": name, "ok": True, "ms": ms, "addresses": addrs}
    except Exception as exc:  # noqa: BLE001
        return {"name": name, "ok": False, "ms": None, "error": str(exc)}


def run_self_check() -> dict[str, Any]:
    """
    Checks only generic internet path from THIS computer.
    Does not scan Wi-Fi neighbors or attack anything.
    """
    pings = [
        _ping_host("1.1.1.1"),
        _ping_host("8.8.8.8"),
    ]
    dns = [
        _dns_lookup("cloudflare.com"),
        _dns_lookup("example.com"),
    ]
    ok_ping = sum(1 for p in pings if p["ok"])
    ok_dns = sum(1 for d in dns if d["ok"])

    if ok_ping == 0 and ok_dns == 0:
        verdict = "offline_or_blocked"
        advice = [
            "Kabel/Wi-Fi bağlıdırmı yoxla.",
            "Routeri restart et (30 saniyə elektrikdən ayır).",
            "Telefon hotspot ilə müqayisə et — problem ISP-də ola bilər.",
        ]
    elif ok_ping < len(pings) or ok_dns < len(dns):
        verdict = "partial"
        advice = [
            "Qismən bağlantı: DNS və ya firewall məhdudiyyəti ola bilər.",
            "Router DNS-i 1.1.1.1 / 8.8.8.8 ilə sına (öz şəbəkəndə).",
            "VPN/antivirus şəbəkə filtrini müvəqqəti yoxla.",
        ]
    else:
        verdict = "healthy_path"
        advice = [
            "İnternet yolu əsasən sağlam görünür.",
            "Wi-Fi yavaşdırsa: band (5/6 GHz), router yeri, tıxac kanalları yoxla.",
            "Kritik iş üçün Ethernet hələ də qızıl standartdır.",
        ]

    return {
        "verdict": verdict,
        "pings": pings,
        "dns": dns,
        "advice": advice,
        "ethics_note": "Yalnız bu cihazın ümumi internet yolu yoxlanılır — qonşu Wi-Fi skanı yoxdur.",
    }
