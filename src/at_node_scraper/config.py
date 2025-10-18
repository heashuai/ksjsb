from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import yaml

DEFAULT_REQUEST_TIMEOUT = 15.0
DEFAULT_LATENCY_TIMEOUT = 5.0
DEFAULT_CONCURRENCY = 10
DEFAULT_GEOIP_PROVIDER = "ip-api"


@dataclass
class AppConfig:
    sources: List[str] = field(default_factory=list)
    request_timeout: float = DEFAULT_REQUEST_TIMEOUT
    concurrency: int = DEFAULT_CONCURRENCY
    enable_latency_check: bool = False
    latency_timeout: float = DEFAULT_LATENCY_TIMEOUT
    geoip_provider: str = DEFAULT_GEOIP_PROVIDER

    @classmethod
    def from_file(cls, path: str | Path) -> "AppConfig":
        cfg_path = Path(path)
        if not cfg_path.exists():
            raise FileNotFoundError(f"Config file not found: {cfg_path}")
        with cfg_path.open("r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle) or {}
        if not isinstance(data, dict):
            raise ValueError("Configuration file must contain a mapping at the top level")
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AppConfig":
        sources_data = data.get("sources") or []
        if not isinstance(sources_data, Iterable):
            raise ValueError("'sources' must be a list of subscription URLs")
        sources = [str(item) for item in sources_data if str(item).strip()]

        timeouts = data.get("timeouts") or {}
        if not isinstance(timeouts, dict):
            timeouts = {}

        request_timeout = float(
            data.get("request_timeout", timeouts.get("request", DEFAULT_REQUEST_TIMEOUT))
        )
        latency_timeout = float(
            data.get("latency_timeout", timeouts.get("latency", DEFAULT_LATENCY_TIMEOUT))
        )

        concurrency = int(data.get("concurrency", DEFAULT_CONCURRENCY))

        enable_latency_check = bool(
            data.get(
                "enable_latency_check",
                (data.get("latency_check") or {}).get("enabled", False)
                if isinstance(data.get("latency_check"), dict)
                else (data.get("health_check") or {}).get("enabled", False)
                if isinstance(data.get("health_check"), dict)
                else False,
            )
        )

        geoip_section = data.get("geoip")
        geoip_provider = DEFAULT_GEOIP_PROVIDER
        if isinstance(geoip_section, dict):
            geoip_provider = geoip_section.get("provider", DEFAULT_GEOIP_PROVIDER)
        geoip_provider = str(data.get("geoip_provider", geoip_provider))

        return cls(
            sources=sources,
            request_timeout=request_timeout,
            concurrency=concurrency,
            enable_latency_check=enable_latency_check,
            latency_timeout=latency_timeout,
            geoip_provider=geoip_provider,
        )

    def apply_overrides(
        self,
        *,
        additional_sources: Optional[Iterable[str]] = None,
        request_timeout: Optional[float] = None,
        concurrency: Optional[int] = None,
        enable_latency_check: Optional[bool] = None,
        latency_timeout: Optional[float] = None,
    ) -> None:
        if additional_sources:
            for src in additional_sources:
                if src and src not in self.sources:
                    self.sources.append(str(src))
        if request_timeout is not None:
            self.request_timeout = float(request_timeout)
        if concurrency is not None:
            self.concurrency = int(concurrency)
        if enable_latency_check is not None:
            self.enable_latency_check = bool(enable_latency_check)
        if latency_timeout is not None:
            self.latency_timeout = float(latency_timeout)
