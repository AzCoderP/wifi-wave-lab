"""Rule-based home Wi-Fi recommender (educational, no RF hacking)."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


@dataclass
class HomeProfile:
    rooms: int = 3
    floors: int = 1
    thick_walls: bool = False
    device_count: int = 10
    main_use: str = "mixed"  # streaming | gaming | work | iot | mixed
    has_wifi6e_devices: bool = False
    apartment_dense: bool = True  # qonşu çoxluğu


@dataclass
class Advice:
    primary_band: str
    secondary_band: str
    generation_suggest: str
    router_placement: list[str]
    channel_tips: list[str]
    upgrade_path: list[str]
    score: int
    summary_az: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def recommend(profile: HomeProfile) -> Advice:
    score = 70
    tips_place = [
        "Routeri evin mərkəzinə yaxın, açıq rəfdə saxla (şkaf/döşəmə deyil).",
        "Mikrodalğalı soba və qalın metal səthlərdən uzaq tut.",
        "Antenna varsa, birini dik, digərini bir az bucaqda sına.",
    ]
    channel_tips = [
        "2.4 GHz: mümkün qədər 1, 6 və ya 11 (20 MHz) — üst-üstə düşməni azaldır.",
        "5/6 GHz: router-in avtomatik kanalı çox vaxt yaxşıdır; problem olanda əl ilə sına.",
        "Yalnız öz router admin panelindən konfiq et; başqasının şəbəkəsinə müdaxilə etmə.",
    ]
    upgrades: list[str] = []

    # Band choice
    if profile.thick_walls or profile.floors >= 2 or profile.rooms >= 5:
        primary = "2.4 GHz (örtüşmə) + 5 GHz (sürət zonasında)"
        secondary = "Mesh və ya access point (böyük sahə)"
        score -= 10
        upgrades.append("Böyük/divarlı ev: mesh (Ethernet backhaul idealdır) düşün.")
        tips_place.append("Hər mərtəbəyə ayrıca access point / mesh node planla.")
    elif profile.main_use in ("gaming", "streaming") and not profile.thick_walls:
        primary = "5 GHz (və ya 6 GHz, cihaz dəstəkləyirsə)"
        secondary = "2.4 GHz IoT üçün ayrı SSID"
        score += 5
    else:
        primary = "5 GHz gündəlik + 2.4 GHz ehtiyat/IoT"
        secondary = "Eyni mənzildə dual-band kifayət edə bilər"

    if profile.apartment_dense:
        channel_tips.insert(
            0,
            "Sıx mənzil: 5/6 GHz tıxacı 2.4-dən az olur — mümkün qədər yüksək banda keç.",
        )
        score -= 5

    if profile.device_count > 20:
        upgrades.append("Wi-Fi 6/6E router: OFDMA çox cihaz üçün səmərəlidir.")
        score -= 5

    if profile.has_wifi6e_devices and profile.apartment_dense:
        generation = "Wi-Fi 6E və ya Wi-Fi 7 (6 GHz təmiz spektrum)"
        upgrades.append("6 GHz bandını yandır; köhnə cihazlar 2.4/5-də qalsın.")
        score += 8
    elif profile.device_count > 12 or profile.main_use in ("gaming", "streaming"):
        generation = "Wi-Fi 6 (minimum müasir seçim)"
        upgrades.append("Wi-Fi 5-dirsə, Wi-Fi 6 upgrade böyük rahatlıq gətirir.")
    else:
        generation = "Yaxşı konfiqurasiya olunmuş Wi-Fi 5/6 — əvvəl yerləşdirməni düzəlt"
        upgrades.append("Bahalı upgrade-dən əvvəl kabel (Ethernet) kritik cihazlara.")

    if profile.main_use == "gaming":
        upgrades.append("Gaming PC/console üçün mümkünse Ethernet; Wi-Fi-də 5/6 GHz + az bufferbloat.")
        tips_place.append("Oyun cihazını routerə mümkün qədər yaxın saxla.")

    if profile.main_use == "iot":
        upgrades.append("IoT üçün ayrı 2.4 GHz / qonaq VLAN — əsas şəbəkəni təmiz saxla.")

    # Clamp score
    score = max(35, min(95, score))

    summary = (
        f"{profile.rooms} otaq / {profile.floors} mərtəbə profilinə görə: "
        f"əsas diqqət **{primary}**. Nəsil tövsiyəsi: **{generation}**. "
        f"Sağlamlıq skoru (heuristik): **{score}/100** — bu RF ölçüsü deyil, "
        f"konfiqurasiya məsləhəti skorudur."
    )

    return Advice(
        primary_band=primary,
        secondary_band=secondary,
        generation_suggest=generation,
        router_placement=tips_place,
        channel_tips=channel_tips,
        upgrade_path=upgrades,
        score=score,
        summary_az=summary,
    )
