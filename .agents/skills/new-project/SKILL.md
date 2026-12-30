---
name: new-project
description: Create a new research project under projects/<project-name>/ with the base JSON data files (project.json, backlog.json, competition.json, literature.json) from templates. Always asks the user about the app first (description is required; target users, goals, tech stack and the rest are optional, and Claude proposes answers for the skipped ones). Use when the user asks to add, create, start or set up a new project or app to research.
argument-hint: '"<project name>" ["<description>"] [github-url]'
---

# New project

Scaffold a new research project in `projects/` from the JSON templates in `.agents/skills/new-project/templates/`.
Read `schemas/README.md` first: it has the rules for writing the data files.

Arguments: `$ARGUMENTS`
- `"<project name>"`: the name of the app, in quotes if it has more than one word.
- `"<description>"` (optional): what the app does and what problem it solves.
- `github-url` (optional): the argument that starts with `http://` or `https://`, even when there is no description.
If the user describes the app in plain words, take the name and the description from the sentence.

## Steps

1. **Get the inputs.**
   - Project name: from the arguments. If missing, ask the user.
   - Description: from the arguments. If missing, don't ask yet: it is the first question in step 4.
   - GitHub repository URL: from the arguments. If missing, ask the user for it. If the user has no repo
     yet, use `null` and remind them that `project.json` needs the link before feature research can start.

2. **Build the slug.** Turn the project name into kebab-case: lowercase, spaces and underscores
   become `-`, drop any other characters that are not letters, digits or `-`.
   Example: `My Habit Tracker` → `my-habit-tracker`. The slug is the folder name and the `project` value in every file.

3. **Check that the project does not exist.** If `projects/<slug>/` already exists, stop and tell
   the user. Never overwrite existing research files.

4. **Ask about the app.** Always ask these questions, in one message, even when the arguments give a name, a
   description and a URL. Skip only the questions already answered in the arguments or in this conversation.
   1. **Description (required):** what the app does and what problem it solves.
   2. **Target users:** who the app is for.
   3. **Goals:** what the app should achieve for its users.
   4. **Main idea or differentiator:** what makes it different from the apps people use now.
   5. **Tech stack:** platforms (web, Android, iOS, ...), languages, frameworks, data storage, hosting.
   6. **Constraints:** for example a deadline, a budget, a team size or a maximum scope.
   7. **Knowledge base:** books, methods or sources the app is based on, if any.
   Tell the user that only the description is required, and that for any question they skip you will
   propose an answer.
   - **Description is mandatory.** Do not create any files until the user has given it. If the answer or the
     description from the arguments is too vague to say what the app does (for example only "a habit app"),
     ask one follow-up question.
   - **Proposals for skipped questions.** For each of questions 2 to 7 that the user skipped, propose an
     answer that follows from the description (and from the GitHub repository, if there is one: read its
     README with `WebFetch`). Show all proposals in one message, clearly marked as proposals, and ask the
     user to accept, change or reject each one. Never write a proposal to `project.json` before the user
     accepts it. If you cannot propose a sensible answer (for example the tech stack of an app with no repo),
     say so and leave the field empty.

5. **Create the files.** Copy each template from `.agents/skills/new-project/templates/` to `projects/<slug>/` with the same file name:
   `project.json`, `backlog.json`, `competition.json`, `literature.json`.
   Replace the placeholders:
   - `{{PROJECT_NAME}}`: the project name as the user wrote it (for example `My Habit Tracker`)
   - `{{PROJECT_SLUG}}`: the slug from step 2
   - `{{DATE}}`: today's date in `YYYY-MM-DD` format
   - `"{{GITHUB_URL}}"`: the repository URL as a string, or `null` without quotes when there is none

   Then fill in `project.json` from step 4:
   - `description` (always), `targetUsers`, `goals`, `techStack`, `constraints`: from the user's answers and
     the proposals the user accepted. Fields that are still unknown stay empty (`""` or `[]`).
   - `currentState`: `"No code yet: there is no repository."` when `githubUrl` is `null`; otherwise leave it
     empty until the code has been checked.
   - `decisions`: one entry for each decision the user made (for example the main idea, the platform or the
     knowledge base), with `"decidedBy": "user"`. For an accepted proposal, use `"decidedBy": "claude"` and
     the `reason` `"Proposed by Claude, accepted by the user."`.

6. **Validate.** Run `python3 scripts/validate.py <slug>` and fix every problem it reports.

7. **Report.** List the created files and show what went into `project.json`, marking which answers were
   accepted proposals and which fields are still empty. Suggest the next steps: the `research-literature`
   and `research-competition` skills, then `research-user-feedback`, then MVP feature research with the `define-mvp` skill.

## Rules

- Do not change `.gitignore`. The contents of `projects/` are git-ignored on purpose.
- Do not run any git commands that change the repository. The user handles commits.
- Do not start feature research in this skill unless the user asks for it.
- Never create a project without a description from the user.
- Never present a proposal as something the user said, and never write it before the user accepts it.
