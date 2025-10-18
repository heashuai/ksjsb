from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import List

from .config import AppConfig
from .exporters import export_clash, export_singbox
from .geoip import GeoIPClient, filter_nodes_by_geoip, resolve_nodes
from .health import measure_latencies
from .sources import load_nodes_from_sources
from .utils import deduplicate_nodes, ensure_unique_names

LOGGER = logging.getLogger("at_node_scraper")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch proxy subscriptions, filter for Austrian exit nodes, and export configs.",
    )
    parser.add_argument("--config", default="config.yaml", help="Path to configuration YAML file.")
    parser.add_argument(
        "--out",
        required=True,
        help="Path to the output file that will contain the exported configuration.",
    )
    parser.add_argument(
        "--format",
        choices=("clash", "singbox"),
        required=True,
        help="Output format to use for the exported configuration.",
    )
    parser.add_argument(
        "--source",
        action="append",
        help="Additional subscription source URL (can be supplied multiple times).",
    )
    parser.add_argument("--request-timeout", type=float, help="HTTP request timeout in seconds.")
    parser.add_argument("--concurrency", type=int, help="Max concurrent operations for network tasks.")
    parser.add_argument(
        "--enable-latency-check",
        action="store_true",
        help="Enable TCP latency checks to verify node health.",
    )
    parser.add_argument(
        "--disable-latency-check",
        action="store_true",
        help="Disable latency checks even if enabled in the config file.",
    )
    parser.add_argument(
        "--latency-timeout",
        type=float,
        help="Timeout (seconds) for each latency probe.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        help="Logging level (DEBUG, INFO, WARNING, ERROR).",
    )
    return parser


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    try:
        config = AppConfig.from_file(args.config)
    except FileNotFoundError:
        LOGGER.error("Configuration file not found: %s", args.config)
        return 1
    except ValueError as exc:
        LOGGER.error("Invalid configuration: %s", exc)
        return 1

    if args.source:
        config.apply_overrides(additional_sources=args.source)
    if args.request_timeout is not None:
        config.apply_overrides(request_timeout=args.request_timeout)
    if args.concurrency is not None:
        config.apply_overrides(concurrency=args.concurrency)
    if args.latency_timeout is not None:
        config.apply_overrides(latency_timeout=args.latency_timeout)
    if args.enable_latency_check:
        config.apply_overrides(enable_latency_check=True)
    if args.disable_latency_check:
        config.apply_overrides(enable_latency_check=False)

    if not config.sources:
        LOGGER.error("No subscription sources defined. Please update the configuration file or provide --source.")
        return 1

    LOGGER.info("Fetching subscriptions from %d source(s)...", len(config.sources))
    nodes = load_nodes_from_sources(config.sources, config.request_timeout)
    if not nodes:
        LOGGER.warning("No nodes discovered from provided sources.")
        print("No nodes found in sources.")
        return 0

    LOGGER.info("Resolving hostnames for %d node(s)...", len(nodes))
    resolve_nodes(nodes, max_workers=max(1, config.concurrency))
    nodes = [node for node in nodes if node.ip]
    if not nodes:
        LOGGER.warning("All nodes failed DNS resolution.")
        print("No resolvable nodes found.")
        return 0

    LOGGER.info("Performing GeoIP filtering for Austria (AT)...")
    geoip_client = GeoIPClient(provider=config.geoip_provider, timeout=config.request_timeout)
    nodes = filter_nodes_by_geoip(nodes, geoip_client, target_country_code="AT")
    if not nodes:
        LOGGER.info("No AT nodes located from provided sources.")
        print("No AT nodes found.")
        return 0

    if config.enable_latency_check:
        LOGGER.info("Running latency checks on %d node(s)...", len(nodes))
        measure_latencies(nodes, timeout=config.latency_timeout, max_workers=max(1, config.concurrency))
        working_nodes = [node for node in nodes if node.is_working]
        if not working_nodes:
            LOGGER.warning("Latency checks failed for all nodes; keeping original list.")
        else:
            nodes = working_nodes

    nodes = deduplicate_nodes(nodes)
    nodes = ensure_unique_names(nodes)
    nodes.sort(key=lambda node: (
        node.latency_ms if node.latency_ms is not None else float("inf"),
        node.name.lower(),
    ))

    if not nodes:
        LOGGER.info("No nodes remain after processing.")
        print("No AT nodes remain after processing.")
        return 0

    if args.format == "clash":
        output = export_clash(nodes)
    else:
        output = export_singbox(nodes)

    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output, encoding="utf-8")
    LOGGER.info("Exported %d node(s) to %s in %s format", len(nodes), output_path, args.format)
    print(f"Exported {len(nodes)} node(s) to {output_path} in {args.format} format.")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
