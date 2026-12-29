---
name: design-feature
description: Take one feature from projects/<project-name>/backlog.json and design it in Claude Design, as a page of the project's single design canvas (one link for all mockups, stored as `designUrl` in project.json; one page per feature, named by the feature id). Based on the project's goals, target users, tech stack, MVP goal and the competitor and literature research. Always adds the page's link to the feature itself (its `designs` list in backlog.json). Use when the user asks to design, mock up, prototype, restyle or visualize a backlog feature, task or screen. Claude-only skill.
argument-hint: <project-name> [<feature-id or "feature title">] [instructions]
---

# Design feature

Turn one backlog feature into a visual design in Claude Design. Claude Design now lives in Claude: a design
is an artifact made from the account's **Design type** with the `claude-artifacts` tools.

This skill is for Claude only (it needs the `claude-artifacts` tools), so it lives in `.claude/skills/` and has
no copy in `.agents/skills/`.

## One canvas per project, one page per feature

- Each project has **exactly one** Design canvas, titled `<Project name> – Designs`. Its link is stored in
  `project.json` as `designUrl`, so the user has one link to all mockups. Never create a second canvas for a
  project.
- Each designed feature is **one page** of that canvas. The page's `id` and its `name` are both the feature's
  `id` from `backlog.json` (for example `habit-setup`).
- The page's artboards live in a folder named after the feature id: `project/<feature-id>/<Screen>.dc.html`
  (for example `project/habit-setup/New-habit-empty.dc.html`). Links between artboards of one page are relative
  (`href="New-habit-saved.dc.html"`), so they stay inside the folder.
- In `project/canvas.json`, every `boards` entry and every `notes` entry of the feature carries
  `"page": "<feature-id>"`. Each page has its own layout space: lay its frames out from `x: 0, y: 0`.
- The link to one feature's page is `<designUrl>#page-<feature-id>`.
- Page ids may hold only letters, digits, `-` and `_`, at most 40 characters, and a canvas holds at most 40 pages.
  If a feature id is longer than 40 characters, or the canvas already has 40 pages, stop and tell the user.

Arguments: `$ARGUMENTS`
- First word: the project name.
- Then (optional): the feature's `id` or its title, for example `identity-votes` or `"Identity votes"`.
- Anything after that: the user's instructions for this design (for example "restyle to match X" or a picture).

## Steps

1. **Get the inputs.**
   - Project: from the arguments. If it is missing, list the folders in `projects/`: if there is only one, use it,
     otherwise ask the user. If `projects/<project-name>/` does not exist, stop and suggest the `new-project` skill.
   - Feature: find it in `backlog.json` by `id`, or by title (case ignored). If it is missing or not found, list
     the features that are not `done` or `rejected`, grouped by stage and sorted by `order`
     (`id`, title, one-line description), and ask the user to pick one.
   - If `backlog.json` has no features, stop and suggest the `define-mvp` or `add-feature` skill.
   - If the feature's `status` is `rejected`, ask the user before designing it.

2. **Read the context.**
   - `project.json`: description, target users, goals, tech stack (platforms), constraints, `decisions` and
     `designUrl`.
   - `backlog.json`: `mvpGoal` (core loop, differentiator), the chosen feature (description, details, why), the
     features in its `dependsOn`, and the other features of the same stage, so the design fits the screens
     around it (navigation, shared components) without designing them.
   - `competition.json` and `literature.json`: the entries the feature's `sources` point to. Use how competitors
     present the feature (what to copy, what users complain about) and the ideas from the literature
     (for example the wording and the concepts the app is based on).
   - `feedback.json` (if it exists): the findings the feature's `sources` point to, so the design solves those problems.
   - If `githubUrl` is set, use `WebFetch` on the repository to look for an existing UI (screens, theme, colors,
     component library) the design should match.

3. **Open the project's canvas.**
   - If `designUrl` is set: `read_file` its `project/canvas.json` (with the canvas's slug from `get_artifact`
     on the link). Its `pages` are the features designed so far.
   - If the canvas has a page with this feature's id, show the page link and ask the user whether to update
     that page's screens or redesign the page (replace its artboards). Never add a second page for the same
     feature. If the user's instructions already say which (for example "redesign it"), go on without asking.
   - If `designUrl` is `null`, the canvas is made in step 5. Call `list_artifacts` with the Design type's name
     as `type` (and `query` set to the project name): if it finds a Design canvas of this project that is not
     linked yet, ask the user whether to use it as the project's canvas.
   - `list_artifacts` with type `Design System` shows design systems. If the project uses one, it comes first.

3a. **Check the other pages and keep their style (always, before every new design).** All pages of a project
   must look like one app.
   - The earlier designs are the other pages of the canvas. If there are none, this is the project's first
     design and it sets the style for all later ones: go to **First design: ask about the style** below.
   - Read the artboards of the most recently updated page (and of any other page that shows the components you
     need): `read_file` with their paths from `canvas.json`.
   - Write down its style before you design: fonts (headings, body) and sizes, colors (background, surface,
     text, muted text, borders, accent, error) as exact hex values, corner radii, spacing, frame size, icon
     style, and the shared components: buttons (primary, secondary, disabled), inputs and labels, chips, cards,
     sheets and dialogs, the tab bar or other navigation, empty and error states.
   - Reuse all of it exactly in the new page: the same values, the same components, the same navigation with
     the right tab active, and the same wording style. Add a new color, font or component only when the feature
     needs something the other pages do not have, and make it fit their look.
   - If the pages differ from each other, follow the most recent one and point out the differences in the
     report.
   - If the project has a design system, follow it over the other pages.

   **First design: ask about the style.** When the project has no designs or mockups yet, always ask the user
   which style to use before you design, in the same message as the brief (step 4). Ask:
   - **Look and feel:** the mood of the app, for example calm and minimal, bold and energetic, warm and
     friendly, or premium.
   - **Color palette (optional):** colors the user already has in mind (hex values or names), or a main color.
   - **Fonts (optional):** fonts the user wants, or a style (for example modern sans, rounded, serif headings).
   - **Light or dark:** light theme, dark theme, or both.
   - **References (optional):** apps or sites whose look the user likes, or a picture.
   - **Design system:** if design systems exist, name them and ask whether to use one.
   Tell the user they may skip any of these. For each skipped question, propose an answer that follows from the
   app's description, target users and goals (for example a palette with exact hex values and a font pair), and
   show the proposals clearly marked as proposals. Wait for the answers before you design. Use the answers and
   accepted proposals as the style of this page; later pages then copy it from this one.

4. **Write the design brief.** Show it to the user in one short message:
   - **Platform and size:** from `techStack.platforms` (for example a phone frame for Android/iOS, a desktop page
     for web). If the tech stack is empty, ask the user which platform to design for, and propose mobile when
     the app's goals suggest daily use on a phone.
   - **Screens and states:** the screens the feature needs, and for each the states that matter (first use or
     empty, normal, done, error or missed). Keep to the feature's simplest useful version from `description`;
     put extras from `details` in only if the user asks.
   - **User flow:** the steps the user takes, in order.
   - **Content:** real example content from the app's domain (for example real habit and identity names), not
     lorem ipsum. Use the app's own terms from `project.json` and the literature.
   - **Style:** the page it follows (link), and any new color, font or component the feature needs that the
     other pages do not have. For the first design: the style questions from step 3a.
   - **Open questions:** anything the backlog does not settle.
   If there are open questions, or this is the first design (style questions), wait for the answers.
   Otherwise go on.

5. **Make the design on the feature's page.**
   - **No canvas yet** (`designUrl` is `null`): call the `claude-artifacts` `guide` tool with `intent: "design"`.
     Its answer names the Design type to start from; do not hardcode the type's slug, it belongs to the user's
     account. Call `create_from_type` with that slug and the title `<Project name> – Designs`, follow the
     instructions its result gives, and right away write the canvas's `url` to `designUrl` in `project.json`
     (and set its `lastUpdated`).
   - **Read before you write:** right before you publish, `read_file` the canvas's `project/canvas.json` again
     (the user may have changed it on the page) and change only your keys in it:
     - add `{"id": "<feature-id>", "name": "<feature-id>"}` to `pages` (pages stay in the backlog's order:
       by stage, then `order`);
     - add one `boards` entry per artboard, with `"page": "<feature-id>"` and a `title` that numbers the screens
       in flow order;
     - add a `title1` note for the page if it helps, with `"page": "<feature-id>"`;
     - keep every other page, board and note exactly as it is. Set `launch` to `{"view": "canvas", "page":
       "<first page id>"}` if it has no page yet.
   - Follow the Design type's instructions (from `create_from_type`, or `describe_type` for an existing canvas)
     for the artboard format, sizes and checks. Write the artboards under `project/<feature-id>/`.
   - Show every screen and state from the brief, labelled, in the order of the user flow.
   - Use the style from step 3a. Before you publish the last screen, compare your fonts, colors, radii and
     shared components with the notes from step 3a and fix any difference you did not plan.
   - **Updating or redesigning a page:** read its artboards first and compare them with what you wrote last
     time: differences are the user's edits on the page. Keep them unless the instructions say otherwise.
     To replace artboards, remove the old files and their `boards` entries in the same publish that sends the
     new index. Never change artboards of other pages, unless the user asks for a restyle of the whole canvas.
   - If a publish is refused because the page was saved meanwhile, read the files it names again, redo your
     change on them, and publish with the live version.

6. **Link the page in the backlog (always).** In `backlog.json`, on the feature you designed:
   - **New page:** add an object to its `designs` list (create the list if the feature has none):
     - `url`: `<designUrl>#page-<feature-id>`;
     - `title`: `<Project name> – Designs › <feature-id>`;
     - `notes`: one line on what it shows: platform, and the screens and states;
     - `added`: today's date (`YYYY-MM-DD`).
   - **Updated or redesigned page:** keep its entry, set `updated` to today and update `notes` if the screens
     changed. Do not add a second entry for the same `url`.
   - Set the feature's `updated` and the file's `lastUpdated` to today.
   - Change nothing else: a design does not change the feature's stage, order, status or any other field.
   - Run `python3 scripts/validate.py <project-name>` and fix every problem it reports.
   Do this in every run that publishes a design, even if the user only asked for the design.

7. **Report.** Give the user:
   - the canvas link (`designUrl`) and the page link, and the feature it is for (title, stage, one-line
     description);
   - the screens and states it shows;
   - which page the style follows, and any new color, font or component you added;
   - the choices you made that the backlog did not settle, and the open questions;
   - ideas from designing that could change the backlog (for example a missing feature or a feature that should
     be split). Offer to add them with the `add-feature` skill, do not add them on your own.

## Rules

- One canvas per project (`designUrl`), one page per feature (page id and name = feature id). Never create a
  separate artifact for a feature.
- Keep the style consistent: never start a new look when the canvas already has pages (step 3a), unless the
  user asks for a restyle.
- Never choose the style of a project's first design on your own: ask the user first (step 3a), and use your
  own proposals only for the questions the user skipped.
- Design only the feature the user picked, on its own page. Other screens appear only as far as needed to show
  where the feature lives (for example a tab bar). Do not change other pages unless the user asks.
- The canvas starts private to the user. This skill cannot share or publish it to others: if the user asks,
  tell them to share it from Claude.
- Do not use the `DesignSync` tool: it only syncs a local component library with the `/design-sync` skill and
  is not for making designs.
- Never invent competitor features or research facts in the brief or the design notes.
- Files this skill may change: in `project.json` only `designUrl` (and `lastUpdated`); in `backlog.json` only
  the designed feature's `designs` list, its `updated` date and the file's `lastUpdated` (step 6). Do not
  change `competition.json`, `literature.json` or `feedback.json`.
- Do not change `.gitignore` or run git commands that change the repository.
