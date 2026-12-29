---
name: add-feature
description: Add one new feature proposed by the user to projects/<project-name>/backlog.json. Takes the feature name and an optional description, researches the feature (the app's code, competitors, literature and the web) and writes a complete backlog entry with stage, order, why, sources, fit with the codebase and effort. Use when the user asks to add, propose, suggest or research a new feature, idea or backlog item for a project.
argument-hint: <project-name> "<feature name>" ["<description>"] [--stage mvp|next|later]
---

# Add feature

Research one feature the user proposes and add it to `projects/<project-name>/backlog.json`.

Arguments: `$ARGUMENTS`
- First word: the project name.
- `"<feature name>"`: the name of the feature, for example `"Streak freeze"`.
- `"<description>"` (optional): what the user wants the feature to do, in their own words.
- `--stage mvp|next|later` (optional): the stage the user wants. Without it, you propose the stage.
If the user describes the feature in plain words ("add a streak freeze to selfcraft, so users don't lose their
streak when they are sick"), take the name and the description from the sentence.

## Steps

1. **Get the inputs.**
   - Project: from the arguments. If it is missing, list the folders in `projects/`: if there is only one, use it,
     otherwise ask the user. If `projects/<project-name>/` does not exist, stop and suggest the `new-project` skill.
   - Feature name: from the arguments. If it is missing, ask the user.
   - Description: from the arguments. If it is missing and the name alone does not make clear what the feature
     does, ask the user one short question. Otherwise go on with the name only.

2. **Read the context.**
   - `schemas/README.md` (rules for the data files) and `schemas/backlog.schema.json` (the fields).
   - `project.json`: description, target users, goals, tech stack, constraints and `decisions`.
   - `backlog.json`: the `mvpGoal` and all `features`.
   - `competition.json`: competitors' `keyFeatures` and `ideas`, the `comparison` rows and the `takeaways`.
   - `literature.json`: each source's `keyIdeas` and `relevance`.
   - `feedback.json` (if it exists): user problems, their `strength` and `ideas`.

3. **Check for duplicates.** Look for a feature in `backlog.json` with the same or a very similar idea (compare
   titles, descriptions and details, not only ids). If one exists, show it to the user and ask whether to
   update that feature with the new research, or add the new one as a separate feature. Do not add a duplicate
   without asking.

4. **Check the existing code.** If `githubUrl` in `project.json` is set, use `WebFetch` on the repository
   (README, folder structure, relevant source files via raw URLs):
   - If the feature is already built, stop and tell the user what you found and where. Do not add it.
   - If part of it is built, say which part, and plan the feature as the missing part only.
   - Note what the feature can build on and what it needs to change. This becomes `fitWithCodebase`.
   If `githubUrl` is `null`, write `No code yet. <short note on what the feature needs from the planned tech stack>`.

5. **Research the feature.**
   - **Competitors:** which apps in `competition.json` already offer it (from `keyFeatures`, `ideas` and the
     `comparison`). Use `WebSearch` and `WebFetch` to see how they do it: how it works for the user, what
     is free or paid, what users praise or complain about in reviews.
   - **Literature:** which sources in `literature.json` support or question the feature. Use `WebSearch`
     for research or expert articles on the idea behind it (for example the psychology behind a streak freeze).
   - **Approach:** common ways to build it, its simplest useful version, and what makes it large or risky.
   Record only what a source confirms. Write down the URL of each fact you use.

6. **Record new sources (only if needed).** A feature's `sources` may point only to ids that exist in
   `competition.json`, `literature.json` or `feedback.json`. If an important fact comes from an app or a source that is not
   recorded yet:
   - for an app, add it to `competition.json` as the `research-competition` skill describes for named apps
     (`.agents/skills/research-competition/SKILL.md`, steps 4 and 5);
   - for a book, article or paper, add it to `literature.json` as the `research-literature` skill describes
     for named sources (`.agents/skills/research-literature/SKILL.md`, steps 4 and 5).
   Add at most 3 new entries in total, the strongest ones. Mention any other useful sources in the report
   instead, and offer to record them.

7. **Choose the stage and the order.**
   - If the user gave `--stage`, use it.
   - Otherwise apply the stage rules of the `define-mvp` skill (`.agents/skills/define-mvp/SKILL.md`, step 6):
     `mvp` only if the core loop in `mvpGoal` does not work without it, or it is table stakes that every competitor
     has, or it is the smallest version of the differentiator. `next` if it makes the core loop better or helps
     keep users. `later` if it is nice to have, large or not researched enough.
     If `mvpGoal` is `null`, do not use `mvp` and suggest the `define-mvp` skill in the report.
   - If you think the feature belongs in `mvp` and the user did not ask for it, ask before adding it there.
     The MVP should stay small.
   - Order: put the feature where it belongs by priority within its stage (for `mvp`, by build order and after
     the features it depends on). Renumber `order` 1, 2, 3, ... within that stage.
   - If the feature is large (`L`), keep it as one feature, put its smallest useful version in `description`,
     and list the extras in `details`. Suggest in the report to split the extras into a separate feature.

8. **Add the feature to `backlog.json`.** One new object in `features`, placed with its stage and sorted by `order`:
   - `id`: kebab-case of the title. It must be unique in `features`. Never change it later.
   - `title`: the user's feature name, cleaned up only for spelling and capitals.
   - `stage` and `order` from step 7.
   - `description`: what the feature does for the user, in one or two sentences, based on the user's description
     and the research. Keep the user's intent; if the research suggests a different approach, put it in `details`
     and say so in the report.
   - `details`: sub-points: how it works, its simplest version, options found in the research, risks.
   - `why`: the user problem it solves. Required for `mvp` and `next`.
   - `sources`: always `{"type": "user"}` (the user proposed it), plus every competitor, literature and feedback id that
     backs it, and `{"type": "project"}` if it serves a goal in `project.json`.
   - `fitWithCodebase` from step 4. Required for `mvp` and `next`.
   - `effort`: `S`, `M` or `L` from the code check and the research. `null` is allowed only for `later`.
   - `dependsOn`: ids of existing features it builds on.
   - `status`: `proposed`.
   - `addedBy: "claude"` (the entry is written from research; the `user` source shows the idea came from the
     user), `added` and `updated` set to today.
   Do not change other features, except their `order` when you renumber. Set `lastUpdated` to today.

9. **Update the comparison (optional).** If you checked the feature in at least two competitors, add a
   `comparison` row for it in `competition.json` (or update the existing row), with `project` set to `planned`,
   and set that file's `lastUpdated`.

10. **Validate.** Run `python3 scripts/validate.py <project-name>` and fix every problem it reports.

11. **Report.** Show:
    - the new feature: title, stage, order, effort, and its description in one line;
    - why you chose that stage, and how it fits the codebase;
    - what competitors do and what the sources say, with the main links;
    - new entries in `competition.json` or `literature.json`, and other sources worth recording;
    - open questions for the user (for example free or paid, or splitting a large feature).

## Rules

- Add only the feature the user asked for. Put related ideas you found in the report and offer to add them,
  do not add them on your own.
- Never invent competitor features, sources or facts. Every `why` must be backed by `sources`.
- Do not add a feature the code already has.
- Do not delete features or rewrite items with `addedBy: "user"`.
- Do not change `.gitignore` or run git commands that change the repository.
