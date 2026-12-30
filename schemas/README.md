# Research data format

Each project's research is stored as JSON in `projects/<slug>/`, so that an app can read it and show it in a UI.
The JSON Schemas in this folder are the contract between the skills that write the data and any app that reads it.

| File | Schema | What it holds |
|---|---|---|
| `project.json` | `project.schema.json` | What the app is, target users, goals, tech stack, decisions, link to the GitHub repo |
| `backlog.json` | `backlog.schema.json` | The MVP goal and all proposed features (MVP, Next, Later) |
| `competition.json` | `competition.schema.json` | Competing apps, the feature comparison, takeaways |
| `literature.json` | `literature.schema.json` | Books, articles, papers and other sources |
| `feedback.json` (optional) | `feedback.schema.json` | What real users complain about, ask for, work around and like, grouped by problem |

Empty starting files are in `.agents/skills/new-project/templates/`. `feedback.json` is not created with the project:
the `research-user-feedback` skill adds it from its own `templates/` folder the first time it runs. Other research notes (for example a naming study)
can still be Markdown files in the project folder.

## Rules for writing the data

- **Validate after every change:** `python3 scripts/validate.py <slug>`. It checks the schemas, unique ids and
  cross references. Fix every problem it reports before finishing.
- **Keep the format:** UTF-8, 2-space indent, the key order of the templates. Every file starts with `$schema`
  (a relative path such as `../../schemas/backlog.schema.json`) and `schemaVersion`.
- **Dates** are `YYYY-MM-DD`. Set the file's `lastUpdated` to today whenever you change the file. Set `added` on new
  items and `updated` on items you change.
- **Ids** are kebab-case (`become`, `lally-2010-habits`, `identity-onboarding`), unique within their list, and
  **never change** once written: other files and a future UI point to them. Do not reuse the id of a deleted item.
- **Text fields** hold plain text with inline Markdown only: `*italic*`, `**bold**`, `` `code` ``, `[label](url)`.
  No headings, no line breaks, no bullet lists inside a string: use an array of strings for lists.
- **Unknown values:** use the empty forms the schema allows (`""`, `[]`, `null`, `"unknown"`). Never invent a value
  to fill a field.
- **`addedBy`** is `"user"` for items the user wrote or asked for word for word, and `"claude"` for items from research.
  Never delete or rewrite items with `addedBy: "user"`. Ask the user first.
- **Cross references:**
  - backlog `sources` point to a competitor id (`competition.json`), a literature id (`literature.json`),
    a finding id (`feedback.json`),
    `project` (`project.json`) or `user` (something the user said).
  - backlog `dependsOn` lists ids of other features.
  - project `designUrl` (optional) is the link to the project's one Claude Design canvas. Each designed feature
    is a page of it, with the feature `id` as the page's id and name.
  - backlog `designs` (optional) holds links to the feature's page: `<designUrl>#page-<feature-id>`. Only the
    `design-feature` skill writes `designUrl` and `designs`.
  - comparison rows, takeaways and the `competitorId` of feedback evidence use competitor ids.
- **Sorting:** lists are stored in the order to show them (competitors by `order`, features by `stage` and then
  `order`). When you add or move an item, renumber `order` so it stays 1, 2, 3, ... within its group.

## Changing the schemas

Bump `schemaVersion` in the schema and in every data file when a change is not backward compatible
(renaming or removing a field, changing an enum). Adding an optional field does not need a new version.
