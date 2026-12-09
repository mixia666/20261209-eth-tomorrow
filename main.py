#!/usr/bin/env python3
"""ETH Tomorrow: Sharpest Price Call Wins (make.fun).

Writes a single sharp ETH call for the next trading day to
/output/entry.txt: one direction, one checkable catalyst, one exact
invalidation price. No network access: the call was fixed at build time
against the live ETH price (CoinGecko, 2026-12-09 21:53 CST: $1,477.97),
so the program is fully deterministic and runs in a no-network sandbox.
"""

import os
import re
import sys

# The call: long ETH. Catalyst: BlackRock's ETHA spot ETF logging a
# second straight $100M+ net-inflow day (checkable next day via Farside /
# ETF flow trackers). Invalidation: a daily close below $1,430, about
# 3.2% under the $1,477.97 reference price, which kills the long thesis.
CALL = (
    "ETH rallies to $1,540 tomorrow as BlackRock's ETHA logs a second "
    "straight $100M+ inflow day; the call is dead if ETH closes below $1,430."
)

MAX_CHARS = 240

# Reference price the call was built against (CoinGecko, 2026-12-09).
REFERENCE_PRICE = 1477.97


def validate(text: str) -> None:
    """Enforce the gate: 1-240 UTF-8 chars, not only whitespace."""
    if not text.strip():
        raise ValueError("entry is empty or only whitespace")
    n = len(text.encode("utf-8"))
    if n < 1 or n > MAX_CHARS:
        raise ValueError(f"entry is {n} chars, must be 1-{MAX_CHARS}")
    sentences = [s for s in text.replace(";", ".").split(".") if s.strip()]
    if not (1 <= len(sentences) <= 2):
        raise ValueError(f"entry must be 1-2 sentences, got {len(sentences)}")
    # Judge brief: one direction, one checkable catalyst, one exact
    # invalidation price, all mutually consistent with the reference.
    if not re.search(r"\brallies\b|\bfalls\b|\bdrops\b", text, re.I):
        raise ValueError("entry states no direction")
    if "ETHA" not in text or "inflow" not in text:
        raise ValueError("entry names no specific catalyst")
    # Only full price levels (with a thousands comma, e.g. $1,540) count;
    # "$100M" in the catalyst is a flow size, not a price level.
    prices = [float(p.replace(",", "")) for p in re.findall(r"\$(\d{1,3},\d{3})", text)]
    if len(prices) != 2:
        raise ValueError(f"entry must pin exactly two prices, got {prices}")
    target, invalidation = prices
    if not (invalidation < REFERENCE_PRICE < target):
        raise ValueError(
            f"inconsistent levels: invalidation ${invalidation:,.0f} must be "
            f"below reference ${REFERENCE_PRICE:,.2f}, target ${target:,.0f} above it"
        )


def main() -> int:
    validate(CALL)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(CALL)
    print(f"wrote /output/entry.txt ({len(CALL.encode('utf-8'))} chars)")
    print(CALL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
