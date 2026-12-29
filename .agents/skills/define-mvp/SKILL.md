---
name: define-mvp
description: Define the MVP (Minimum Viable Product) for a project and write it to projects/<project-name>/backlog.json. Turns the project's idea, its competition and its literature into the smallest set of features that delivers the app's core value, plus a Next and Later list. Use when the user asks to define, create, plan, scope, propose or update the MVP, the first version, the first release or the backlog priorities of a project.
argument-hint: <project-name> [focus, e.g. "Android first" or "max 6 features"]
---

# Define MVP

Define the **Minimum Viable Product** for a project: the smallest set of features that lets a first user
get the app's core value. Write it to `projects/<project-name>/backlog.json`.

Arguments: `$ARGUMENTS`
- First word: the project name.
- The rest (optional): a focus or constraint, for example a platform, a target user, a deadline or a
  maximum number of features.

## Steps

1. **Pick the project.** Use the project name from the arguments. If it is missing, list the folders in
   `projects/`: if there is only one, use it, otherwise ask the user. If `projects/<project-name>/` does
   not exist, stop and suggest the `new-project` skill.

2. **Read the context.**
   - `schemas/README.md` (rules for the data files) and `schemas/backlog.schema.json` (the fields).
   - `project.json`: the description, target users, goals, tech stack, constraints and `decisions`.
     If `description` is empty, ask the user what the app does before going on.
   - `competition.json`: competitors' `ideas`, the `comparison` rows and the `takeaways`
     (especially `expected-feature`, `gap` and `differentiator`).
   - `literature.json`: each source's `keyIdeas` and `relevance`.
   - `feedback.json` (if it exists): user problems, their `strength` and `ideas`.
   - `backlog.json`: the existing `mvpGoal` and `features`, so you don't repeat or overwrite them.
   - Any other notes in the project folder.

3. **Check the existing code.** If `githubUrl` in `project.json` is set, use `WebFetch` on the
   repository pages (README, folder structure, main source files via raw URLs) to see what is already built
   and how. Do not propose features that are already implemented, and fill in `fitWithCodebase` from what you
   saw. Update `currentState` in `project.json` if it is out of date. If `githubUrl` is `null`, say in the report
   that there is no code yet and write `No code yet. <short note on what the feature needs from the planned tech stack>`.

4. **Find the core value.** Write down, in one sentence each:
   - **Target user:** who the first version is for.
   - **Core problem:** the one problem the MVP solves.
   - **Core loop:** the action the user repeats (for example: pick an identity → log a habit → see progress).
   - **Differentiator:** what makes the app different, from the takeaways in `competition.json` and the main
     idea in `project.json`.
   If any of these is unclear from the files, ask the user before going on. Record the user's answers in
   `project.json` (`targetUsers`, `techStack`, and a `decisions` entry with `"decidedBy": "user"`).

5. **Collect candidate features.** List every feature idea from:
   - the description and goals in `project.json`,
   - the competitors' `ideas` and the `takeaways` in `competition.json`,
   - the `keyIdeas` and `relevance` in `literature.json`,
   - the findings and their `ideas` in `feedback.json`, if it exists,
   - the existing `features` in `backlog.json`.

6. **Sort the candidates.** Put each feature into exactly one `stage`:
   - **`mvp`:** without it the core loop does not work, OR an `expected-feature` takeaway that every competitor
     has (table stakes), OR the smallest version of the differentiator.
     Keep it small: aim for 5 to 8 features. For each feature, cut it down to its simplest useful version
     and move the rest to `next`.
   - **`next`:** makes the core loop better or helps keep users, but the app works without it.
   - **`later`:** nice to have, large effort, or not researched enough.
   Test each MVP feature with the question: "Would a first user still get the core value without it?"
   If yes, it is not MVP.

7. **Update `backlog.json`.**
   - **`mvpGoal`:** `targetUser`, `coreProblem`, `coreLoop`, `differentiator` from step 4, and `successSignal`:
     how you would know the MVP works (for example "users log a habit on 5 of their first 7 days").
   - **`features`:** one object per feature:
     - `id` (kebab-case of the title, never change it later), `title`, `stage`, `order` (for `mvp` the build
       order, for `next` and `later` the priority; renumber 1, 2, 3, ... within each stage after changes).
     - `description`, and `details` for sub-points.
     - `why` (the user problem it solves) and `sources`: references to what backs it, for example
       `{"type": "competitor", "id": "become"}`, `{"type": "literature", "id": "lally-2010-habits"}`,
       `{"type": "feedback", "id": "losing-a-streak-when-sick"}`,
       `{"type": "project"}` or `{"type": "user"}`. Use only ids that exist in the other files.
     - `fitWithCodebase`, `effort` (`S`, `M` or `L`). `why`, `fitWithCodebase` and `effort` are required for
       `mvp` and `next`. A `later` idea needs only a one-sentence `description`, `sources`, and `effort: null`.
     - `dependsOn`: ids of features it builds on.
     - `status`: `proposed` for new features. Do not change a status the user set.
     - `addedBy: "claude"`, `added` and `updated` dates.
   - Keep items with `addedBy: "user"`. If one belongs in another stage, move it (change `stage` and `order`)
     and say so in the report. Do not delete features. Merge duplicates into one entry and say which ids were merged.
   - Set `lastUpdated` to today's date.

8. **Validate.** Run `python3 scripts/validate.py <project-name>` and fix every problem it reports.

9. **Report.** Show the MVP goal and the numbered MVP list (title and effort), the number of features in
   Next and Later, and the features you cut down or moved out of the MVP with a short reason. Point out open
   questions the user should decide (for example the platform or the pricing model).

## Rules

- Keep the MVP small. When in doubt, a feature goes to `next`, not `mvp`.
- Never invent competitor features, sources or facts. Every `why` must be backed by `sources` that point to
  something in the project's files or to something the user said.
- Do not propose features that the code already has.
- Do not change `.gitignore` or run git commands that change the repository.
