# AT Node Scraper

A simple Python CLI to aggregate public proxy subscriptions, filter for Austria (AT) exit nodes, and export ready-to-use configurations for Clash or sing-box clients.

## Features

- Fetches multiple subscription sources (Clash YAML, base64 subscriptions, or plain URI lists).
- Parses Shadowsocks (SS), VMess, and Trojan nodes into a unified model.
- Resolves hostnames and performs GeoIP lookups to keep only Austrian exit nodes (`countryCode == AT`).
- Optional TCP latency checks with configurable concurrency and timeouts.
- Deduplicates nodes and sorts them by latency.
- Exports minimal yet client-ready Clash YAML or sing-box JSON profiles.

## Requirements

- Python 3.10+
- Install dependencies with:

```bash
pip install -r requirements.txt
```

## Configuration

1. Copy the example configuration and customise it:

```bash
cp config.example.yaml config.yaml
```

2. Edit `config.yaml` and add your own subscription URLs under `sources`. Supported formats:
   - Clash YAML subscriptions (`https://.../clash.yaml`)
   - Base64 encoded subscriptions containing SS/VMess/Trojan links
   - Plain-text lists of URIs (one per line)

Configuration options:

| Key | Description |
| --- | --- |
| `sources` | List of subscription URLs or local files (use `file://` prefix). |
| `timeouts.request` | HTTP request timeout in seconds. |
| `timeouts.latency` | Timeout for latency checks. |
| `concurrency` | Max concurrent operations for DNS resolution and latency checks. |
| `enable_latency_check` | Enable/disable TCP latency probing. |
| `geoip.provider` | GeoIP provider (`ip-api` or `ipinfo`). |

## Usage

Run the CLI via the module entry point:

```bash
python -m at_node_scraper.cli --config config.yaml --out clash.yaml --format clash
```

Supported options:

- `--format` – `clash` or `singbox`.
- `--out` – output file path.
- Optional overrides:
  - `--source URL` (repeatable) – append additional sources.
  - `--request-timeout`, `--concurrency`, `--latency-timeout`.
  - `--enable-latency-check` / `--disable-latency-check`.
  - `--log-level DEBUG|INFO|WARNING|ERROR`.

Examples:

Export a Clash subscription (without latency checks):

```bash
python -m at_node_scraper.cli --config config.yaml --out clash.yaml --format clash
```

Export a sing-box configuration with latency checks enabled:

```bash
python -m at_node_scraper.cli \
  --config config.yaml \
  --out singbox.json \
  --format singbox \
  --enable-latency-check
```

If no Austrian nodes are found, the CLI prints `No AT nodes found.` and exits cleanly.

## Testing

Run the unit tests with:

```bash
pytest
```

## License

This project ships without a specific license. Use at your own discretion and comply with applicable laws and subscription terms.
