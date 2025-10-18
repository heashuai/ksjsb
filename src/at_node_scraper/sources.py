from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable, List, Optional

import requests

from .models import Node
from .parsers import parse_subscription_content

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": "at-node-scraper/1.0 (+https://example.com)"
}


def fetch_source(url: str, timeout: float) -> Optional[str]:
    if not url:
        return None
    url = url.strip()
    if not url:
        return None
    if url.startswith("file://"):
        path = Path(url[7:])
        return _read_file(path)
    path = Path(url)
    if path.exists():
        return _read_file(path)
    try:
        response = requests.get(url, timeout=timeout, headers=DEFAULT_HEADERS)
        response.raise_for_status()
        return response.text
    except requests.RequestException as exc:
        logger.warning("Failed to fetch source %s: %s", url, exc)
        return None


def load_nodes_from_sources(sources: Iterable[str], timeout: float) -> List[Node]:
    nodes: List[Node] = []
    for src in sources:
        content = fetch_source(src, timeout)
        if content is None:
            continue
        extracted = parse_subscription_content(content)
        if extracted:
            logger.info("Parsed %d nodes from %s", len(extracted), src)
        else:
            logger.info("No nodes parsed from %s", src)
        nodes.extend(extracted)
    return nodes


def _read_file(path: Path) -> Optional[str]:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        logger.warning("Failed to read source file %s: %s", path, exc)
        return None
