# re-agent
Research Engineer Agent

## About

This repository hosts an **RE (Research Engineer) agent** whose job is to research new features for my apps.
For each app it keeps track of what the project is about, explores ideas, and collects feature proposals
in a structured, per-project backlog.

The agent also researches the **competition**: it identifies competing apps, records them in `competition.json`,
and analyses which features those apps offer. These findings feed into the feature ideas in the backlog.

All research is stored as **JSON** that follows the schemas in `schemas/`, so another app can read it and show it in a UI.

You can add as many projects as you want. Each project gets its own directory inside the `projects/` folder,
so research for different apps stays separated.

## Structure

```
re-agent/
├── README.md
├── Makefile                  # shortcuts for running the UI (see "UI" below)
├── schemas/                  # JSON Schemas for the research data, plus the writing rules (README.md)
├── scripts/
│   └── validate.py           # checks a project's data against the schemas
├── ui/                       # Next.js app: the UI for the agent and the projects (see "UI" below)
└── projects/
    ├── <project-a>/
    │   ├── project.json      # what the app is, goals, tech stack, decisions, link to the GitHub repo
    │   ├── backlog.json      # MVP goal and researched features (mvp / next / later)
    │   ├── competition.json  # competing apps, feature comparison, takeaways
    │   ├── literature.json   # books, articles, papers about the domain
    │   ├── feedback.json     # optional: what real users complain about and ask for
    │   ├── design/           # optional: color palette, logo (see "Design" below)
    │   └── ...               # other research notes for this project (Markdown)
    └── <project-b>/
        └── ...
```

- **`projects/`** – root folder for all researched apps.
- **`projects/<project-slug>/`** – one directory per app, created by the agent when a new project is added.
- **`project.json`** – project description and context the agent uses as the basis for research. It also stores
  a **link to the app's GitHub repository**, so the agent can check the existing code: what is already
  implemented, how it is built, and which new features fit the current codebase.
- **`backlog.json`** – the MVP goal and the proposed features resulting from the research.
- **`competition.json`** – competing apps found by the agent, the features each one offers, and a comparison.
- **`literature.json`** – books, articles, papers and other sources that build knowledge about the app's domain.
- **`feedback.json`** – optional; what real users complain about, ask for, work around and like (from reviews, forums,
  GitHub issues or your own interview notes), grouped by problem. Created by the `research-user-feedback` skill.
- **`design/`** – optional; the app's design system (color palette, logo), created by the design skills.
- Additional files (research notes, etc.) can be added per project as needed.

## Data format

The format of each file is defined in `schemas/*.schema.json`, and `schemas/README.md` explains the rules
(ids, dates, cross references). Check a project's data with:

```
python3 scripts/validate.py <project-slug>    # or --all
```

## Design

The agent can also build a project's visual identity. Each step builds on the one before:

1. **Color palette** (`ux-color-palette`): proposes 3 palettes, then expands the chosen one into roles for light
   and dark mode with verified WCAG contrast.
2. **Logo** (`ux-logo`): uses only the palette's colors, proposes 3 SVG concepts, then makes the full logo set.
3. **Mockups** (`design-feature`, Claude only): designs backlog features as pages of the project's Claude Design
   canvas (linked as `designUrl` in `project.json`), using the palette and the logo.

**Responsive images** (`ux-responsive-images`) can run at any time: it turns one large image into small AVIF and WebP
files for different screen sizes, with a `<picture>` snippet to paste into the app. It needs Python with Pillow 11.3+.

Results are stored in `projects/<project-slug>/design/`:

```
design/
├── colors.md         # palette: roles, hex values per mode, usage rules, contrast table
├── tokens.css        # palette as CSS custom properties (--color-primary, ...)
├── logo.md           # logo concept, which file to use where, clear space, minimum size, do/don't
├── images/           # one folder per image: variants by width, snippet.html, manifest.json
└── logo/
    ├── *.svg         # logo, logo-dark, logo-stacked, logo-mark(-dark), logo-mono-black/white, favicon, app-icon
    ├── preview.html  # every logo file on light, mid and dark backgrounds and at small sizes
    ├── concepts/     # the proposed concepts, kept as a record
    └── source/       # scripts that generate the SVGs, with a README on how to rebuild them
```

Mockups are not stored here: they live in the Claude Design canvas.

## UI

`ui/` contains a Next.js app that will be the UI for communicating with the agent and maintaining the projects.
It is at an early stage. Run it from the repo root with `make`:

```
make install    # install the dependencies (first time only)
make dev        # start the dev server at http://localhost:3000
make build      # build for production
make start      # serve the production build (run make build first)
make lint       # check the code with ESLint
```

`make` alone lists all commands. Without `make`, run the matching `npm` commands inside `ui/`
(for example `npm run dev`).

## Git hooks

[Husky](https://typicode.github.io/husky/) runs these checks on every commit. The hooks are in `ui/.husky/`:

- **`pre-commit`**: lints the UI code with ESLint.
- **`commit-msg`**: checks the commit message with commitlint. Messages must follow
  [Conventional Commits](https://www.conventionalcommits.org/), for example `feat(ui): add project list`.

`make install` sets the hooks up, so run it once after cloning, even if you don't work on the UI. To check that
they are active:

```
git config core.hooksPath    # should print ui/.husky/_
```

If it prints nothing, run `npm --prefix ui run prepare` from the repo root. To skip the hooks for one commit,
use `git commit --no-verify`.

## Adding a project

Ask the agent to add a new project. It will create `projects/<project-slug>/` with the base files
(`project.json`, `backlog.json`, `competition.json`, `literature.json`) from the templates, which you can then
fill in or let the agent populate during research.

## Removing a project

Ask the agent to remove a project. It shows what will be deleted and asks you to confirm, then deletes
`projects/<project-slug>/`. Because `projects/` is git-ignored, a removed project cannot be restored from git.
