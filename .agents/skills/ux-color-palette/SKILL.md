---
name: ux-color-palette
description: Create or extend a project's color palette. Reads the existing brand, logo and CSS colors, proposes 3 distinct palettes, then expands the chosen one into roles and states (light and dark mode), checks WCAG 2.2 AA contrast with a script, and saves projects/<project-slug>/design/colors.md and tokens.css. Use when the user asks for a "color palette", "brand colors", "color scheme", a "theme", "dark mode", design tokens or color contrast checks.
argument-hint: <project-slug>
---

# UX color palette

Create or extend the color palette of one project in `projects/<project-slug>/`. All results go in
`projects/<project-slug>/design/` (call it `<design>` below), never in this skill and never in the app's repo.

Arguments: `$ARGUMENTS` (the project slug; ask if it is missing).

## Steps

1. **Read what exists.** Read `projects/<project-slug>/project.json`, then `<design>/brand.md`, `<design>/colors.md`
   and `<design>/tokens.css`. Check the app's repo (`githubUrl`, via WebFetch) for a logo and CSS colors.
   Treat colors found there as approved: never replace or remove them without asking.
2. **Ask only for what is missing.** Product and industry, audience, 3 brand adjectives, competitors, colors to
   avoid, light/dark mode. Ask in one message. Skip anything answered in `project.json`, `competition.json` or
   the design files. Ask also about main color, if user don't know yet, propose based on the answers.
3. **Start from the logo.** If a logo exists, extract its colors and build every proposal around them.
4. **Propose 3 palettes.** Make them clearly different (hue family, temperature or contrast level, not shades of
   one idea). For each give hex values for primary, secondary, accent and neutral, one reason and one risk.
   Then **stop and wait** for the user's choice. Do not write any files before they choose.
5. **Expand the chosen palette into roles:** primary, secondary, accent, background, surface, border, text
   (default and muted), success, warning, error, info. For interactive roles add hover, active, disabled and focus
   variants. Do it for light and dark mode if the project needs both; dark mode is a separate set, not an inversion.
6. **Check contrast** for every text/background and component/background pair you will use:
   ```
   python3 <this-skill-folder>/scripts/contrast.py "<foreground>" "<background>"
   ```
   WCAG 2.2 AA: 4.5:1 normal text, 3:1 large text (24px, or 18.66px bold) and UI components/focus indicators.
   Never estimate a ratio. If a pair fails, adjust the color and run the check again. If the script can't run,
   write the ratios as **unverified** and say so to the user. Disabled states are exempt but must look disabled.
7. **Never use color alone to convey meaning.** Pair status colors with an icon, text label or pattern, and links
   with an underline or other non-color cue. Write this into the usage rules.
8. **Save the results** (extend existing files, keep approved values):
   - `<design>/colors.md`: roles with hex values per mode, usage rules (do/don't), and the contrast table
     (pair, ratio, required, pass/fail; mark unverified rows).
   - `<design>/tokens.css`: CSS custom properties named by role, never by color: `--color-primary`,
     `--color-primary-hover`, `--color-text-muted`, not `--blue`. Light values in `:root`, dark values in
     `[data-theme="dark"]` and/or `@media (prefers-color-scheme: dark)`.
9. **Report** the files changed, any color you adjusted to pass contrast, and any unverified ratio.

## Example: one palette proposal

> **B. Calm Teal**: primary `#0F766E`, secondary `#334155`, accent `#F59E0B`, neutral `#F8FAFC` / `#0F172A`
> - Reason: teal reads as trustworthy and calm, fits a health app and stands apart from competitors' blue.
> - Risk: the amber accent is 2.14:1 on white, too low even for icons; use it only as a fill behind dark text.

## Rules

- One project at a time; read its files before suggesting anything.
- Keep hex values uppercase `#RRGGBB` in both files so they match.
- Ratios in docs come from the script output only.
