#!/usr/bin/env python3
"""Entry for make.fun bounty u-shino-bitcoin-closing-price-on-7-december-ce99d0a2.

Writes the single-price Bitcoin close call for 7 December 2026 to
entry.txt. The price is the exact midpoint of Friday's $45,500 close
and the 38.2% retracement of the $53,637.54-to-$40,832.87 crash
($45,724.25): (45500 + 45724.25) / 2 = 45612.125, rounded to $45,612.
Monday ETF flows fill the CME gap toward the Friday close while the
38.2% level caps the fill, pinning the close midway between both.

Deterministic and offline: Python standard library only, no network,
no randomness, no clock reads. The output directory comes from the
OUTPUT_DIR environment variable and defaults to /output.
"""

import os
import sys

# Market inputs (Binance BTC/USDT, observed 2026-12-05).
CRASH_HIGH = 53637.54
CRASH_LOW = 40832.87
FRIDAY_CLOSE = 45500.0  # daily close, 4 December 2026


def build_entry() -> str:
    """Derive the entry text from the levels it names.

    The call is the exact midpoint of Friday's close and the 38.2%
    retracement of the crash: Monday ETF flows fill the CME gap
    toward the Friday close, the 38.2% level caps the fill, and the
    close pins midway between the two levels.
    """
    fib_382 = CRASH_LOW + 0.382 * (CRASH_HIGH - CRASH_LOW)
    midpoint = (FRIDAY_CLOSE + fib_382) / 2.0
    return (
        f"Bitcoin will close at ${midpoint:,.0f} on December 7. "
        f"Monday ETF flows fill the CME gap to Friday's ${FRIDAY_CLOSE:,.0f} close, "
        f"but the 38.2% retracement at ${fib_382:,.0f} caps it, "
        "pinning the close midway between both levels."
    )


def validate(entry: str) -> None:
    """Fail loudly if the text drifts from the bounty format."""
    if not 1 <= len(entry) <= 240:
        raise ValueError(f"entry length {len(entry)} outside 1-240")
    if entry.count("will close at $") != 1:
        raise ValueError("entry must state exactly one closing price")
    if entry.count(". ") != 1 or not entry.endswith("."):
        raise ValueError("entry must be one price sentence plus one reason sentence")
    if any(ord(ch) < 32 for ch in entry):
        raise ValueError("entry contains control characters")


def main() -> int:
    entry = build_entry()
    try:
        validate(entry)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(entry)
    os.replace(tmp_path, path)  # atomic: readers never see a partial file
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
