---
name: ux-responsive-images
description: Turn one large image into a set of small ones for different screen sizes. Resizes it to several widths in AVIF and WebP with a JPEG/PNG fallback, optionally makes a separate crop for mobile, writes a ready <picture> snippet with srcset and sizes, and saves everything in projects/<project-slug>/design/images/<image-name>/. Use when the user asks for "responsive images", image variants or sizes for breakpoints, "srcset", or to resize, compress or optimize an image for the web.
argument-hint: <project-slug> <image-path> [instructions]
---

# UX responsive images

Prepare one image (or several, one at a time) of a project for every screen size. Results go in
`projects/<project-slug>/design/images/<image-name>/`, never in this skill and never in the app's repo. If the
user names another output folder, use that. The source image is never changed.

Arguments: `$ARGUMENTS` (the project slug, the image path, optional instructions; ask if slug or image is missing).

## Steps

1. **Look at the image** (Read it) and note its subject, focal point and anything near the edges, such as text.
   SVGs need no variants: say so and stop. For a logo or app icon use `ux-logo`.
2. **Read the project.** In `project.json` check the tech stack, and in the app's repo (`githubUrl`, via WebFetch)
   the CSS breakpoints, if it has any. Some frameworks resize images themselves (for example Next.js
   `next/image`, Astro `<Image>`, Nuxt Image). If the app uses one, tell the user that a single large source may
   be enough there, and ask if they still want the files.
3. **Find out how the image is shown**: full width, half of a two-column layout, a card in a grid, and whether it
   is at the top of the page. Take it from the request, the code or mockups. If it is still unknown, ask once; if
   the user doesn't know, assume full width and say so.
4. **Choose `sizes` and widths.**
   - `sizes` says how wide the image is *shown* at each breakpoint, widest breakpoint first:
     `(min-width: 1024px) 50vw, 100vw`. Fixed containers use px: `(min-width: 1280px) 600px, 100vw`.
   - Widths are file widths, not breakpoints. Cover the shown width at each breakpoint at 1x and 2x pixel density.
     A card shown at 400px needs about 400 and 800, not 1920.
   - 4 to 6 widths are usually enough. The script's defaults (320 to 2560) suit a full-width image.
5. **Decide on a mobile crop.** Only when a wide image makes its subject too small on a phone: use `--mobile-crop`
   (for example `4:5`) with `--focus X,Y` on the subject (0 to 1, from the top left). Otherwise only resize.
6. **Write the alt text**: what the image tells the reader, in the language of the app. Use `""` only when it is
   pure decoration.
7. **Run the script** (`--help` lists all options):
   ```
   python3 <this-skill-folder>/scripts/make_variants.py <image> --out projects/<project-slug>/design/images \
     --name <image-name> --alt "<alt text>" --sizes "<sizes>" --widths <w1,w2,...> [--priority] \
     [--mobile-crop 4:5 --mobile-max 767 --focus 0.5,0.4] [--url-prefix /images/<image-name>/]
   ```
   - `--priority` is for the main image at the top of the page; all others load lazily.
   - `--force` replaces the files of an earlier run. Ask the user before using it.
   - It needs Pillow 11.3+. If it is missing, make a virtual environment in the scratchpad and run the script
     with that Python: `python3 -m venv <scratchpad>/venv && <scratchpad>/venv/bin/pip install 'pillow>=11.3'`.
     If that fails, give the user the command; don't install into the system Python.
8. **Check the result.** View the fallback image, and every crop (the Read tool may not open AVIF: convert a
   file to PNG in the scratchpad first). Check that no subject or text is cut off, colors match the source and
   there are no visible compression artifacts. If there are, raise `--quality-avif` / `--quality-webp`.
9. **Report** the folder, a short table of widths and file sizes against the source, the snippet, and anything
   assumed (layout, alt text). If the source was too small for some widths, say which size would be needed.

## Output

```
design/images/<image-name>/
├── <image-name>-<width>.avif / .webp    # one pair per width
├── <image-name>-mobile-<width>.*        # only with --mobile-crop
├── <image-name>-<width>.jpg             # fallback for old browsers (.png if transparent)
├── snippet.html                         # <picture> with srcset, sizes, width/height, alt
└── manifest.json                        # source, alt, sizes, list of files
```

## Example

> Hero photo, 4000x2250, full width on phones and half the page from 1024px, top of the page:
> `--sizes "(min-width: 1024px) 50vw, 100vw" --widths 480,768,1024,1536 --priority`

## Rules

- Never upscale: a small source gives fewer widths, and the user should know.
- Change nothing in the picture except size, crop and format.
- Metadata (including GPS location) is removed and colors are converted to sRGB; the script does both.
- To change a variant, run the script again; don't edit the files by hand.
