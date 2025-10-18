from __future__ import annotations

import logging
import socket
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

import requests

from .models import Node
from .utils import is_ip_address

logger = logging.getLogger(__name__)


@dataclass
class GeoIPInfo:
    ip: str
    country: str
    country_code: str


class GeoIPClient:
    def __init__(self, provider: str = "ip-api", timeout: float = 10.0) -> None:
        self.provider = provider or "ip-api"
        self.timeout = timeout
        self._cache: Dict[str, Optional[GeoIPInfo]] = {}
        self._session = requests.Session()

    def lookup(self, ip: str) -> Optional[GeoIPInfo]:
        if not ip:
            return None
        if ip in self._cache:
            return self._cache[ip]
        try:
            if self.provider.lower() == "ipinfo":
                url = f"https://ipinfo.io/{ip}/json"
                response = self._session.get(url, timeout=self.timeout)
                response.raise_for_status()
                data = response.json()
                country_code = data.get("country")
                country = data.get("region") or data.get("country") or ""
                if not country_code:
                    raise ValueError("Missing country code in ipinfo response")
            else:  # default ip-api
                url = f"http://ip-api.com/json/{ip}?fields=status,country,countryCode,message"
                response = self._session.get(url, timeout=self.timeout)
                response.raise_for_status()
                data = response.json()
                if data.get("status") != "success":
                    raise ValueError(data.get("message", "Unknown GeoIP error"))
                country_code = data.get("countryCode")
                country = data.get("country", "")
            info = GeoIPInfo(ip=ip, country=country or "", country_code=country_code or "")
            self._cache[ip] = info
            return info
        except Exception as exc:
            logger.warning("GeoIP lookup failed for %s: %s", ip, exc)
            self._cache[ip] = None
            return None


def resolve_nodes(nodes: Iterable[Node], max_workers: int = 8) -> None:
    cache: Dict[str, Optional[str]] = {}
    lock = threading.Lock()

    def resolve(node: Node) -> None:
        host = node.server.strip()
        if is_ip_address(host):
            node.ip = host
            return
        with lock:
            if host in cache:
                node.ip = cache[host]
                return
        try:
            infos = socket.getaddrinfo(host, None, family=socket.AF_UNSPEC, type=socket.SOCK_STREAM)
            ip = infos[0][4][0] if infos else None
        except socket.gaierror as exc:
            logger.warning("Failed to resolve hostname %s: %s", host, exc)
            ip = None
        with lock:
            cache[host] = ip
        node.ip = ip

    nodes_list = list(nodes)
    if not nodes_list:
        return
    workers = max(1, min(len(nodes_list), max_workers))
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(resolve, node) for node in nodes_list]
        for future in as_completed(futures):
            future.result()


def filter_nodes_by_geoip(
    nodes: Iterable[Node],
    geoip_client: GeoIPClient,
    target_country_code: str = "AT",
) -> List[Node]:
    filtered: List[Node] = []
    upper_code = target_country_code.upper()
    for node in nodes:
        ip = node.ip or node.server
        info = geoip_client.lookup(ip)
        if not info:
            continue
        if info.country_code.upper() == upper_code:
            filtered.append(node)
    return filtered
