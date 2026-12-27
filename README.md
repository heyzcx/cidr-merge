# cidr-merge

Merge overlapping or adjacent CIDR ranges into the smallest equivalent set.
Handy for tidying firewall allowlists, route tables, and proxy shunt rules
that have accumulated redundant entries over time.

Zero dependencies — Python 3.8+ standard library only.

## Install

```bash
git clone https://github.com/heyzcx/cidr-merge.git
cd cidr-merge
```

No build step; run the script directly.

## Usage

```bash
# Adjacent halves collapse into one range
python3 cidr_merge.py 10.0.0.0/25 10.0.0.128/25
# 10.0.0.0/24

# A range contained in a bigger one is absorbed
python3 cidr_merge.py 172.16.0.0/16 172.16.5.0/24
# 172.16.0.0/16

# Read ranges from stdin (whitespace separated, # comments allowed)
cat allowlist.txt | python3 cidr_merge.py - --stats

# IPv4 and IPv6 can be mixed; each family merges separately
python3 cidr_merge.py 2001:db8::/33 2001:db8:8000::/33 10.0.0.0/8
# 10.0.0.0/8
# 2001:db8::/32

# Check membership instead of merging (exit 0 = inside, 1 = outside)
python3 cidr_merge.py 192.168.0.0/16 --contains 192.168.31.23
# 192.168.31.23 is inside 192.168.0.0/16
```

Notes:

- Bare IPs are treated as host routes (`/32` or `/128`).
- Host bits in a CIDR (e.g. `10.0.0.5/24`) are masked off, not rejected.
- `--stats` prints input/output counts and covered addresses to stderr,
  so stdout stays pipe-friendly.

## Tests

```bash
python3 -m unittest discover -s tests -v
```
