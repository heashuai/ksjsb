from __future__ import annotations

import json
from typing import Any, Dict, List

import yaml

from .models import Node


def export_clash(nodes: List[Node]) -> str:
    proxies = [node_to_clash_proxy(node) for node in nodes]
    proxy_names = [node.name for node in nodes]
    config = {
        "proxies": proxies,
        "proxy-groups": [
            {
                "name": "AT Proxies",
                "type": "select",
                "proxies": proxy_names,
                "url": "http://www.google.com/generate_204",
                "interval": 600,
            }
        ],
        "rules": ["MATCH,AT Proxies"],
    }
    return yaml.safe_dump(config, sort_keys=False, allow_unicode=True)


def export_singbox(nodes: List[Node]) -> str:
    outbounds = [
        {
            "type": "selector",
            "tag": "AT Selector",
            "outbounds": [node.name for node in nodes],
        }
    ]
    outbounds.extend(node_to_singbox_outbound(node) for node in nodes)
    outbounds.extend(
        [
            {"type": "direct", "tag": "direct"},
            {"type": "block", "tag": "block"},
        ]
    )

    config: Dict[str, Any] = {
        "log": {"level": "info"},
        "outbounds": outbounds,
        "route": {
            "rules": [
                {"geosite": ["category-ads-all"], "outbound": "block"},
            ],
            "final": "AT Selector",
        },
    }
    return json.dumps(config, ensure_ascii=False, indent=2)


def node_to_clash_proxy(node: Node) -> Dict[str, Any]:
    base: Dict[str, Any] = {
        "name": node.name,
        "type": node.type,
        "server": node.server,
        "port": int(node.port),
    }
    if node.type == "ss":
        base["cipher"] = node.cipher
        base["password"] = node.password
        if node.udp is not None:
            base["udp"] = node.udp
        if node.extra.get("plugin"):
            base["plugin"] = node.extra["plugin"]
            if node.extra.get("plugin_opts"):
                base["plugin-opts"] = node.extra["plugin_opts"]
    elif node.type == "vmess":
        base["uuid"] = node.uuid
        base["alterId"] = node.alter_id or 0
        base["cipher"] = node.cipher or "auto"
        if node.tls:
            base["tls"] = True
        if node.sni:
            base["servername"] = node.sni
        if node.network:
            base["network"] = node.network
        if node.network == "ws":
            ws_opts: Dict[str, Any] = {}
            if node.extra.get("path"):
                ws_opts["path"] = node.extra["path"]
            headers: Dict[str, Any] = {}
            host = node.extra.get("host")
            if host:
                headers["Host"] = host
            if headers:
                ws_opts["headers"] = headers
            if ws_opts:
                base["ws-opts"] = ws_opts
        if node.network == "grpc":
            grpc_opts: Dict[str, Any] = {}
            service = node.extra.get("serviceName")
            if service:
                grpc_opts["serviceName"] = service
            if grpc_opts:
                base["grpc-opts"] = grpc_opts
    elif node.type == "trojan":
        base["password"] = node.password
        if node.sni:
            base["sni"] = node.sni
        base["tls"] = True
        if node.extra:
            base.update({k: v for k, v in node.extra.items() if k not in {"allowInsecure"}})
            if node.extra.get("allowInsecure"):
                base["skip-cert-verify"] = True
    else:
        base.update(node.extra)
    return base


def node_to_singbox_outbound(node: Node) -> Dict[str, Any]:
    base: Dict[str, Any] = {
        "tag": node.name,
        "server": node.server,
        "server_port": int(node.port),
    }
    if node.type == "ss":
        base.update(
            {
                "type": "shadowsocks",
                "method": node.cipher,
                "password": node.password,
            }
        )
    elif node.type == "vmess":
        base.update(
            {
                "type": "vmess",
                "uuid": node.uuid,
                "alter_id": node.alter_id or 0,
                "security": node.cipher or "auto",
            }
        )
        transport: Dict[str, Any] = {}
        if node.network:
            transport["type"] = node.network
        if node.network == "ws":
            if node.extra.get("path"):
                transport["path"] = node.extra["path"]
            headers: Dict[str, Any] = {}
            host = node.extra.get("host")
            if host:
                headers["Host"] = host
            if headers:
                transport["headers"] = headers
        if node.network == "grpc":
            if node.extra.get("serviceName"):
                transport["service_name"] = node.extra["serviceName"]
        if transport:
            base["transport"] = transport
    elif node.type == "trojan":
        base.update(
            {
                "type": "trojan",
                "password": node.password,
            }
        )
    else:
        base.update({"type": node.type})

    if node.tls or node.type == "trojan":
        tls_options: Dict[str, Any] = {"enabled": True}
        if node.sni:
            tls_options["server_name"] = node.sni
        if node.extra.get("allowInsecure"):
            tls_options["insecure"] = True
        base["tls"] = tls_options
    return base
