import ipaddress
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from cidr_merge import merge, parse_networks, total_addresses


class MergeTests(unittest.TestCase):
    def merged(self, *tokens):
        return [str(n) for n in merge(parse_networks(list(tokens)))]

    def test_adjacent_halves_collapse(self):
        self.assertEqual(
            self.merged("10.0.0.0/25", "10.0.0.128/25"), ["10.0.0.0/24"]
        )

    def test_contained_range_is_absorbed(self):
        self.assertEqual(
            self.merged("172.16.0.0/16", "172.16.5.0/24"), ["172.16.0.0/16"]
        )

    def test_disjoint_ranges_stay_and_sort(self):
        self.assertEqual(
            self.merged("192.168.1.0/24", "10.0.0.0/8"),
            ["10.0.0.0/8", "192.168.1.0/24"],
        )

    def test_host_bits_are_masked(self):
        self.assertEqual(self.merged("10.0.0.5/24"), ["10.0.0.0/24"])

    def test_bare_ip_is_host_route(self):
        self.assertEqual(self.merged("203.0.113.7"), ["203.0.113.7/32"])

    def test_ipv6_and_mixed_families(self):
        self.assertEqual(
            self.merged("2001:db8::/33", "10.0.0.0/8", "2001:db8:8000::/33"),
            ["10.0.0.0/8", "2001:db8::/32"],
        )

    def test_total_addresses(self):
        nets = merge(parse_networks(["10.0.0.0/30", "192.168.0.0/31"]))
        self.assertEqual(total_addresses(nets), 6)

    def test_invalid_token_raises(self):
        with self.assertRaises(ValueError):
            parse_networks(["not-a-network"])


if __name__ == "__main__":
    unittest.main()
