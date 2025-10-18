from at_node_scraper.geoip import GeoIPClient, GeoIPInfo, filter_nodes_by_geoip
from at_node_scraper.models import Node


class DummyGeoIP(GeoIPClient):
    def __init__(self, mapping):  # type: ignore[override]
        super().__init__(provider="ip-api")
        self.mapping = mapping

    def lookup(self, ip):  # type: ignore[override]
        return self.mapping.get(ip)


def test_filter_nodes_by_geoip_keeps_only_austria():
    nodes = [
        Node(name="AT SS", type="ss", server="at.example.com", port=8388, ip="1.1.1.1"),
        Node(name="DE SS", type="ss", server="de.example.com", port=8388, ip="2.2.2.2"),
    ]
    mapping = {
        "1.1.1.1": GeoIPInfo(ip="1.1.1.1", country="Austria", country_code="AT"),
        "2.2.2.2": GeoIPInfo(ip="2.2.2.2", country="Germany", country_code="DE"),
    }
    client = DummyGeoIP(mapping)
    filtered = filter_nodes_by_geoip(nodes, client, target_country_code="AT")
    assert len(filtered) == 1
    assert filtered[0].name == "AT SS"
