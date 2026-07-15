# 📡 WiFi Wave Lab

<p align="center">
  <b>Etik ev Wi‑Fi laboratoriyası</b> — dalğa/band təhsili · ağıllı məsləhətçi · lokal self-check · AI troubleshooting<br/>
  by <b>Polad</b> · Python · FastAPI
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-async-009688?logo=fastapi&logoColor=white" />
  <img alt="Ethics" src="https://img.shields.io/badge/Ethics-No%20hacking-success" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green" />
</p>

> **README hook:** *Understand Wi‑Fi waves, fix your home network, and ask an ethical AI advisor — without any hacking tools.*

---

## Niyə bu repo?

Çox “Wi‑Fi tool” GitHub-da **boz zona**ya gedir. Bu layihə əksinə:

- **Təhsil** (2.4 / 5 / 6 GHz, Wi‑Fi 6/6E/7)
- **Praktiki məsləhət** (ev profilinə görə)
- **Təhlükəsiz self-check** (yalnız öz maşınının internet yolu)
- **Chatbot** (FAQ + optional LLM)

Portfolio + Fiverr demo + gələcək mesh/AI network məhsullarına yol.

---

## Xüsusiyyətlər

| Modul | Nə edir |
|--------|---------|
| Band explorer | 2.4 / 5 / 6 GHz izahı |
| Home advisor | Otaq, divar, cihaz → band/mesh/upgrade |
| Self-check | Ping + DNS (lokal, etik) |
| Assistant | FAQ və ya AI API |
| Docs | `docs/WIFI_RESEARCH_AZ.md` araşdırma |

---

## Tez start

```bash
git clone https://github.com/AzCoderP/wifi-wave-lab.git
cd wifi-wave-lab
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
copy .env.example .env
python -m app.main
```

Aç: **http://127.0.0.1:8010**

API docs: http://127.0.0.1:8010/docs

---

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | status |
| GET | `/api/bands` | band + generation knowledge |
| GET | `/api/faq` | FAQ + ethics |
| POST | `/api/advice` | home profile → recommendation |
| POST | `/api/selfcheck` | local connectivity check |
| POST | `/api/chat` | assistant |

### Advice nümunəsi

```bash
curl -X POST http://127.0.0.1:8010/api/advice ^
  -H "Content-Type: application/json" ^
  -d "{\"rooms\":4,\"floors\":1,\"thick_walls\":true,\"device_count\":15,\"main_use\":\"streaming\",\"apartment_dense\":true}"
```

---

## Struktur

```
wifi-wave-lab/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── core/
│   │   ├── knowledge.py
│   │   ├── advisor.py
│   │   ├── selfcheck.py
│   │   └── assistant.py
│   └── web/
├── data/wifi_knowledge.json
├── docs/WIFI_RESEARCH_AZ.md
├── tests/
└── README.md
```

---

## Etika (vacib)

✅ Öz şəbəkən / öyrənmə  
✅ Best practice və təhsil  
❌ Cracking, deauth, icazəsiz skan, malware  

---

## Fiverr / gələcək

- Demo: müştəriyə “home Wi‑Fi audit chatbot” göstər
- Custom FAQ: restoran / ofis / yataqxana
- Sonra: mesh planner, ticket bot, Zabbix/Grafana izah botu

**Contact:** trendylanep007@gmail.com

---

## Test

```bash
pytest -q
```

## License

MIT © Polad
