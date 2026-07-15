from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


class WifiKnowledge:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.data: dict[str, Any] = {}
        self.reload()

    def reload(self) -> None:
        self.data = json.loads(self.path.read_text(encoding="utf-8"))

    @property
    def bands(self) -> list[dict]:
        return self.data.get("bands", [])

    @property
    def generations(self) -> list[dict]:
        return self.data.get("generations", [])

    @property
    def faq(self) -> list[dict]:
        return self.data.get("faq", [])

    @property
    def ethics(self) -> list[str]:
        return self.data.get("ethics", [])

    def search_faq(self, query: str, limit: int = 3) -> list[dict]:
        tokens = set(re.findall(r"[a-zA-Z0-9əöüğışçА-Яа-я]+", query.lower()))
        if not tokens:
            return self.faq[:limit]
        scored: list[tuple[float, dict]] = []
        for item in self.faq:
            hay = f"{item['q']} {item['a']}".lower()
            score = sum(1.0 for t in tokens if t in hay)
            if score:
                scored.append((score, item))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [i for _, i in scored[:limit]] or self.faq[:1]
