<div align="center">

# Quand Partir MCP

**MCP server that answers "when is the best time to visit?" — monthly climate, sea temperature, UV and a travel score for any destination, from your AI assistant.**

[![License: MIT](https://img.shields.io/github/license/manganate006/quand-partir-mcp)](LICENSE)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-brightgreen)
![MCP](https://img.shields.io/badge/MCP-1.0%2B-purple)

**[Installation](#installation) · [Tools](#tools) · [Data](#data-returned) · [Limitations](#limitations) · [🇫🇷 Français](README.fr.md)**

</div>

## Overview

This [MCP](https://modelcontextprotocol.io) server turns [Open-Meteo](https://open-meteo.com/) climate data into a "when to go" answer via **2 tools**. No API key. Ask in natural language:

> **You:** I want beach weather around 26 °C with a warm sea — compare Sardinia, Tenerife and Algarve for September.
>
> **Assistant:** *(calls `compare_destinations`, month = 9)*
> **Tenerife** wins (9/10): 26 °C, sea 23 °C, 8 h sun/day, little rain. Algarve 8/10, Sardinia 7/10 (sea 24 °C but windier).

## Requirements

- **Python ≥ 3.10**
- Any **MCP client** — Claude Code, Claude Desktop, Cursor…

## Installation

```bash
git clone https://github.com/manganate006/quand-partir-mcp
cd quand-partir-mcp
python3 -m venv venv
./venv/bin/pip install "mcp[cli]>=1.0.0" "httpx>=0.27.0"
```

### Claude Code

```bash
claude mcp add quand-partir -- \
  /absolute/path/to/quand-partir-mcp/venv/bin/python \
  /absolute/path/to/quand-partir-mcp/server.py
```

### Claude Desktop / Cursor

Add to `claude_desktop_config.json` (or your client's MCP config):

```json
{
  "mcpServers": {
    "quand-partir": {
      "command": "/absolute/path/to/quand-partir-mcp/venv/bin/python",
      "args": ["/absolute/path/to/quand-partir-mcp/server.py"]
    }
  }
}
```

**No environment variables, no API key needed.**

## Tools

| Tool | Parameters | Description |
|---|---|---|
| `when_to_go` | `destination`, `years?` | Monthly climate for one place (auto-geocoded) |
| `compare_destinations` | `destinations`, `month`, `years?` | Rank several places for a given month |

`years` defaults to `"2022,2023,2024"` (averaged).

## Data Returned

Per month, per destination:

| Field | Unit | Source |
|---|---|---|
| `temp_min_c` / `temp_max_c` | °C | Open-Meteo Historical (ERA5) |
| `rain_mm` / `rain_days` | mm / days ≥ 1 mm | Historical / computed |
| `sunshine_hours` / `daylight_hours` | h/day | Historical |
| `humidity_pct` / `wind_max_kmh` | % / km/h | Historical |
| `sea_temp_c` | °C | Open-Meteo Marine (ERA5-Ocean) |
| `uv_index_max` | 0–11+ | Open-Meteo Climate (CMIP6) |
| `score` / `verdict` | 0–10 / text | Computed (excellent / good / fair / avoid) |

## Examples

- "When is the best time to visit Bali?"
- "Compare Sardinia, Tenerife and the Algarve for September"
- "Is the sea warm enough in Corsica in early June?"

## Limitations

- **Historical, not a forecast** — monthly averages over the selected years (default 2022–2024), not a prediction for a specific date
- **Sea temperature / UV** only where Open-Meteo has coverage (coastal + climate grid)
- **`score` is a heuristic** — a comfort-weighted composite, not an official index; use it to compare, not as an absolute
- Data quality depends on Open-Meteo's ERA5/CMIP6 grids (0.25° resolution)

## Related projects

- [homeexchange-mcp](https://github.com/manganate006/homeexchange-mcp) — HomeExchange platform
- [peoplelikeus-mcp](https://github.com/manganate006/peoplelikeus-mcp) — PeopleLikeUs home exchange
- [google-flights-mcp](https://github.com/manganate006/google-flights-mcp) — Google Flights search

## License

[MIT](LICENSE)
