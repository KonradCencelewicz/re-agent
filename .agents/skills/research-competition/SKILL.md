---
name: research-competition
description: Search the internet for apps that compete with a project and record them, with the features each one offers, in projects/<project-name>/competition.json. Can also research one or more specific apps by name. Use when the user asks to find, research, analyse or update competitors, competing apps, alternatives or the competition for a project, or to add a named app as a competitor.
argument-hint: <project-name> [--app "<app name>"]... [focus, e.g. "only iOS apps" or "free apps"]
---

# Research competition

Find apps that compete with a project and record them in `projects/<project-name>/competition.json`.

Arguments: `$ARGUMENTS`
- First word: the project name.
- `--app "<app name>"` (optional, can be repeated, for example `--app "Habitica" --app "Streaks"`):
  research only these apps instead of searching for competitors. If the user names apps in plain
  words ("add Habitica to the competition"), treat them the same way.
- The rest (optional): a focus for the search. It is used only when no `--app` is given.

There are two modes:
- **Search mode** (no `--app`): find competitors (steps 3 and 4).
- **Named app mode** (`--app` given): skip step 3 and run step 4 only for the named apps.

## Steps

1. **Pick the project.** Use the project name from the arguments. If it is missing, list the folders in
   `projects/`: if there is only one, use it, otherwise ask the user. If `projects/<project-name>/` does
   not exist, stop and suggest the `new-project` skill.

2. **Read the context.**
   - `schemas/README.md` (rules for the data files) and `schemas/competition.schema.json` (the fields).
   - `project.json`: what the app is, its platform, target users, goals. If `description` is empty, ask the
     user what the app does before searching.
   - `competition.json`: which competitors, comparison rows and takeaways are already recorded.

3. **Search (search mode only).** Use `WebSearch` with several queries that describe the app from different angles:
   its category, its main idea, its platform, and phrases like "best <category> apps", "<known app>
   alternatives". Apply the focus from the arguments if one was given. Look for:
   - direct competitors: apps that solve the same problem for the same users,
   - indirect competitors: apps that solve the problem in a different way, if they are popular.

4. **Check each competitor.** Use `WebFetch` on the app's own website or its App Store / Google Play
   page to confirm its features, platform, pricing and rating. Record only what a source confirms. Skip apps
   that no longer exist or are no longer updated, unless they are well known and worth a mention.
   Aim for 5 to 10 relevant competitors, the most relevant first.

   In named app mode, first use `WebSearch` to find the app's official website and store pages. If
   the name matches more than one app, ask the user which one they mean. If you cannot find the app,
   tell the user and do not add it. If the app is already in `competition.json`, update its entry with
   the newer facts instead of adding a second one. Record the named app even if it is not a direct
   competitor: set `kind` to `indirect` and say in `summary` how it differs from the project.

5. **Update `competition.json`.**
   - **`competitors`:** one object per app: `id` (kebab-case of the name), `name`, `kind`, `order`
     (relevance rank), `summary`, `links` (at least one confirmed link, labelled "Website", "App Store",
     "Google Play", ...), `platforms`, `pricing` (`model` and a `summary` with prices and currency),
     `rating` (if the store shows one, with the date you checked it), `keyFeatures`, `strengths`, `weaknesses`
     (for example from user reviews), and `ideas`: features or approaches worth adding to the project's backlog.
     Renumber `order` across all competitors when you add new ones.
   - **`comparison`:** one row per feature that matters for the project. For each row set `project` (what
     `project.json` or `backlog.json` says it has or plans: `planned`, `yes`, `no`, `partial` or `unknown`) and
     a cell for every competitor (`yes`, `no`, `partial` or `unknown`, with a short `note` when it helps, for
     example "Premium only"). When you add a competitor, add its cell to every existing row. Add new rows
     when the research shows a feature that sets competitors apart.
   - **`takeaways`:** features that most competitors have (`expected-feature`), gaps no competitor fills well
     (`gap`), common complaints (`complaint`), market or pricing trends (`market`), and how the project's main
     idea stands out (`differentiator`). Link the competitors behind each takeaway in `competitorIds`.
     When newer research changes a takeaway, update its `text` and `updated` instead of adding a second one.
   - Do not delete or rewrite items with `addedBy: "user"`. Update an existing item only when you found newer
     facts, set its `updated` date, and say so in the report.
   - Set `lastUpdated` to today's date.

6. **Validate.** Run `python3 scripts/validate.py <project-name>` and fix every problem it reports.

7. **Report.** Summarise the competitors you added and the main takeaways. List the feature ideas from
   the research and offer to add them to `backlog.json` (MVP features first, with the `define-mvp` skill).
   Do not edit `backlog.json` unless the user agrees.

## Rules

- Never invent apps, features, prices or links. Every competitor needs a working link to its source.
- Prices, ratings and features change, so they reflect the `updated` date of each competitor.
- Do not change `.gitignore` or run git commands that change the repository.
