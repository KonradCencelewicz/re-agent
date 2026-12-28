#!/usr/bin/env python3
"""Make responsive variants of one image: several widths, AVIF + WebP, one JPEG/PNG fallback.

Writes <out>/<name>/ with the image files, snippet.html (a ready <picture>) and manifest.json.
Never upscales and never changes the source file. Needs Pillow 11.3+ (AVIF support).

Example:
  make_variants.py hero.jpg --out design/images --name hero --alt "Team at work" \
      --sizes "(min-width: 1024px) 50vw, 100vw" --widths 480,768,1024,1536 --priority
"""
import argparse
import html
import io
import json
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageCms, ImageOps, features
except ImportError:
    sys.exit("ERROR: Pillow is missing. Install it in a virtual environment: pip install 'pillow>=11.3'")

DEFAULT_WIDTHS = "320,480,640,768,1024,1280,1536,1920,2560"
FALLBACK_WIDTH = 1280
MIME = {"avif": "image/avif", "webp": "image/webp"}


def parse_widths(text):
    try:
        widths = sorted({int(w) for w in text.split(",")})
    except ValueError:
        raise argparse.ArgumentTypeError("use whole numbers, for example 480,768,1024")
    if widths[0] < 1:
        raise argparse.ArgumentTypeError("widths must be positive")
    return widths


def parse_ratio(text):
    match = re.fullmatch(r"(\d+):(\d+)", text)
    if not match or "0" in (match[1], match[2]):
        raise argparse.ArgumentTypeError("use W:H, for example 4:5")
    return int(match[1]), int(match[2])


def parse_focus(text):
    try:
        x, y = (float(v) for v in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("use X,Y, for example 0.5,0.3")
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise argparse.ArgumentTypeError("X and Y must be between 0 and 1")
    return x, y


def parse_quality(text):
    if not text.isdigit() or not 1 <= int(text) <= 100:
        raise argparse.ArgumentTypeError("use a whole number from 1 to 100")
    return int(text)


def load(path):
    """Open, apply EXIF rotation, convert to sRGB. Returns an RGB or RGBA image without metadata."""
    if path.suffix.lower() in (".svg", ".svgz"):
        sys.exit("ERROR: SVG scales by itself; use the one file at every size.")
    try:
        im = Image.open(path)
        if getattr(im, "is_animated", False):
            sys.exit("ERROR: animated images are not supported; use a video (MP4/WebM) instead.")
        im = ImageOps.exif_transpose(im)
    except (OSError, Image.DecompressionBombError) as err:
        sys.exit(f"ERROR: cannot read {path}: {err}")
    if im.mode.startswith("I") or im.mode == "F":
        sys.exit(f"ERROR: {im.mode} (high bit depth grayscale) is not supported; export the image as 8-bit first.")

    icc = im.info.get("icc_profile")
    alpha = None
    if im.has_transparency_data:
        im = im.convert("RGBA")
        alpha = im.getchannel("A")
        if alpha.getextrema()[0] == 255:  # alpha channel present but fully opaque
            alpha = None
        im = im.convert("RGB")
    elif im.mode == "P":
        im = im.convert("RGB")
    if icc:
        try:
            im = ImageCms.profileToProfile(
                im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"), outputMode="RGB")
        except (ImageCms.PyCMSError, OSError, ValueError) as err:
            print(f"WARNING: color profile ignored, check the colors: {err}")
    im = im.convert("RGB")
    if alpha:
        im.putalpha(alpha)
    im.info.clear()  # no EXIF/GPS or profile reaches the output
    return im


def crop_to(im, ratio, focus):
    """Largest crop with the given ratio, centered as near to the focal point as the edges allow."""
    rw, rh = ratio
    w, h = im.size
    cw, ch = (w, max(1, round(w * rh / rw))) if w * rh <= h * rw else (max(1, round(h * rw / rh)), h)
    left = min(max(round(focus[0] * w - cw / 2), 0), w - cw)
    top = min(max(round(focus[1] * h - ch / 2), 0), h - ch)
    return im.crop((left, top, left + cw, top + ch))


def usable_widths(wanted, source_width):
    """Drop widths above the source; then offer the source width itself as the largest."""
    widths = [w for w in wanted if w <= source_width]
    if len(widths) < len(wanted) and source_width not in widths:
        widths.append(source_width)
    return widths


def resize(im, width):
    if width == im.width:
        return im
    return im.resize((width, max(1, round(im.height * width / im.width))), Image.Resampling.LANCZOS)


def save(im, path, fmt, args):
    options = {
        "avif": {"quality": args.quality_avif, "speed": 5},
        "webp": {"quality": args.quality_webp, "method": 6},
        "jpg": {"quality": args.quality_jpeg, "optimize": True, "progressive": True},
        "png": {"optimize": True},
    }[fmt]
    im.save(path, {"jpg": "JPEG"}.get(fmt, fmt.upper()), **options)
    return {"file": path.name, "format": fmt, "width": im.width, "height": im.height, "bytes": path.stat().st_size}


def make_set(im, stem, widths, folder, args):
    files = []
    for width in usable_widths(widths, im.width):
        small = resize(im, width)
        for fmt in ("avif", "webp"):
            files.append(save(small, folder / f"{stem}-{width}.{fmt}", fmt, args))
    return files


def sources(files, sizes, prefix, media=None):
    lines = []
    for fmt in ("avif", "webp"):
        chosen = [f for f in files if f["format"] == fmt]
        srcset = ", ".join(f"{prefix}{f['file']} {f['width']}w" for f in chosen)
        largest = chosen[-1]
        attrs = [f'media="{media}"'] if media else []
        attrs += [f'type="{MIME[fmt]}"', f'srcset="{html.escape(srcset)}"', f'sizes="{html.escape(sizes)}"',
                  f'width="{largest["width"]}"', f'height="{largest["height"]}"']
        lines.append("  <source " + " ".join(attrs) + ">")
    return lines


def clear_previous(folder):
    """Delete only the files that an earlier run listed in its manifest."""
    manifest = folder / "manifest.json"
    if not manifest.exists():
        sys.exit(f"ERROR: {folder} is not empty and has no manifest.json; choose another --name.")
    for entry in json.loads(manifest.read_text(encoding="utf-8"))["files"]:
        if Path(entry["file"]).name == entry["file"]:
            (folder / entry["file"]).unlink(missing_ok=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("image", type=Path)
    p.add_argument("--out", type=Path, required=True, help="parent folder; files go in <out>/<name>/")
    p.add_argument("--name", help="kebab-case name (default: from the file name)")
    p.add_argument("--alt", required=True, help='alt text; "" only for a decorative image')
    p.add_argument("--sizes", default="100vw", help="the HTML sizes attribute: how wide the image is shown")
    p.add_argument("--widths", type=parse_widths, default=DEFAULT_WIDTHS, help=f"default {DEFAULT_WIDTHS}")
    p.add_argument("--crop", type=parse_ratio, help="crop the main image, for example 16:9")
    p.add_argument("--mobile-crop", type=parse_ratio, help="a second crop for small screens, for example 4:5")
    p.add_argument("--mobile-max", type=int, default=767, help="largest viewport (px) for the mobile crop")
    p.add_argument("--mobile-widths", type=parse_widths, default="320,480,640,768,1080,1536")
    p.add_argument("--mobile-sizes", default="100vw")
    p.add_argument("--focus", type=parse_focus, default="0.5,0.5", help="focal point X,Y from 0 to 1, for crops")
    p.add_argument("--priority", action="store_true", help="main image at the top of the page: load it first")
    p.add_argument("--url-prefix", default="", help="put before file names in the snippet, for example /images/hero/")
    p.add_argument("--quality-avif", type=parse_quality, default=60)
    p.add_argument("--quality-webp", type=parse_quality, default=80)
    p.add_argument("--quality-jpeg", type=parse_quality, default=80)
    p.add_argument("--force", action="store_true", help="replace the files of an earlier run")
    args = p.parse_args()

    if not features.check("avif") or not features.check("webp"):
        sys.exit("ERROR: this Pillow has no AVIF or WebP support; install 'pillow>=11.3'.")
    if not args.image.is_file():
        sys.exit(f"ERROR: no such file: {args.image}")
    name = args.name or re.sub(r"[^a-z0-9]+", "-", args.image.stem.lower()).strip("-")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        sys.exit("ERROR: --name must be kebab-case (a-z, 0-9, -).")

    source = load(args.image)
    main_image = crop_to(source, args.crop, args.focus) if args.crop else source
    folder = args.out / name
    if args.image.resolve().parent == folder.resolve():
        sys.exit("ERROR: the source is inside the output folder; move it or choose another --name.")
    if folder.exists() and any(folder.iterdir()):
        if not args.force:
            sys.exit(f"ERROR: {folder} already has files; use --force to replace an earlier run.")
        clear_previous(folder)
    folder.mkdir(parents=True, exist_ok=True)

    if main_image.width < max(args.widths):
        print(f"NOTE: the image is {main_image.width}px wide; larger widths are skipped (no upscaling).")
    mobile = []
    if args.mobile_crop:
        mobile = make_set(crop_to(source, args.mobile_crop, args.focus), f"{name}-mobile", args.mobile_widths,
                          folder, args)
    files = make_set(main_image, name, args.widths, folder, args)
    fmt = "png" if source.mode == "RGBA" else "jpg"
    small = resize(main_image, min(FALLBACK_WIDTH, max(f["width"] for f in files)))
    fallback = save(small, folder / f"{name}-{small.width}.{fmt}", fmt, args)

    lines = ["<picture>"]
    if mobile:
        lines += sources(mobile, args.mobile_sizes, args.url_prefix, f"(max-width: {args.mobile_max}px)")
    lines += sources(files, args.sizes, args.url_prefix)
    loading = 'fetchpriority="high"' if args.priority else 'loading="lazy" decoding="async"'
    lines += [f'  <img src="{html.escape(args.url_prefix + fallback["file"])}" width="{fallback["width"]}" '
              f'height="{fallback["height"]}" alt="{html.escape(args.alt)}" {loading}>', "</picture>", ""]
    (folder / "snippet.html").write_text("\n".join(lines), encoding="utf-8")

    everything = mobile + files + [fallback]
    manifest = {
        "source": {"file": args.image.name, "width": source.width, "height": source.height,
                   "bytes": args.image.stat().st_size},
        "alt": args.alt, "sizes": args.sizes, "files": everything,
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Source: {args.image.name} {source.width}x{source.height}, {args.image.stat().st_size / 1024:.0f} KB")
    for f in everything:
        print(f"  {f['file']:<40} {f['width']}x{f['height']:<6} {f['bytes'] / 1024:8.1f} KB")
    print(f"Saved {len(everything)} images, snippet.html and manifest.json in {folder}")


if __name__ == "__main__":
    main()
