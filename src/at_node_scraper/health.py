from __future__ import annotations

import logging
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Iterable, List

from .models import Node

logger = logging.getLogger(__name__)


def measure_latencies(
    nodes: Iterable[Node],
    timeout: float = 5.0,
    max_workers: int = 8,
) -> List[Node]:
    nodes_list = list(nodes)
    if not nodes_list:
        return []

    def check(node: Node) -> None:
        target_host = node.ip or node.server
        start = time.perf_counter()
        try:
            with socket.create_connection((target_host, int(node.port)), timeout=timeout):
                elapsed = (time.perf_counter() - start) * 1000.0
                node.latency_ms = round(elapsed, 2)
                node.is_working = True
        except Exception as exc:  # pragma: no cover - network errors are environment-specific
            logger.debug("Latency check failed for %s:%s - %s", target_host, node.port, exc)
            node.latency_ms = None
            node.is_working = False

    workers = max(1, min(len(nodes_list), max_workers))
    with ThreadPoolExecutor(max_workers=workers) as executor:
        executor.map(check, nodes_list)
    return nodes_list
