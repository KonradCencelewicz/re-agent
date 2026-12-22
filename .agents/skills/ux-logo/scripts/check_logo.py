#!/usr/bin/env python3
"""Check logo SVG files: structure, palette colors and contrast. Plain Python 3, no dependencies.

Usage:
  python3 check_logo.py <logo.svg> [<logo.svg> ...] [--palette <tokens.css|colors.md>] [--on <bg-hex> ...]

  --palette  every color in the logo must be one of the #RRGGBB values in this file (the project's palette).
  --on       background colors the logo will sit on; prints the WCAG contrast of each logo color on each one.
             A logo needs >= 3:1 (graphical object) for the part that carries the shape.

Exit code: 0 no errors (warnings allowed), 1 errors found, 2 bad usage.
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET

SVG_NS = "{http://www.w3.org/2000/svg}"
HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
NAMED_OK = {"none", "transparent", "currentcolor", "inherit"}
COLOR_PROPS = ("fill", "stroke", "stop-color", "color")


def norm_hex(value):
    h = value.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h.upper()


def luminance(hex_):
    def lin(v):
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def tag(el):
    return el.tag.replace(SVG_NS, "")


def color_values(el):
    """Yield raw color values from presentation attributes and the style attribute."""
    for prop in COLOR_PROPS:
        if prop in el.attrib:
            yield el.attrib[prop]
    for decl in el.attrib.get("style", "").split(";"):
        if ":" in decl:
            key, val = decl.split(":", 1)
            if key.strip() in COLOR_PROPS:
                yield val


def check_file(path, palette):
    errors, warnings, colors = [], [], set()
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as err:
        return [f"cannot parse: {err}"], [], colors

    if tag(root) != "svg":
        errors.append("root element is not <svg>")
    if "viewBox" not in root.attrib:
        errors.append("missing viewBox on <svg> (the logo will not scale)")
    if not any(tag(c) == "title" for c in root):
        warnings.append("no <title> child of <svg> (add the brand name for screen readers)")

    styles_text = ""
    for el in root.iter():
        t = tag(el)
        if t in ("image", "foreignObject", "script"):
            errors.append(f"<{t}> is not allowed (logos must be pure vector, no scripts)")
        if t == "style":
            styles_text += el.text or ""
        if t == "text":
            warnings.append("<text> element: the wordmark depends on an installed font; "
                            "outline it to paths before production use")
        if t in ("filter", "mask") or "filter" in el.attrib:
            warnings.append(f"<{t}> / filter effects: may not survive export or small sizes")
        for attr, val in el.attrib.items():
            if attr.endswith("href") and re.match(r"\s*(https?:|//|data:)", val):
                errors.append(f"external or embedded reference: {attr}=\"{val[:40]}\"")
        for val in color_values(el):
            v = val.strip()
            if v.lower() in NAMED_OK or v.startswith("url("):
                continue
            m = HEX_RE.fullmatch(v)
            if m:
                colors.add(norm_hex(v))
            else:
                errors.append(f"color \"{v}\" is not hex: use #RRGGBB from the palette")
    for m in HEX_RE.finditer(styles_text):
        colors.add(norm_hex(m.group()))
    if "@import" in styles_text or "url(http" in styles_text:
        errors.append("<style> loads an external resource (web font or file)")

    # Deduplicate repeated warnings, keep order.
    warnings = list(dict.fromkeys(warnings))
    errors = list(dict.fromkeys(errors))

    if len(colors) > 3:
        warnings.append(f"{len(colors)} colors: most strong logos use 1 to 3")
    if palette is not None:
        off = sorted(c for c in colors if c not in palette)
        if off:
            errors.append("colors not in the palette: " + ", ".join(off))
    return errors, warnings, colors


def main(argv):
    p = argparse.ArgumentParser(description="Check logo SVG files.")
    p.add_argument("files", nargs="+")
    p.add_argument("--palette", help="tokens.css or colors.md with the allowed #RRGGBB values")
    p.add_argument("--on", nargs="*", default=[], help="background hex colors to check contrast against")
    args = p.parse_args(argv)

    palette = None
    if args.palette:
        try:
            with open(args.palette, encoding="utf-8") as f:
                palette = {norm_hex(m.group()) for m in HEX_RE.finditer(f.read())}
        except OSError as err:
            print(f"cannot read palette: {err}", file=sys.stderr)
            return 2
    backgrounds = []
    for bg in args.on:
        if not HEX_RE.fullmatch(bg.strip()):
            print(f'invalid background "{bg}" (use #RRGGBB)', file=sys.stderr)
            return 2
        backgrounds.append(norm_hex(bg.strip()))

    failed = False
    for path in args.files:
        errors, warnings, colors = check_file(path, palette)
        status = "FAIL" if errors else "OK"
        failed |= bool(errors)
        print(f"{path}: {status}  colors: {', '.join(sorted(colors)) or 'none'}")
        for e in errors:
            print(f"  ERROR   {e}")
        for w in warnings:
            print(f"  WARN    {w}")
        for bg in backgrounds:
            for c in sorted(colors):
                r = contrast(c, bg)
                mark = "PASS" if r >= 3 else "low "
                print(f"  {mark}    {c} on {bg}: {r:.2f}:1 (needs >= 3:1 for the shape-carrying part)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
