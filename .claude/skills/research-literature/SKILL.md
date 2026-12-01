---
name: research-literature
description: Search the internet for books, articles, research papers and other sources about a project's domain and record them in projects/<project-name>/literature.json. Can also research one or more specific books, articles or papers by title, or find the relevant works of one or more named authors. Use when the user asks to find, research or update literature, books, articles, papers, studies or sources for a project, to add a named book or article, or to find what a named author or researcher has written.
argument-hint: <project-name> [--source "<book, article or paper title>"]... [--author "<author name>"]... [topic, e.g. "identity-based habits"]
---

# Research literature

Find sources that build knowledge about a project's domain and record them in
`projects/<project-name>/literature.json`.

Arguments: `$ARGUMENTS`
- First word: the project name.
- `--source "<title>"` (optional, can be repeated, for example `--source "Tiny Habits"
  --source "How are habits formed"`): research only these books, articles or papers instead of
  searching for sources. The title may include the author to make it clear ("Tiny Habits by BJ Fogg").
  If the user names sources in plain words ("add the book Tiny Habits"), treat them the same way.
  A value that is a source type and not a title (`book`, `article`, `paper`) limits the search to that
  type instead, for example `--author "BJ Fogg" --source "book"` finds only BJ Fogg's books.
- `--author "<name>"` (optional, can be repeated, for example `--author "BJ Fogg" --author "Wendy Wood"`):
  find the books, articles and papers written by these authors that are relevant to the project, instead
  of searching by topic. If the user names authors in plain words ("find what Wendy Wood wrote about
  habits"), treat them the same way.
- The rest (optional): a topic for the search. Without `--source` or `--author` it drives the search.
  With `--author` it narrows the author's works to that topic. With only `--source` it is ignored.

There are three modes:
- **Search mode** (no `--source`, no `--author`): find sources (steps 3 and 4).
- **Named source mode** (`--source` given): skip step 3 and run step 4 only for the named sources.
- **Author mode** (`--author` given): skip step 3, find the author's works (step 3a), then run step 4 for them.
`--source` and `--author` can be used together: run named source mode for the titles and author mode for
the authors. If a named source is also found as one of the author's works, record it only once.

## Steps

1. **Pick the project.** Use the project name from the arguments. If it is missing, list the folders in
   `projects/`: if there is only one, use it, otherwise ask the user. If `projects/<project-name>/` does
   not exist, stop and suggest the `new-project` skill.

2. **Read the context.**
   - `schemas/README.md` (rules for the data files) and `schemas/literature.schema.json` (the fields).
   - `project.json`: what the app is, its goals and main ideas. If `description` is empty, ask the user
     what the app does before searching.
   - `literature.json`: which sources are already recorded.

3. **Search (search mode only).** Use `WebSearch` for the domain of the app and the topic from the arguments, if given.
   Look for each source type:
   - **`book`:** well-known and well-reviewed books on the domain, including the ones the project is
     based on.
   - **`article`:** articles and blog posts by experts or reputable sources that explain methods
     the app could use.
   - **`paper`:** studies that support (or question) the methods the app is based on. Search
     Google Scholar, Semantic Scholar, PubMed or arXiv. Prefer peer-reviewed papers and reviews.
   - **`other`:** talks, podcasts, courses, communities, official documentation, toolkits.

3a. **Find the author's works (author mode only).** For each author:
   - Use `WebSearch` to identify the author: their field, their affiliation and their official website or
     profile (personal site, university page, Google Scholar, Semantic Scholar, ORCID or publisher page).
     If the name matches more than one person and the project's domain does not make it clear which one,
     ask the user which one they mean. If you cannot find the author, tell the user and do not add anything.
   - List their works from those pages and from searches such as `"<author>" book`, `"<author>" <topic or
     domain>`, and a Google Scholar or Semantic Scholar search by author. Cover books, articles or blog posts,
     and research papers, unless `--source` limits the type.
   - Keep only the works that are relevant to the project's domain (and to the topic, if one was given).
     Prefer the author's main and most cited works, and reviews or summaries over many small papers.
     Aim for 1 to 5 works per author. If the author has nothing relevant to the project, say so in the
     report and do not add anything.
   - Skip works already in `literature.json`, but you may fill in empty fields of such an entry.

4. **Check each source.** Use `WebFetch` to confirm that the source exists and that its title, authors
   and year are correct, and to read enough of it to write the summary. Skip sources you cannot
   confirm. Aim for quality over quantity: the most useful 3 to 8 per type.

   In named source mode, first use `WebSearch` to find the source by its title. Work out its `type`.
   If the title matches more than one source, ask the user which one they mean. If you cannot find it,
   tell the user and do not add it. If the source is already in `literature.json`, improve its entry
   instead of adding a second one.

5. **Update `literature.json`.** Add one object per source to `sources`:
   - `id`: first author's last name, year and a short title word (`lally-2010-habits`, `clear-2018-atomic-habits`).
   - `type`, `title`, `subtitle` (if any), `authors`, `year` (original publication year), `editions` (other
     editions worth knowing), `publisher` (required for books), `venue` (journal, conference or website),
     `url` (required for everything except books), `doi` (for papers), extra `links` (for example an open PDF).
   - `summary`: the source's main message or finding, in one or two sentences.
   - `keyIdeas`: the ideas relevant to the app, one string each. For a book, its main ideas that matter for the app.
   - `relevance`: which app features it supports and why, so it can later back features in `backlog.json`.
   - `evidence`: `research`, `review`, `expert` or `popular`. Use `popular` for popular or motivational books
     whose claims are not backed by research.
   - `caveats`: limits of the source, claims not backed by research, things you could not confirm.
   - `tags`: short kebab-case topics (`identity`, `habit-formation`, `morning-routine`, ...). Reuse tags that
     already exist in the file before making new ones.
   - `addedBy: "claude"`, `added` and `updated` set to today.
   Do not delete or rewrite items with `addedBy: "user"`; you may fill in their empty fields.
   Set `lastUpdated` to today's date.

6. **Validate.** Run `python3 scripts/validate.py <project-name>` and fix every problem it reports.

7. **Report.** Summarise the sources you added and the main ideas from them that could become app
   features. In author mode, group the added sources by author, with a short line on who the author is,
   and name any relevant works you left out and why (for example, could not be confirmed or already recorded).
   Offer to add those ideas to `backlog.json`. Do not edit `backlog.json` unless the user agrees.

## Rules

- Never invent books, papers, authors, years or links. Every source needs a link or, for a book,
  author, year and publisher confirmed by a source such as the publisher or a book catalogue.
- Set `evidence` honestly and add a caveat when a claim in a popular book is not backed by research.
- Do not change `.gitignore` or run git commands that change the repository.
