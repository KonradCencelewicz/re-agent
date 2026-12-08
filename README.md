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
├── schemas/                  # JSON Schemas for the research data, plus the writing rules (README.md)
├── scripts/
│   └── validate.py           # checks a project's data against the schemas
└── projects/
    ├── <project-a>/
    │   ├── project.json      # what the app is, goals, tech stack, decisions, link to the GitHub repo
    │   ├── backlog.json      # MVP goal and researched features (mvp / next / later)
    │   ├── competition.json  # competing apps, feature comparison, takeaways
    │   ├── literature.json   # books, articles, papers about the domain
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
- Additional files (research notes, etc.) can be added per project as needed.

## Data format

The format of each file is defined in `schemas/*.schema.json`, and `schemas/README.md` explains the rules
(ids, dates, cross references). Check a project's data with:

```
python3 scripts/validate.py <project-slug>    # or --all
```

## Adding a project

Ask the agent to add a new project. It will create `projects/<project-slug>/` with the base files
(`project.json`, `backlog.json`, `competition.json`, `literature.json`) from the templates, which you can then
fill in or let the agent populate during research.

## Removing a project

Ask the agent to remove a project. It shows what will be deleted and asks you to confirm, then deletes
`projects/<project-slug>/`. Because `projects/` is git-ignored, a removed project cannot be restored from git.
