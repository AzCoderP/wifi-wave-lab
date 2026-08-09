"""Tests for WiFi scanner module."""

import pytest
from app.core.wifi_scanner import (
    AccessPoint,
    ScanResult,
    _classify_band,
    analyze_congestion,
)


def test_classify_band():
    """Test band classification from channel numbers."""
    assert _classify_band(1) == "2.4"
    assert _classify_band(6) == "2.4"
    assert _classify_band(11) == "2.4"
    assert _classify_band(14) == "2.4"
    assert _classify_band(36) == "5"
    assert _classify_band(40) == "5"
    assert _classify_band(149) == "5"
    assert _classify_band(177) == "5"
    assert _classify_band(None) is None
    assert _classify_band(0) is None


def test_access_point_dataclass():
    """Test AccessPoint dataclass creation."""
    ap = AccessPoint(
        ssid="TestNetwork",
        bssid="AA:BB:CC:DD:EE:FF",
        channel=6,
        rssi=-65,
        security="WPA2",
        band="2.4",
    )
    assert ap.ssid == "TestNetwork"
    assert ap.bssid == "AA:BB:CC:DD:EE:FF"
    assert ap.channel == 6
    assert ap.rssi == -65
    assert ap.security == "WPA2"
    assert ap.band == "2.4"


def test_scan_result_to_dict():
    """Test ScanResult serialization."""
    aps = [
        AccessPoint(ssid="Net1", channel=6, rssi=-70, band="2.4"),
        AccessPoint(ssid="Net2", channel=36, rssi=-60, band="5"),
    ]
    result = ScanResult(success=True, aps=aps, platform="linux")
    
    d = result.to_dict()
    assert d["success"] is True
    assert len(d["aps"]) == 2
    assert d["platform"] == "linux"
    assert d["aps"][0]["ssid"] == "Net1"
    assert d["aps"][1]["band"] == "5"


def test_analyze_congestion_empty():
    """Test congestion analysis with no APs."""
    result = analyze_congestion([])
    assert result["total_aps"] == 0
    assert result["band_distribution"]["2.4"] == 0
    assert result["band_distribution"]["5"] == 0
    assert result["best_channel_24"] == 6  # default
    assert result["best_channel_5"] == 36  # default


def test_analyze_congestion_single_band():
    """Test congestion analysis with 2.4 GHz APs only."""
    aps = [
        AccessPoint(ssid=f"Net{i}", channel=6, rssi=-70, band="2.4")
        for i in range(8)
    ]
    result = analyze_congestion(aps)
    
    assert result["total_aps"] == 8
    assert result["band_distribution"]["2.4"] == 8
    assert result["band_distribution"]["5"] == 0
    assert result["channel_usage"][6] == 8
    assert len(result["recommendations"]) > 0
    assert any("2.4 GHz çox tıxacdır" in r for r in result["recommendations"])


def test_analyze_congestion_mixed_bands():
    """Test congestion analysis with mixed bands."""
    aps = [
        AccessPoint(ssid="Net1", channel=6, rssi=-70, band="2.4"),
        AccessPoint(ssid="Net2", channel=11, rssi=-65, band="2.4"),
        AccessPoint(ssid="Net3", channel=36, rssi=-60, band="5"),
        AccessPoint(ssid="Net4", channel=40, rssi=-55, band="5"),
    ]
    result = analyze_congestion(aps)
    
    assert result["total_aps"] == 4
    assert result["band_distribution"]["2.4"] == 2
    assert result["band_distribution"]["5"] == 2
    assert result["channel_usage"][6] == 1
    assert result["channel_usage"][36] == 1


def test_analyze_congestion_recommendations():
    """Test that recommendations are generated correctly."""
    # Heavy 2.4 GHz congestion
    aps_24_heavy = [
        AccessPoint(ssid=f"Net{i}", channel=6, rssi=-70, band="2.4")
        for i in range(10)
    ]
    result = analyze_congestion(aps_24_heavy)
    
    assert any("2.4 GHz çox tıxacdır" in r for r in result["recommendations"])
    assert any("Kanal 6 çox istifadə olunur" in r for r in result["recommendations"])
