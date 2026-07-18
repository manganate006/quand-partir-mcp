<div align="center">

# Quand Partir MCP

**Serveur MCP qui répond à « quand partir ? » — climat mensuel, température de l'eau, UV et un score de voyage pour n'importe quelle destination, depuis votre assistant IA.**

[![License: MIT](https://img.shields.io/github/license/manganate006/quand-partir-mcp)](LICENSE)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-brightgreen)
![MCP](https://img.shields.io/badge/MCP-1.0%2B-purple)

**[Installation](#installation) · [Outils](#outils) · [Données](#données-renvoyées) · [Limites](#limites) · [🇬🇧 English](README.md)**

</div>

## Aperçu

Ce serveur [MCP](https://modelcontextprotocol.io) transforme les données climatiques d'[Open-Meteo](https://open-meteo.com/) en une réponse « quand partir » via **2 outils**. Pas de clé API. Vous demandez en langage naturel :

> **Vous :** Je veux une météo de plage autour de 26 °C avec une mer chaude — compare la Sardaigne, Tenerife et l'Algarve pour septembre.
>
> **Assistant :** *(appelle `compare_destinations`, mois = 9)*
> **Tenerife** gagne (9/10) : 26 °C, mer 23 °C, 8 h de soleil/jour, peu de pluie. Algarve 8/10, Sardaigne 7/10 (mer à 24 °C mais plus de vent).

## Prérequis

- **Python ≥ 3.10**
- Un **client compatible MCP** — Claude Code, Claude Desktop, Cursor…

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
  /chemin/absolu/vers/quand-partir-mcp/venv/bin/python \
  /chemin/absolu/vers/quand-partir-mcp/server.py
```

### Claude Desktop / Cursor

Ajoutez à `claude_desktop_config.json` (ou à la config MCP de votre client) :

```json
{
  "mcpServers": {
    "quand-partir": {
      "command": "/chemin/absolu/vers/quand-partir-mcp/venv/bin/python",
      "args": ["/chemin/absolu/vers/quand-partir-mcp/server.py"]
    }
  }
}
```

**Aucune variable d'environnement, aucune clé API.**

## Outils

| Outil | Paramètres | Description |
|---|---|---|
| `when_to_go` | `destination`, `years?` | Climat mensuel d'un lieu (géocodage auto) |
| `compare_destinations` | `destinations`, `month`, `years?` | Classer plusieurs lieux pour un mois donné |

`years` vaut par défaut `"2022,2023,2024"` (moyenné).

## Données renvoyées

Par mois, par destination :

| Champ | Unité | Source |
|---|---|---|
| `temp_min_c` / `temp_max_c` | °C | Open-Meteo Historical (ERA5) |
| `rain_mm` / `rain_days` | mm / jours ≥ 1 mm | Historical / calculé |
| `sunshine_hours` / `daylight_hours` | h/jour | Historical |
| `humidity_pct` / `wind_max_kmh` | % / km/h | Historical |
| `sea_temp_c` | °C | Open-Meteo Marine (ERA5-Ocean) |
| `uv_index_max` | 0–11+ | Open-Meteo Climate (CMIP6) |
| `score` / `verdict` | 0–10 / texte | Calculé (excellent / good / fair / avoid) |

## Exemples

- « Quand est-ce le meilleur moment pour visiter Bali ? »
- « Compare la Sardaigne, Tenerife et l'Algarve pour septembre »
- « La mer est-elle assez chaude en Corse début juin ? »

## Limites

- **Historique, pas une prévision** — moyennes mensuelles sur les années choisies (défaut 2022–2024), pas une prédiction pour une date précise
- **Température de l'eau / UV** uniquement là où Open-Meteo a une couverture (littoral + grille climatique)
- **`score` est une heuristique** — un composite pondéré par le confort, pas un indice officiel ; à utiliser pour comparer, pas en absolu
- La qualité dépend des grilles ERA5/CMIP6 d'Open-Meteo (résolution 0,25°)

## Projets associés

- [homeexchange-mcp](https://github.com/manganate006/homeexchange-mcp) — plateforme HomeExchange
- [peoplelikeus-mcp](https://github.com/manganate006/peoplelikeus-mcp) — échange de maisons PeopleLikeUs
- [google-flights-mcp](https://github.com/manganate006/google-flights-mcp) — recherche Google Flights

## Licence

[MIT](LICENSE)
