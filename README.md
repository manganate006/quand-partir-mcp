<a name="english"></a>

---

[English](#english) &nbsp;|&nbsp; [Français](#français)

---

# Quand Partir MCP Server

![Python](https://img.shields.io/badge/python-%3E%3D3.10-brightgreen)
![MCP](https://img.shields.io/badge/MCP-1.0%2B-purple)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

A **Model Context Protocol (MCP)** server that answers the question: **when is the best time to visit a destination?**

Monthly climate data for any place on Earth — temperature, rain, sunshine, sea temperature, UV index, and a travel score.

No API key needed. Uses [Open-Meteo](https://open-meteo.com/) free APIs.

---

## Features

- **2 MCP tools**: single destination analysis + multi-destination comparison
- Monthly climate averages over multiple years (default: 2022–2024)
- **10 data points per month**: temp min/max, rain (mm + days), sunshine hours, daylight hours, humidity, wind, sea temperature, UV index
- **Travel score** (0–10) with verdict: excellent / good / fair / avoid
- **Sea temperature** for coastal destinations (Open-Meteo Marine API)
- **UV index** from climate projections
- Auto-geocoding: just type the place name
- No API key — 100% free Open-Meteo APIs

---

## Quick Start

```bash
git clone https://github.com/manganate006/quand-partir-mcp
cd quand-partir-mcp
python3 -m venv venv
./venv/bin/pip install "mcp[cli]>=1.0.0" "httpx>=0.27.0"
```

---

## Configuration

```json
{
  "mcpServers": {
    "quand-partir": {
      "type": "stdio",
      "command": "/path/to/quand-partir-mcp/venv/bin/python",
      "args": ["/path/to/quand-partir-mcp/server.py"]
    }
  }
}
```

No environment variables needed.

---

## Tools (2)

### `when_to_go`

Get monthly climate data for a destination.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `destination` | string | required | Place name (e.g. "Bali", "Sardinia", "Tenerife") |
| `years` | string | `"2022,2023,2024"` | Years to average over |

### `compare_destinations`

Compare multiple destinations for a specific month.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `destinations` | string | required | Comma-separated places (e.g. "Sardinia, Tenerife, Algarve") |
| `month` | int | required | Month number (1–12) |
| `years` | string | `"2022,2023,2024"` | Years to average over |

---

## Data Returned

For each month:

| Field | Unit | Source |
|-------|------|--------|
| `temp_min_c` / `temp_max_c` | °C | Open-Meteo Historical |
| `rain_mm` | mm total | Open-Meteo Historical |
| `rain_days` | days (>=1mm) | Computed |
| `sunshine_hours` | hours/day | Open-Meteo Historical |
| `daylight_hours` | hours/day | Open-Meteo Historical |
| `humidity_pct` | % | Open-Meteo Historical (hourly) |
| `wind_max_kmh` | km/h | Open-Meteo Historical |
| `sea_temp_c` | °C | Open-Meteo Marine |
| `uv_index_max` | 0–11+ | Open-Meteo Climate |
| `score` | 0–10 | Computed |
| `verdict` | text | excellent / good / fair / avoid |

---

## Data Sources

All data from [Open-Meteo](https://open-meteo.com/) free APIs:

- **Historical Weather**: ERA5 reanalysis (1940–present), 0.25° resolution
- **Marine**: ERA5-Ocean sea surface temperature (1940–present)
- **Climate**: CMIP6 projections for UV index
- **Geocoding**: Open-Meteo Geocoding API

---

## Related Projects

- [homeexchange-mcp](https://github.com/manganate006/homeexchange-mcp) — MCP server for HomeExchange platform
- [peoplelikeus-mcp](https://github.com/manganate006/peoplelikeus-mcp) — MCP server for PeopleLikeUs home exchange
- [google-flights-mcp](https://github.com/manganate006/google-flights-mcp) — MCP server for Google Flights search

---

## License

MIT

---
---

<a name="français"></a>

[English](#english) &nbsp;|&nbsp; [Français](#français)

---

# Quand Partir MCP Server

![Python](https://img.shields.io/badge/python-%3E%3D3.10-brightgreen)
![MCP](https://img.shields.io/badge/MCP-1.0%2B-purple)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

Un serveur **Model Context Protocol (MCP)** qui répond à la question : **quand partir en voyage ?**

Données climatiques mensuelles pour n'importe quel endroit sur Terre — température, pluie, ensoleillement, température de l'eau, indice UV et un score de voyage.

Pas de clé API. Utilise les APIs gratuites [Open-Meteo](https://open-meteo.com/).

---

## Fonctionnalités

- **2 outils MCP** : analyse d'une destination + comparaison multi-destinations
- Moyennes climatiques sur plusieurs années (défaut : 2022–2024)
- **10 données par mois** : temp min/max, pluie (mm + jours), ensoleillement, durée du jour, humidité, vent, température de l'eau, indice UV
- **Score de voyage** (0–10) avec verdict : excellent / good / fair / avoid
- **Température de l'eau** pour les destinations côtières (API Marine Open-Meteo)
- **Indice UV** depuis les projections climatiques
- Géocodage automatique : tapez simplement le nom du lieu
- Pas de clé API — APIs Open-Meteo 100% gratuites

---

## Démarrage rapide

```bash
git clone https://github.com/manganate006/quand-partir-mcp
cd quand-partir-mcp
python3 -m venv venv
./venv/bin/pip install "mcp[cli]>=1.0.0" "httpx>=0.27.0"
```

---

## Outils (2)

### `when_to_go`

| Paramètre | Type | Défaut | Description |
|-----------|------|--------|-------------|
| `destination` | string | requis | Nom du lieu (ex : "Bali", "Sardaigne", "Tenerife") |
| `years` | string | `"2022,2023,2024"` | Années à moyenner |

### `compare_destinations`

| Paramètre | Type | Défaut | Description |
|-----------|------|--------|-------------|
| `destinations` | string | requis | Lieux séparés par virgule |
| `month` | int | requis | Numéro du mois (1–12) |

---

## Projets associés

- [homeexchange-mcp](https://github.com/manganate006/homeexchange-mcp) — Serveur MCP pour HomeExchange
- [peoplelikeus-mcp](https://github.com/manganate006/peoplelikeus-mcp) — Serveur MCP pour PeopleLikeUs
- [google-flights-mcp](https://github.com/manganate006/google-flights-mcp) — Serveur MCP pour Google Flights

---

## Licence

MIT
