---
name: new-project
description: Create a new research project under projects/<project-name>/ with the base JSON data files (project.json, backlog.json, competition.json, literature.json) from templates. Use when the user asks to add, create, start or set up a new project or app to research.
argument-hint: <project-name> [github-url]
---

# New project

Scaffold a new research project in `projects/` from the JSON templates in `.agents/skills/new-project/templates/`.
Read `schemas/README.md` first: it has the rules for writing the data files.

Arguments: `$ARGUMENTS` (first word is the project name, an optional second word is the GitHub URL).

## Steps

1. **Get the inputs.**
   - Project name: from the arguments. If missing, ask the user.
   - GitHub repository URL: from the arguments. If missing, ask the user for it. If the user has no repo
     yet, use `null` and remind them that `project.json` needs the link before feature research can start.

2. **Build the slug.** Turn the project name into kebab-case: lowercase, spaces and underscores
   become `-`, drop any other characters that are not letters, digits or `-`.
   Example: `My Habit Tracker` → `my-habit-tracker`. The slug is the folder name and the `project` value in every file.

3. **Check that the project does not exist.** If `projects/<slug>/` already exists, stop and tell
   the user. Never overwrite existing research files.

4. **Create the files.** Copy each template from `.agents/skills/new-project/templates/` to `projects/<slug>/` with the same file name:
   `project.json`, `backlog.json`, `competition.json`, `literature.json`.
   Replace the placeholders:
   - `{{PROJECT_NAME}}`: the project name as the user wrote it (for example `My Habit Tracker`)
   - `{{PROJECT_SLUG}}`: the slug from step 2
   - `{{DATE}}`: today's date in `YYYY-MM-DD` format
   - `"{{GITHUB_URL}}"`: the repository URL as a string, or `null` without quotes when there is none

   Fill in a field of `project.json` only when you have valid content for it, for example from what the
   user told you about the app (`description`, `targetUsers`, `goals`, `techStack`). Leave all other fields
   empty (`""` or `[]`). Mark anything the user told you with `"decidedBy": "user"` when it goes into `decisions`.

5. **Validate.** Run `python3 scripts/validate.py <slug>` and fix every problem it reports.

6. **Report.** List the created files and tell the user that the next step is to fill in `project.json`
   (description, goals, tech stack), which is the basis for all research. Offer to fill it in from the
   GitHub repository (via `WebFetch` on its README and pages) and then start MVP feature research with
   the `define-mvp` skill.

## Rules

- Do not change `.gitignore`. The contents of `projects/` are git-ignored on purpose.
- Do not run any git commands that change the repository. The user handles commits.
- Do not start feature research in this skill unless the user asks for it.
