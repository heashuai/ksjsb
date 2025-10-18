from __future__ import annotations

import base64
import json
import logging
from typing import Any, Dict, Iterable, List, Optional
from urllib.parse import parse_qs, unquote, urlparse

import yaml

from .models import Node
from .utils import looks_like_base64_string

logger = logging.getLogger(__name__)


def parse_uri(uri: str) -> Optional[Node]:
    if not uri:
        return None
    stripped = uri.strip()
    if not stripped:
        return None
    lowered = stripped.lower()
    if lowered.startswith("ss://"):
        return parse_ss_uri(stripped)
    if lowered.startswith("vmess://"):
        return parse_vmess_uri(stripped)
    if lowered.startswith("trojan://"):
        return parse_trojan_uri(stripped)
    return None


def parse_ss_uri(uri: str) -> Optional[Node]:
    try:
        parsed = urlparse(uri)
    except Exception as exc:  # pragma: no cover - defensive
        logger.warning("Unable to parse SS URI %s: %s", uri, exc)
        return None

    fragment = unquote(parsed.fragment) if parsed.fragment else ""
    name = fragment or "SS Node"

    if parsed.hostname:
        method = unquote(parsed.username or "")
        password = unquote(parsed.password or "")
        server = parsed.hostname
        port = parsed.port
        query_params = parse_qs(parsed.query)
        plugin = query_params.get("plugin", [None])[0]
        plugin_opts = query_params.get("obfs", [])
        extra: Dict[str, Any] = {}
        if plugin:
            extra["plugin"] = plugin
        if plugin_opts:
            extra["plugin_opts"] = plugin_opts[0]
        if not (method and password and server and port):
            logger.warning("Incomplete SS URI (missing components): %s", uri)
            return None
        return Node(
            name=name,
            type="ss",
            server=server,
            port=int(port),
            cipher=method,
            password=password,
            tls=False,
            extra=extra,
        )

    # Legacy/Base64 encoded form
    raw = uri[5:]
    if "#" in raw:
        raw = raw.split("#", 1)[0]
    query = ""
    if "?" in raw:
        raw, query = raw.split("?", 1)
    payload = _pad_base64(raw)
    try:
        decoded = base64.urlsafe_b64decode(payload).decode("utf-8")
    except Exception as exc:
        logger.warning("Failed to decode SS base64 payload: %s", exc)
        return None
    if "@" not in decoded or ":" not in decoded:
        logger.warning("Decoded SS payload missing required separators: %s", decoded)
        return None
    creds, server_part = decoded.rsplit("@", 1)
    if ":" not in creds or ":" not in server_part:
        logger.warning("Decoded SS payload invalid: %s", decoded)
        return None
    method, password = creds.split(":", 1)
    host_part, port_str = server_part.rsplit(":", 1)
    host = host_part.strip("[]")
    try:
        port = int(port_str)
    except ValueError:
        logger.warning("Invalid SS port extracted: %s", port_str)
        return None
    query_params = parse_qs(query)
    plugin = query_params.get("plugin", [None])[0]
    extra = {"plugin": plugin} if plugin else {}
    return Node(
        name=name or f"SS {host}:{port}",
        type="ss",
        server=host,
        port=port,
        cipher=method,
        password=password,
        tls=False,
        extra=extra,
    )


def parse_vmess_uri(uri: str) -> Optional[Node]:
    payload = uri[8:]
    data = _decode_base64_json(payload)
    if not data:
        logger.warning("Unable to parse VMess URI payload")
        return None
    server = data.get("add") or data.get("address")
    port = data.get("port")
    uuid = data.get("id") or data.get("uuid")
    if server is None or port is None or uuid is None:
        logger.warning("VMess URI missing mandatory fields: %s", data)
        return None
    try:
        port_int = int(port)
    except (TypeError, ValueError):
        logger.warning("Invalid VMess port value: %s", port)
        return None

    tls_raw = str(data.get("tls", "")).lower()
    tls_enabled = tls_raw in {"tls", "true", "1", "on", "enabled"}

    name = (
        data.get("ps")
        or data.get("name")
        or f"VMess {server}:{port_int}"
    )

    network = data.get("net") or data.get("network")
    extra: Dict[str, Any] = {}
    if network == "ws":
        extra["path"] = data.get("path") or data.get("ws_path")
        ws_headers = data.get("host") or data.get("ws-headers")
        if not ws_headers and isinstance(data.get("ws-opts"), dict):
            ws_opts = data["ws-opts"]
            extra["path"] = extra.get("path") or ws_opts.get("path")
            ws_headers = ws_opts.get("headers", {}).get("Host")
        if ws_headers:
            extra["host"] = ws_headers
    if network == "grpc":
        extra["serviceName"] = data.get("path") or data.get("serviceName")

    cipher = data.get("scy") or data.get("cipher") or "auto"
    try:
        alter_id = int(data.get("aid", data.get("alterId", 0)))
    except (TypeError, ValueError):
        alter_id = 0

    sni = data.get("sni") or data.get("serverName") or data.get("servername") or data.get("host")

    return Node(
        name=name,
        type="vmess",
        server=str(server),
        port=port_int,
        uuid=str(uuid),
        alter_id=alter_id,
        cipher=cipher,
        tls=tls_enabled,
        sni=sni,
        network=network,
        extra={k: v for k, v in extra.items() if v},
    )


def parse_trojan_uri(uri: str) -> Optional[Node]:
    try:
        parsed = urlparse(uri)
    except Exception as exc:
        logger.warning("Unable to parse Trojan URI %s: %s", uri, exc)
        return None
    if parsed.scheme.lower() != "trojan":
        return None

    password = parsed.username or ""
    if not password and parsed.netloc:
        # In some cases the password may include special characters not parsed as username
        password = parsed.netloc.split("@", 1)[0]
    password = unquote(password)
    server = parsed.hostname
    port = parsed.port

    if not (password and server and port):
        logger.warning("Trojan URI missing required fields: %s", uri)
        return None

    fragment = unquote(parsed.fragment) if parsed.fragment else ""
    name = fragment or f"Trojan {server}:{port}"

    query_params = parse_qs(parsed.query)
    sni = query_params.get("sni", [None])[0]
    alpn = query_params.get("alpn", [None])[0]
    security = query_params.get("security", [None])[0]
    allow_insecure = query_params.get("allowInsecure", ["0"])[0] in {"1", "true", "on"}
    extra: Dict[str, Any] = {}
    if alpn:
        extra["alpn"] = alpn.split(",") if "," in alpn else alpn
    if security:
        extra["security"] = security
    if allow_insecure:
        extra["allowInsecure"] = True

    return Node(
        name=name,
        type="trojan",
        server=server,
        port=int(port),
        password=password,
        tls=True,
        sni=sni,
        extra=extra,
    )


def parse_clash_proxies(data: Dict[str, Any]) -> List[Node]:
    proxies: List[Node] = []
    raw_proxies = data.get("proxies")
    if not isinstance(raw_proxies, list):
        return proxies
    for item in raw_proxies:
        if not isinstance(item, dict):
            continue
        proxy_type = (item.get("type") or "").lower()
        name = item.get("name") or ""
        server = item.get("server") or item.get("address")
        port = item.get("port")
        if not (proxy_type and server and port and name):
            continue
        try:
            port_int = int(port)
        except (TypeError, ValueError):
            logger.debug("Skipping proxy with invalid port: %s", item)
            continue

        if proxy_type == "ss":
            proxies.append(
                Node(
                    name=name,
                    type="ss",
                    server=str(server),
                    port=port_int,
                    cipher=item.get("cipher") or item.get("method"),
                    password=item.get("password"),
                    udp=item.get("udp"),
                    extra={k: v for k, v in item.items() if k not in {"name", "type", "server", "port", "cipher", "method", "password", "udp"}},
                )
            )
        elif proxy_type == "vmess":
            proxies.append(
                Node(
                    name=name,
                    type="vmess",
                    server=str(server),
                    port=port_int,
                    uuid=item.get("uuid"),
                    alter_id=int(item.get("alterId", 0) or 0),
                    cipher=item.get("cipher") or item.get("security") or "auto",
                    tls=bool(item.get("tls")),
                    sni=item.get("servername") or item.get("serverName") or item.get("sni"),
                    network=item.get("network"),
                    extra={
                        key: value
                        for key, value in item.items()
                        if key
                        not in {
                            "name",
                            "type",
                            "server",
                            "port",
                            "uuid",
                            "alterId",
                            "cipher",
                            "security",
                            "tls",
                            "servername",
                            "serverName",
                            "sni",
                            "network",
                        }
                    },
                )
            )
        elif proxy_type == "trojan":
            proxies.append(
                Node(
                    name=name,
                    type="trojan",
                    server=str(server),
                    port=port_int,
                    password=item.get("password"),
                    tls=True,
                    sni=item.get("sni") or item.get("servername"),
                    extra={
                        key: value
                        for key, value in item.items()
                        if key
                        not in {
                            "name",
                            "type",
                            "server",
                            "port",
                            "password",
                            "sni",
                            "servername",
                        }
                    },
                )
            )
        else:
            logger.debug("Unsupported Clash proxy type: %s", proxy_type)
    return proxies


def parse_lines(lines: Iterable[str]) -> List[Node]:
    nodes: List[Node] = []
    for raw in lines:
        entry = raw.strip()
        if not entry or entry.startswith("#"):
            continue
        node = parse_uri(entry)
        if node:
            nodes.append(node)
    return nodes


def parse_subscription_content(content: str) -> List[Node]:
    nodes: List[Node] = []
    if not content:
        return nodes

    # Try to parse as Clash YAML first
    try:
        yaml_data = yaml.safe_load(content)
    except yaml.YAMLError:
        yaml_data = None
    if isinstance(yaml_data, dict):
        nodes.extend(parse_clash_proxies(yaml_data))
        if nodes:
            return nodes

    # Fallback to line-based URIs
    nodes.extend(parse_lines(content.splitlines()))
    if nodes:
        return nodes

    # Base64 fallback
    if looks_like_base64_string(content):
        try:
            decoded = base64.b64decode(_pad_base64(content)).decode("utf-8", errors="ignore")
        except Exception:
            decoded = ""
        if decoded and decoded != content:
            nodes.extend(parse_subscription_content(decoded))
    return nodes


def _pad_base64(data: str) -> bytes:
    cleaned = data.strip()
    cleaned = cleaned.replace("\n", "").replace("\r", "")
    missing_padding = len(cleaned) % 4
    if missing_padding:
        cleaned += "=" * (4 - missing_padding)
    return cleaned.encode("utf-8")


def _decode_base64_json(payload: str) -> Optional[Dict[str, Any]]:
    try:
        data = base64.b64decode(_pad_base64(payload)).decode("utf-8")
        return json.loads(data)
    except Exception as exc:
        logger.debug("Failed to decode base64 JSON payload: %s", exc)
        return None
