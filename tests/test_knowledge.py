from pathlib import Path

from app.core.knowledge import WifiKnowledge

PATH = Path(__file__).resolve().parents[1] / "data" / "wifi_knowledge.json"


def test_bands_loaded():
    k = WifiKnowledge(PATH)
    assert len(k.bands) >= 3
    assert len(k.faq) >= 4


def test_faq_search():
    k = WifiKnowledge(PATH)
    hits = k.search_faq("2.4 yoxsa 5 GHz")
    assert hits
