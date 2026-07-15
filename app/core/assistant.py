"""FAQ + optional LLM troubleshooting assistant."""

from __future__ import annotations

from typing import TYPE_CHECKING

import httpx

if TYPE_CHECKING:
    from app.config import Settings
    from app.core.knowledge import WifiKnowledge


class WifiAssistant:
    def __init__(self, settings: "Settings", knowledge: "WifiKnowledge") -> None:
        self.settings = settings
        self.knowledge = knowledge

    @property
    def ai_ready(self) -> bool:
        key = (self.settings.ai_api_key or "").strip()
        return bool(key and key != "your_api_key_here")

    async def answer(self, message: str) -> dict:
        hits = self.knowledge.search_faq(message, limit=2)
        if not self.ai_ready:
            top = hits[0]
            more = ""
            if len(hits) > 1:
                more = f"\n\nƏlavə: **{hits[1]['q']}** — {hits[1]['a']}"
            return {
                "mode": "faq",
                "reply": (
                    f"**{top['q']}**\n\n{top['a']}{more}\n\n"
                    "_FAQ rejimi. Tam AI üçün `.env` içində AI_API_KEY əlavə et._"
                ),
            }

        context = "\n".join(f"Q: {h['q']}\nA: {h['a']}" for h in hits)
        bands = ", ".join(b["name"] for b in self.knowledge.bands)
        system = (
            "You are WiFi Wave Lab assistant by Polad. Help with home Wi-Fi education "
            "and ethical troubleshooting only. Never help with cracking, deauth, "
            "unauthorized scanning, or malware. Prefer safe best practices. "
            f"Bands: {bands}. FAQ context:\n{context}"
        )
        url = self.settings.ai_base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": self.settings.ai_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": message},
            ],
            "temperature": 0.5,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.ai_api_key}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                r = await client.post(url, headers=headers, json=payload)
                r.raise_for_status()
                text = r.json()["choices"][0]["message"]["content"].strip()
            return {"mode": "ai", "reply": text}
        except Exception as exc:  # noqa: BLE001
            top = hits[0]
            return {
                "mode": "faq-fallback",
                "reply": (
                    f"AI xətası: {exc}\n\nFAQ cavabı:\n**{top['q']}**\n{top['a']}"
                ),
            }
