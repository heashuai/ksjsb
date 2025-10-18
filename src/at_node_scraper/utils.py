from __future__ import annotations

import base64
import ipaddress
import logging
from typing import Iterable, List

from .models import Node

logger = logging.getLogger(__name__)


def is_ip_address(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def ensure_unique_names(nodes: Iterable[Node]) -> List[Node]:
    result: List[Node] = []
    name_counts: dict[str, int] = {}
    for node in nodes:
        base = node.name.strip() if node.name else f"{node.type.upper()} Node"
        count = name_counts.get(base, 0)
        if count:
            new_name = f"{base} ({count + 1})"
        else:
            new_name = base
        name_counts[base] = count + 1
        node.name = new_name
        result.append(node)
    return result


def deduplicate_nodes(nodes: Iterable[Node]) -> List[Node]:
    seen = set()
    unique_nodes: List[Node] = []
    for node in nodes:
        key = node.identity()
        if key in seen:
            logger.debug("Skipping duplicate node %s", node.name)
            continue
        seen.add(key)
        unique_nodes.append(node)
    return unique_nodes


def looks_like_base64_string(value: str) -> bool:
    sample = value.strip()
    if not sample or len(sample) < 8:
        return False
    if any(ch in sample for ch in ("\n", "\r", "\t", " ")):
        sample = "".join(sample.split())
    try:
        base64.b64decode(sample + "==", validate=True)
        return True
    except Exception:
        return False
