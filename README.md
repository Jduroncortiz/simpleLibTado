# simpleLibTado

[![CI](https://github.com/Jduroncortiz/simpleLibTado/actions/workflows/ci.yml/badge.svg)](https://github.com/Jduroncortiz/simpleLibTado/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg)](https://www.python.org/)

Lightweight Python client and CLI scripts for retrieving indoor climate telemetry, outdoor weather, and historical daily reports from **Tado Cloud API v2**, built around Tado's **OAuth2 Device Authorization Flow** (`RFC 8628`) with automatic refresh-token rotation.

Designed for self-hosted home-automation dashboards (e.g., Raspberry Pi / CGI / cron pipelines) without heavy framework dependencies—requiring only Python's standard library and `requests`.

---

## Features

- **OAuth2 Device Flow Authentication (`src/auth_manager.py`)** — Interactive one-time browser authorization with automatic `access_token` expiry tracking and `refresh_token` rotation.
- **Unattended Token Keep-Alive (`src/rotate_token.py`)** — Cron-friendly script to proactively rotate refresh tokens on low-traffic deployments.
- **Live Indoor & Outdoor Telemetry** — Query zone temperature & humidity (`src/get_ambient.py`), local outdoor weather & solar intensity (`src/get_weather.py`), or combined JSON payloads for web dashboards (`src/get_dashboard_data.py`).
- **Historical Day Reports** — Retrieve formatted (`src/get_perday.py`, `src/full_ambient.py`) or raw pretty-printed JSON (`src/get_perdayraw.py`) daily time-series reports.
- **Discovery Helpers** — Inspect your Tado account/home IDs (`src/get_home_info.py`) and zone IDs (`src/get_zones.py`).

---

## Quick Start

### 1. Install Dependencies

```bash
git clone https://github.com/Jduroncortiz/simpleLibTado.git
cd simpleLibTado
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Authorize via Tado OAuth2 Device Flow

Run [`src/auth_manager.py`](src/auth_manager.py) once to authenticate with your Tado account:

```bash
python3 src/auth_manager.py
```

Open the verification URL printed in the terminal, sign in to Tado, and approve access. Your tokens are saved locally to `src/tokens.json` (git-ignored; see [`src/tokens.example.json`](src/tokens.example.json) for the schema) and will refresh automatically on subsequent API calls.

### 3. Discover Your `HOME_ID` and `ZONE_ID`

```bash
# 1) Find your home ID from /api/v2/me
python3 src/get_home_info.py

# 2) List available zones for your home
TADO_HOME_ID=123456 python3 src/get_zones.py
```

### 4. Configure Environment Variables (or `src/tado_config.py`)

Set environment variables (recommended for containers, cron jobs, and servers) or edit [`src/tado_config.py`](src/tado_config.py):

```bash
export TADO_HOME_ID="123456"
export TADO_ZONE_ID="1"
# Optional: override Tado's public OAuth2 device client ID
# export TADO_CLIENT_ID="1bb50063-6b0c-4d11-bd99-387f4a91cc46"
```

---

## Usage & Script Reference

| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| [`src/auth_manager.py`](src/auth_manager.py) | Run interactive OAuth2 Device Flow login & manage token refresh | `python3 src/auth_manager.py` |
| [`src/get_home_info.py`](src/get_home_info.py) | Fetch `/api/v2/me` account & home metadata | `python3 src/get_home_info.py` |
| [`src/get_zones.py`](src/get_zones.py) | List all Zone IDs and names for `HOME_ID` | `python3 src/get_zones.py` |
| [`src/get_ambient.py`](src/get_ambient.py) | Print live indoor temperature (°C) and relative humidity (%) | `python3 src/get_ambient.py` |
| [`src/get_weather.py`](src/get_weather.py) | Print outdoor temperature, solar intensity, and weather state | `python3 src/get_weather.py` |
| [`src/get_dashboard_data.py`](src/get_dashboard_data.py) | Emit CGI/JSON summary combining indoor & outdoor metrics | `python3 src/get_dashboard_data.py` |
| [`src/get_perday.py`](src/get_perday.py) | Print today's historical temperature & humidity time series | `python3 src/get_perday.py` |
| [`src/get_perdayraw.py`](src/get_perdayraw.py) | Dump today's full `dayReport` JSON payload | `python3 src/get_perdayraw.py` |
| [`src/full_ambient.py`](src/full_ambient.py) | Print live outdoor weather alongside today's indoor `dayReport` | `python3 src/full_ambient.py` |
| [`src/rotate_token.py`](src/rotate_token.py) | Proactively rotate the OAuth2 refresh token (e.g., weekly via cron) | `python3 src/rotate_token.py` |

### Verbose Auth Debugging

Set `DEBUG_AUTH=1` to inspect token validity and refresh operations:

```bash
DEBUG_AUTH=1 python3 src/get_ambient.py
```

### Scheduled Refresh-Token Rotation (Cron)

If your dashboard does not query Tado regularly, schedule [`src/rotate_token.py`](src/rotate_token.py) weekly so Tado's rolling refresh token never expires due to inactivity:

```cron
0 3 * * 1 /path/to/simpleLibTado/.venv/bin/python /path/to/simpleLibTado/src/rotate_token.py
```

---

## Running Tests

The unit test suite mocks all HTTP calls and filesystem token storage using Python's built-in `unittest`:

```bash
python3 -m unittest discover -s tests -v
```

---

## License

Released under the [MIT License](LICENSE).
