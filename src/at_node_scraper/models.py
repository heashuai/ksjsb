from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple


@dataclass
class Node:
    """Represents a proxy node regardless of its source format."""

    name: str
    type: str
    server: str
    port: int
    cipher: Optional[str] = None
    password: Optional[str] = None
    uuid: Optional[str] = None
    alter_id: Optional[int] = None
    tls: bool = False
    sni: Optional[str] = None
    network: Optional[str] = None
    udp: Optional[bool] = None
    extra: Dict[str, Any] = field(default_factory=dict)
    ip: Optional[str] = None
    latency_ms: Optional[float] = None
    is_working: Optional[bool] = None

    def identity(self) -> Tuple[Any, ...]:
        """Return a tuple uniquely identifying the node for deduplication."""

        server_id = self.ip or self.server
        if self.type == "ss":
            return (
                self.type,
                server_id,
                int(self.port),
                self.cipher or "",
                self.password or "",
            )
        if self.type == "vmess":
            return (
                self.type,
                server_id,
                int(self.port),
                self.uuid or "",
                self.network or "",
                bool(self.tls),
                self.sni or "",
            )
        if self.type == "trojan":
            return (
                self.type,
                server_id,
                int(self.port),
                self.password or "",
                self.sni or "",
            )
        return (
            self.type,
            server_id,
            int(self.port),
            self.password or "",
            self.uuid or "",
        )

    def copy(self) -> "Node":
        return Node(
            name=self.name,
            type=self.type,
            server=self.server,
            port=int(self.port),
            cipher=self.cipher,
            password=self.password,
            uuid=self.uuid,
            alter_id=self.alter_id,
            tls=self.tls,
            sni=self.sni,
            network=self.network,
            udp=self.udp,
            extra={**self.extra},
            ip=self.ip,
            latency_ms=self.latency_ms,
            is_working=self.is_working,
        )
