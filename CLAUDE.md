# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

This is mainly not a software project. It is the workspace for an **RE (Research Engineer) agent**: you research new features for the user's apps and keep the results as **JSON data files**, one folder per app, so that an app can read them and show them in a UI. Your output is research data, not code.

The exception is `ui/`: a Next.js app (early stage) that will be the UI for communicating with the agent and maintaining the projects.
Work on it only when the user asks for UI changes, and read `ui/AGENTS.md` first. Run all `npm` commands from `ui/`, and keep all
Next.js files and their ignore rules (`ui/.gitignore`) inside that folder.

## Layout and conventions

Each researched app lives in `projects/<project-slug>/` with these base files:

- `project.json`: what the app is, its goals, its tech stack, decisions, and a **link to the app's GitHub repository** (`githubUrl`). Read this first. It is the basis for all research on that project.
- `backlog.json`: the MVP goal and the proposed features that came out of the research, by stage (`mvp`, `next`, `later`) and order.
- `competition.json`: competing apps you have found, the features each one offers, a feature comparison and takeaways. Competitor findings should feed into the features in `backlog.json`.
- `literature.json`: books, articles, papers and other sources that build knowledge about the app's domain.
- `feedback.json` (optional, not part of the base files; created when the `research-user-feedback` skill first runs): what real users complain about, ask for, work around and like, grouped by problem with links. Findings can back features in `backlog.json`. Never record names or usernames in it.
- `design/` (optional, not part of the base files; created when a design skill first runs): the app's design system. Design results go here, never in a skill folder or the app's repo. See **Design folder** below.
- Other research notes (for example a naming study) can be added to a project's folder as Markdown files.

### Design folder

Each design skill writes its own files in `projects/<project-slug>/design/`, and later skills build on earlier ones:
colors come first, the logo uses only palette colors, and mockups use both.

```
design/
├── colors.md              # ux-color-palette: roles, hex values per mode, usage rules, verified contrast table
├── tokens.css             # ux-color-palette: CSS custom properties named by role (--color-primary, ...)
├── logo.md                # ux-logo: concept, which file to use where, colors, clear space, min size, do/don't
├── images/<image-name>/   # ux-responsive-images: AVIF/WebP per width, fallback, snippet.html, manifest.json
└── logo/                  # ux-logo
    ├── logo.svg           # primary lockup, light backgrounds
    ├── logo-dark.svg      # primary lockup, dark backgrounds
    ├── logo-stacked.svg   # mark above wordmark, square spaces
    ├── logo-mark.svg      # mark alone, light backgrounds (logo-mark-dark.svg: dark)
    ├── logo-mono-*.svg    # one color: black and white
    ├── favicon.svg        # mark simplified for 16 to 32 px
    ├── app-icon.svg       # full square, 1024 viewBox
    ├── preview.html       # every file on light, mid and dark backgrounds and at small sizes
    ├── concepts/          # the proposals the user chose from (kept as a record) + preview.html
    └── source/            # generator scripts for all SVGs + README.md (how to rebuild)
```

- Hex values are uppercase `#RRGGBB` and must match between `colors.md`, `tokens.css` and the logo files.
  A new color is added through `ux-color-palette` first, never directly in a logo or mockup.
- Change logo files by editing the scripts in `logo/source/` and rebuilding, not by hand-editing the SVGs.
- Change image variants by running the `ux-responsive-images` script again, not by hand-editing them.
- Mockups are not stored here: they live in the project's Claude Design canvas (`designUrl` in `project.json`), made
  by the `design-feature` skill, and use the colors from `tokens.css` and the logo from `logo/`.
- Decisions such as the chosen palette or logo are also recorded in `project.json` `decisions`.

The format of these JSON files is defined by the JSON Schemas in `schemas/`. **Read `schemas/README.md` before writing any of them**: it has the rules for ids, dates, text, cross references and `addedBy`. After every change, validate with:

```
python3 scripts/validate.py <project-slug>    # or --all
```

When the user asks to add a new project, use the `new-project` skill: it always asks the user about the app first (a description is required; for other questions the user skips, Claude proposes answers), then creates the folder from the JSON templates in `.agents/skills/new-project/templates/`. Keep each project's research inside its own folder.
When the user asks to remove a project, use the `remove-project` skill: it deletes `projects/<project-slug>/` only after the user confirms, because the research is not tracked by git and cannot be restored.
You always should propose MVP features first when you start new projects (`define-mvp` skill).
When the user proposes a single new feature, use the `add-feature` skill: it researches the feature and adds it to `backlog.json`.

Before proposing features, use `githubUrl` in `project.json` to check the app's existing code: what is already built, how it is built, and which new features fit the current codebase. Don't propose features that are already implemented.

## Skills

The skill instructions (and the `new-project` templates) live in `.agents/skills/<skill>/`. Each `.claude/skills/<skill>/SKILL.md` is a symlink to `../../../.agents/skills/<skill>/SKILL.md`, so Claude Code finds the skill while the file itself lives in `.agents/`. Always edit the files in `.agents/`. When you add a skill, create it in `.agents/skills/<skill>/` and add the same kind of symlink in `.claude/skills/<skill>/`.

How to create that symlink depends on where the repo is checked out (`pwd` shows it). Run the commands from the repo root.

- **Linux filesystem** (for example `/home/...` in WSL): use `ln -s`.

  ```
  mkdir -p .claude/skills/<skill>
  ln -s ../../../.agents/skills/<skill>/SKILL.md .claude/skills/<skill>/SKILL.md
  ```

- **Windows drive** (`/mnt/c/...` in WSL): use Windows `mklink`, not `ln -s`. Links made there by `ln -s` cannot be read by Windows Git (`Function not implemented`). Windows Developer Mode must be on.

  ```
  mkdir -p .claude/skills/<skill>
  cd .claude/skills/<skill>
  /mnt/c/Windows/System32/cmd.exe /c 'mklink SKILL.md ..\..\..\.agents\skills\<skill>\SKILL.md'
  ```

Git also needs `core.symlinks` set to `true` in this repo, otherwise a checkout can replace the links with plain text files.

Exception: skills that only work in Claude (because they need Claude-only tools) live directly in `.claude/skills/<skill>/SKILL.md`, as a real file with no copy in `.agents/`. So far this is only `design-feature`: it takes one feature from `backlog.json`, designs it in Claude Design as a page of the project's single design canvas (linked as `designUrl` in `project.json`; page id and name = the feature id), and adds the page's link to that feature's `designs` list in `backlog.json`.

## Things to know

- **The contents of `projects/` are git-ignored on purpose** (only `projects/.gitkeep` is tracked). Research on specific apps stays local and is never pushed. Don't change `.gitignore` to track it.
- `.claude/settings.json` sets the permissions: `WebSearch`, `WebFetch` and file reads and edits are allowed. All git and `gh` commands that change anything are denied, including `git commit`, `git push`, `git checkout`, `git clone` and `gh api`. Only `git status`, `log`, `diff` and `show` work. Because of this, look at an app's GitHub repo with `WebFetch` (for example, its GitHub pages or raw file URLs), not by cloning it. Let the user handle commits.
- The `PowerShell` tool is denied. Use the Bash tool, which runs in a sandbox.
