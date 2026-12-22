---
name: ux-logo
description: Design a logo for a project (an app, product, company or brand). Uses the project's color palette first (runs the ux-color-palette skill if there is none), asks a short brief, proposes 3 distinct SVG logo concepts, then turns the chosen one into a full logo set (horizontal, stacked, mark only, monochrome, dark mode, favicon, app icon), checks it with a script, and saves projects/<project-slug>/design/logo/ and logo.md. Use when the user asks for a "logo", "logotype", "wordmark", "brand mark", "icon for the app", "favicon" or a brand identity.
argument-hint: <project-slug> [instructions]
---

# UX logo

Design the logo of one project in `projects/<project-slug>/` (an app, a product or a company; the project folder
is the brand). All results go in `projects/<project-slug>/design/` (call it `<design>` below), never in this
skill and never in the app's repo.

Arguments: `$ARGUMENTS` (the project slug, then optional instructions; ask if the slug is missing).

## Steps

1. **Colors first.** Read `<design>/colors.md` and `<design>/tokens.css`.
   - If they are missing, tell the user the palette comes first, then run the `ux-color-palette` skill for this
     project and finish it (including the user's choice) before going on.
   - If the palette exists, use only its colors. The logo usually takes `primary`, and at most one `accent`.
     Need a color that is not in the palette? Ask the user, then add it with `ux-color-palette`, never ad hoc.
2. **Read what exists.** `project.json` (name, description, target users, goals, decisions), `<design>/brand.md`,
   `<design>/logo.md`, `competition.json` and any naming study in the project folder. Check the app's repo
   (`githubUrl`, via WebFetch) for an existing logo, favicon or app icon. Treat an existing logo as approved:
   propose a refresh only if the user asks for one.
3. **Ask only for what is missing**, in one message: the exact name and its spelling/casing, a tagline (if any),
   3 brand adjectives, logo type (wordmark, lettermark, symbol + wordmark, emblem, or "propose"), ideas or symbols
   to use or avoid, logos the user likes, where it will be used most (app icon, website header, print, social).
   Skip anything already answered in the files. For skipped questions, propose an answer and say so.
4. **Look at competitors' logos** (from `competition.json`, via WebFetch/WebSearch). Note their shapes, colors and
   clichés, so the concepts stand apart. This is not a trademark search: say so, and tell the user to run a
   proper trademark check before using the logo commercially.
5. **Propose 3 concepts.** Clearly different ideas (for example a wordmark, a geometric symbol, a lettermark), not
   three variants of one. For each: one SVG file `<design>/logo/concepts/<letter>-<short-name>.svg`, the idea
   in one sentence, why it fits the brand, and one risk. Build `<design>/logo/concepts/preview.html` that shows
   all concepts side by side on the light and dark background, at 512, 64, 32 and 16 px. Then **stop and wait**
   for the user's choice (or changes). Don't make the final set before they choose.
6. **Refine the chosen concept** with the user's feedback, then make the logo set in `<design>/logo/`:
   | File | What |
   |---|---|
   | `logo.svg` | Primary lockup (usually horizontal: mark + wordmark), light background |
   | `logo-stacked.svg` | Mark above the wordmark, for square spaces |
   | `logo-mark.svg` | Mark (symbol or lettermark) alone |
   | `logo-mark-dark.svg` | Mark alone for dark backgrounds (the light tile or mark may vanish there) |
   | `logo-dark.svg` | Primary lockup for dark backgrounds (dark-mode palette values, not an inversion) |
   | `logo-mono-black.svg`, `logo-mono-white.svg` | One color, for print, embossing, overlays on photos. Keep the mark's shape (a filled tile becomes an outline), no masks |
   | `favicon.svg` | Mark simplified for 16 to 32 px (fewer details, thicker strokes) |
   | `app-icon.svg` | Mark on a filled square background (1024 viewBox, content inside the central 80%) |
   | `preview.html` | Every file above on light, dark and mid backgrounds, and at small sizes |
   | `source/` | The generator script(s) and a `README.md` (see step 7) |
   Skip a file only if it makes no sense for this project, and say why in `logo.md`.
7. **SVG rules** (all files): a `viewBox` and no fixed size, a `<title>` with the brand name, pure vector (no
   `<image>`, scripts, web fonts or external links), colors as uppercase `#RRGGBB` from the palette, simple paths
   on a grid, 1 to 3 colors. The mark must read in one color and at 16 px. A wordmark written as `<text>` depends
   on the font: name the font in `logo.md` with its license, and say it must be outlined to paths in a vector
   editor before production use. Better: draw the letters as paths (for example monoline strokes with round caps
   on a cap height of 100), so the logo needs no font at all.
   **Generate the SVGs with a script** (glyphs, layout, variants) rather than writing each file by hand: every
   variant then stays consistent, and fixes are one change. Keep the script in `<design>/logo/source/` with a short
   `README.md` on how to run it, so the logo can be edited later.
8. **Check every file** with the script, against the palette and the backgrounds it will sit on:
   ```
   python3 <this-skill-folder>/scripts/check_logo.py <design>/logo/*.svg --palette <design>/tokens.css --on "#FFFFFF" "<dark background>"
   ```
   Fix every ERROR. The part of the logo that carries its shape needs at least 3:1 contrast on its background
   (WCAG 2.2, graphical objects); fix it with the right variant (dark, mono) rather than a new color. Never
   estimate a ratio. If the script can't run, write the checks as **unverified** and tell the user.
   **Look at the result yourself** after every round (concepts and final set), and fix what looks wrong before
   showing it to the user. Screenshot `preview.html` with headless Chromium into the scratchpad and view the PNG:
   ```
   CH=$(ls ~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | tail -1)
   "$CH" --no-sandbox --hide-scrollbars --window-size=1200,2000 --screenshot=<scratchpad>/preview.png "file://<abs path>/preview.html"
   ```
   (Playwright's Chromium; also `chromium`/`google-chrome --headless`.) Without a browser, render the SVGs with
   `rsvg-convert`, `magick`, `inkscape` or Python `cairosvg` at 16, 32 and 512 px. If nothing can render, say
   that you did not see the rendered logo and ask the user to open `preview.html`.
9. **Write `<design>/logo.md`:** the concept and what it means, the files and when to use each, colors (palette
   tokens and hex per variant), the font and its license, clear space (as a unit of the mark, for example the
   height of the letter "x"), minimum size (px and mm), do/don't rules (no stretching, recoloring, effects,
   rotating, busy photo backgrounds), the check results, and open points (trademark check, outlining the text).
10. **Record the decision.** Add a `decisions` entry to `project.json` (topic `Logo`, the chosen concept,
    `decidedBy: "user"`), set `lastUpdated` to today and validate: `python3 scripts/validate.py <project-slug>`.
11. **Report** the files made, the chosen concept, anything you changed to pass the checks, and anything not
    verified (rendering, contrast, trademark).

## Example: one concept proposal

> **B. Ember Bracket**: lettermark `W` built from two code brackets `< >` meeting at the base, ink `#18181B` with
> the right stroke in accent `#EA580C`; wordmark in Inter Bold.
> - Why: brackets say "software", the warm stroke gives one point of energy, matching "modern, bold, trustworthy".
> - Risk: at 16 px the gap between the strokes closes; the favicon drops the gap and uses one color.

## Rules

- One project at a time; read its files and palette before drawing anything.
- No colors outside the palette, no gradients or effects unless the user asks.
- Keep the concepts folder after the choice: it records what was proposed.
- Don't copy or closely imitate another brand's logo, name or style, even when the user names one they like:
  take the quality they like (for example "simple and geometric"), not the shape.
