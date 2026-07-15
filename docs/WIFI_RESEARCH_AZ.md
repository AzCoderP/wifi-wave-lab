# Wi‑Fi / Wireless qısa araşdırma (portfolio qeydi)

> Təhsil məqsədlidir. RF “hacking”, cracking və ya icazəsiz skan **yoxdur**.

## 1. Dalğa nədir (sadə model)

Wi‑Fi radio frekans (RF) dalğaları ilə işləyir. Router məlumatı **modulyasiya** edib antena ilə göndərir; cihaz qəbul edib yenidən rəqəmsal paketə çevirir.

- **Aşağı frekans (2.4 GHz):** ümumən **daha yaxşı divar keçidi** və məsafə, amma spektrum **daha tıxaclı** (Bluetooth, mikrodalğalı soba, qonşu routerlər).
- **Yüksək frekans (5 / 6 GHz):** **daha çox spektrum / sürət potensialı**, amma **məsafə və divar** daha sərt cəzalandırır.

Bu “fizika trade-off” — marketing deyil, real mühəndislik kompromisi.

## 2. Band cədvəli (ev konteksti)

| Band | Güclü tərəf | Zəif tərəf | Tipik istifadə |
|------|-------------|------------|----------------|
| 2.4 GHz | Örtüşmə, IoT | Tıxac, aşağı tutum | Ağıllı ev, uzaq otaq |
| 5 GHz | Sürət, daha az tıxac | Divar/məsafə | Streaming, iş, oyun (yaxın) |
| 6 GHz (6E/7) | Təmiz spektrum, tutum | Qısa məsafə, cihaz tələb edir | Sıx mənzil, yeni cihazlar |

## 3. Nəsillər (qısa)

| Ad | Standart (ümumi) | Əsas fikir |
|----|------------------|------------|
| Wi‑Fi 5 | 802.11ac | 5 GHz dövrünün “klassiki” |
| Wi‑Fi 6 | 802.11ax | Çox cihaz səmərəliliyi (OFDMA və s.) |
| Wi‑Fi 6E | 802.11ax + 6 GHz | 6 GHz “təmiz yol” |
| Wi‑Fi 7 | 802.11be | Daha geniş kanal, yüksək modulyasiya, multi-link ideyaları |

Market rəqəmləri (məs. “46 Gbps”) **laboratoriya/maksimum** şərait üçündür; evdə real throughput həmişə aşağıdır.

## 4. Kanal (etik baxış)

- 2.4 GHz-də ev şəraitində tez-tez **1 / 6 / 11** (20 MHz) müzakirə olunur — üst-üstə düşməni azaltmaq üçün.
- 5/6 GHz-də **daha çox kanal** var; avtomatik seçim çox vaxt yaxşıdır.
- **Yalnız öz router admin paneli** və ya icazəli mühit. Başqasının şəbəkəsinə müdaxilə etmə.

## 5. Evdə ən böyük qazanc (bahalı hardware-dən əvvəl)

1. Router **mərkəz / açıq yer**
2. Kritik cihazlara **Ethernet**
3. IoT-i **2.4 / qonaq** şəbəkəsinə ayırmaq
4. **WPA3/WPA2-AES**, güclü parol, firmware update
5. Böyük evdə **mesh** (mümkünsə wired backhaul)

## 6. Bu lab-ın sərhədi

WiFi Wave Lab:

- öyrədir (band/nəsil/best practice)
- profilə görə **heuristik məsləhət** verir
- **lokal ping/DNS self-check** edir

**Etmir:** qonşu şəbəkə hücumu, deauth, password cracking, qanunsuz monitoring.

## 7. Mənbə istiqamətləri (oxu)

- IEEE 802.11 ailəsi (ax/be) rəsmi / vendor whitepaper-ləri
- Cisco / Wi-Fi Alliance izah materialları (6 vs 6E vs 7)
- Router vendor docs (kanal, band steering, mesh)

---

**Müəllif qeydi:** Polad — network + AI portfolio xətti üçün təhsil sənədi.
