#!/usr/bin/env python3
"""WCAG 2.2 contrast ratio between two hex colors. Plain Python 3, no dependencies.

Usage: python3 contrast.py <foreground> <background>   e.g. python3 contrast.py "#777777" "#FFFFFF"
"""
import re
import sys


def parse_hex(value):
    hex_ = value.strip().lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{3}", hex_):
        hex_ = "".join(c * 2 for c in hex_)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", hex_):
        raise ValueError(f'Invalid hex color: "{value}" (use #RGB or #RRGGBB)')
    return [int(hex_[i:i + 2], 16) for i in (0, 2, 4)]


def luminance(rgb):
    """Relative luminance, as defined in WCAG 2.x."""
    def lin(v):
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(fg, bg):
    hi, lo = sorted((luminance(parse_hex(fg)), luminance(parse_hex(bg))), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def main(argv):
    if len(argv) != 2:
        print("Usage: python3 contrast.py <foreground-hex> <background-hex>", file=sys.stderr)
        return 2
    fg, bg = argv
    try:
        ratio = contrast(fg, bg)
    except ValueError as err:
        print(err, file=sys.stderr)
        return 2
    # Display is rounded to 2 decimals; pass/fail always uses the exact ratio (4.499 shows 4.50 but FAILS).
    mark = lambda ok: "PASS" if ok else "FAIL"
    print(f"{fg} on {bg}: {ratio:.2f}:1 (exact {ratio:.4f})")
    print(f"AA normal text (>= 4.5:1):       {mark(ratio >= 4.5)}")
    print(f"AA large text (>= 3:1):          {mark(ratio >= 3)}")
    print(f"AA UI components (>= 3:1):       {mark(ratio >= 3)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
