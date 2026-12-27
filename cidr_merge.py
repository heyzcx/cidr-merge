#!/usr/bin/env python3
"""Merge overlapping or adjacent CIDR ranges into the smallest equivalent set.

Useful for tidying firewall allowlists, route tables, and proxy shunt rules
that have accumulated redundant entries over time. IPv4 and IPv6 ranges can
be mixed in one invocation; each family is merged separately.

Examples:
    cidr_merge.py 10.0.0.0/25 10.0.0.128/25
    # 10.0.0.0/24

    cidr_merge.py --stats 192.168.0.0/24 192.168.1.0/24 10.0.0.0/8
    echo "172.16.0.0/16 172.16.5.0/24" | cidr_merge.py -
"""

import argparse
import ipaddress
import sys


def parse_networks(tokens):
    """Parse CIDR / bare-IP tokens into ip_network objects.

    Bare addresses are treated as /32 (IPv4) or /128 (IPv6). Host bits in a
    CIDR (e.g. 10.0.0.5/24) are masked off rather than rejected, since rule
    lists in the wild often contain them.
    """
    networks = []
    for token in tokens:
        token = token.strip().strip(",")
        if not token or token.startswith("#"):
            continue
        try:
            networks.append(ipaddress.ip_network(token, strict=False))
        except ValueError as exc:
            raise ValueError(f"invalid network {token!r}: {exc}") from exc
    return networks


def merge(networks):
    """Return the minimal list of networks covering the same addresses.

    Overlapping and adjacent ranges collapse; the result is sorted with
    IPv4 first, then by network address and prefix length.
    """
    by_version = {4: [], 6: []}
    for net in networks:
        by_version[net.version].append(net)
    merged = []
    for version in (4, 6):
        merged.extend(ipaddress.collapse_addresses(by_version[version]))
    return merged


def total_addresses(networks):
    return sum(net.num_addresses for net in networks)


def read_tokens(args):
    tokens = []
    for arg in args:
        if arg == "-":
            tokens.extend(sys.stdin.read().split())
        else:
            tokens.extend(arg.split())
    return tokens


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Merge overlapping/adjacent CIDR ranges into the smallest equivalent set."
    )
    parser.add_argument(
        "networks",
        nargs="+",
        help="CIDR ranges or bare IPs; use - to read whitespace-separated ranges from stdin",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="also print input/output counts and total covered addresses to stderr",
    )
    parser.add_argument(
        "--contains",
        metavar="IP",
        help="instead of merging, exit 0 if IP is inside any given range, else exit 1",
    )
    args = parser.parse_args(argv)

    try:
        networks = parse_networks(read_tokens(args.networks))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not networks:
        print("error: no networks given", file=sys.stderr)
        return 2

    if args.contains:
        try:
            addr = ipaddress.ip_address(args.contains)
        except ValueError as exc:
            print(f"error: invalid IP {args.contains!r}: {exc}", file=sys.stderr)
            return 2
        hit = next((n for n in networks if addr.version == n.version and addr in n), None)
        if hit is not None:
            print(f"{addr} is inside {hit}")
            return 0
        print(f"{addr} is not inside any given range")
        return 1

    merged = merge(networks)
    for net in merged:
        print(net)
    if args.stats:
        print(
            f"# {len(networks)} range(s) -> {len(merged)} range(s), "
            f"{total_addresses(merged)} address(es) covered",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
