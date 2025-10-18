import base64
import json

import yaml

from at_node_scraper.parsers import (
    parse_clash_proxies,
    parse_ss_uri,
    parse_subscription_content,
    parse_trojan_uri,
    parse_vmess_uri,
)


def test_parse_ss_uri_base64():
    payload = base64.urlsafe_b64encode(b"aes-256-gcm:password@at.example.com:8388").decode()
    uri = f"ss://{payload}#Vienna"
    node = parse_ss_uri(uri)
    assert node is not None
    assert node.type == "ss"
    assert node.server == "at.example.com"
    assert node.port == 8388
    assert node.cipher == "aes-256-gcm"
    assert node.password == "password"
    assert node.name == "Vienna"


def test_parse_ss_uri_sip002():
    uri = "ss://aes-256-gcm:secret@1.2.3.4:8388#AT%20Node"
    node = parse_ss_uri(uri)
    assert node is not None
    assert node.server == "1.2.3.4"
    assert node.port == 8388
    assert node.cipher == "aes-256-gcm"
    assert node.password == "secret"
    assert node.name == "AT Node"


def test_parse_vmess_uri():
    data = {
        "ps": "Vienna VMess",
        "add": "vm.example.com",
        "port": "443",
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "aid": "0",
        "net": "ws",
        "host": "vm.example.com",
        "path": "/ws",
        "tls": "tls",
        "sni": "vm.example.com",
        "scy": "auto",
    }
    payload = base64.b64encode(json.dumps(data).encode()).decode()
    uri = f"vmess://{payload}"
    node = parse_vmess_uri(uri)
    assert node is not None
    assert node.type == "vmess"
    assert node.server == "vm.example.com"
    assert node.port == 443
    assert node.uuid == data["id"]
    assert node.tls is True
    assert node.network == "ws"
    assert node.extra.get("path") == "/ws"
    assert node.extra.get("host") == "vm.example.com"


def test_parse_trojan_uri():
    uri = "trojan://password@trojan.example.com:443?sni=trojan.example.com#Trojan"
    node = parse_trojan_uri(uri)
    assert node is not None
    assert node.type == "trojan"
    assert node.server == "trojan.example.com"
    assert node.port == 443
    assert node.password == "password"
    assert node.sni == "trojan.example.com"
    assert node.name == "Trojan"


def test_parse_clash_yaml():
    yaml_data = yaml.safe_load(
        """
        proxies:
          - name: AT SS
            type: ss
            server: at.example.com
            port: 8388
            cipher: aes-256-gcm
            password: secret
        """
    )
    nodes = parse_clash_proxies(yaml_data)
    assert len(nodes) == 1
    node = nodes[0]
    assert node.name == "AT SS"
    assert node.type == "ss"
    assert node.server == "at.example.com"
    assert node.port == 8388


def test_parse_subscription_content_handles_base64():
    content = "\n".join(
        [
            "ss://aes-256-gcm:secret@1.2.3.4:8388#AT",
            "trojan://password@trojan.example.com:443?sni=trojan.example.com#Trojan",
        ]
    )
    encoded = base64.b64encode(content.encode()).decode()
    nodes = parse_subscription_content(encoded)
    assert len(nodes) == 2
    assert {node.type for node in nodes} == {"ss", "trojan"}
