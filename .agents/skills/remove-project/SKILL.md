---
name: remove-project
description: Remove a research project and all its data by deleting its folder projects/<project-name>/. Use when the user asks to remove, delete, drop or get rid of a project or app they no longer want to research.
argument-hint: <project-name>
---

# Remove project

Delete a research project from `projects/`. The contents of `projects/` are git-ignored, so **a removed
project cannot be restored from git**: once the folder is gone, its research is lost. Because of this,
always get an explicit confirmation from the user before deleting anything.

Arguments: `$ARGUMENTS` (the project name or slug).

## Steps

1. **Get the project.** Take the project name from the arguments. If it is missing, list the folders in
   `projects/` (skip `.gitkeep`) and ask the user which one to remove. Never guess.

2. **Find the folder.** Turn the name into a slug the same way the `new-project` skill does (kebab-case:
   lowercase, spaces and underscores become `-`, drop other characters that are not letters, digits or `-`).
   - If `projects/<slug>/` exists, use it.
   - If it does not exist, stop and tell the user. List the existing projects so they can pick the right one.
     Do not remove a project with a similar name without asking.
   - The slug must be a single folder name directly inside `projects/`: no `/`, `..`, `.` or empty value.
     Never delete `projects/` itself, `projects/.gitkeep`, or anything outside `projects/`.

3. **Show what will be deleted.** Read `projects/<slug>/project.json` (if present) and list every file in
   the folder. Tell the user:
   - the project name and its `githubUrl`,
   - the files that will be deleted, with a short summary of how much research they hold (for example the
     number of features in `backlog.json`, competitors in `competition.json`, sources in `literature.json`,
     findings in `feedback.json` if it exists,
     and any extra Markdown notes),
   - that the deletion is permanent, because `projects/` is not tracked by git.

4. **Ask for confirmation.** Ask the user to confirm the removal of `projects/<slug>/`. Use the
   `AskUserQuestion` tool when it is available. Continue only on a clear "yes" for this exact project.
   A confirmation given earlier for another project, or a general "go ahead" from before step 3, does not count.
   If the user wants to keep a copy, tell them to copy the folder somewhere else first and wait until they
   say it is done.

5. **Delete the folder.** Run `rm -rf -- "projects/<slug>"` from the repository root, with the exact
   slug from step 2. Then check that the folder is gone.

6. **Validate the rest.** Run `python3 scripts/validate.py --all` to make sure the remaining projects are
   still valid (if no projects are left, just say so).

7. **Report.** Tell the user which project was removed and list the projects that are left.

## Rules

- Never delete a project without an explicit confirmation from the user in step 4.
- Remove one project per confirmation. If the user asks to remove several, confirm each one (or confirm an
  explicit list of slugs shown to the user in one question).
- Do not change `.gitignore` and do not touch `projects/.gitkeep`.
- Do not run any git commands that change the repository. The user handles commits.
- Do not change the GitHub repository of the app. This skill only removes the local research data.
