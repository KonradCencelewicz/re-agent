#!/usr/bin/env python3
"""Validate a project's research data against the JSON schemas in schemas/.

Usage:
    python3 scripts/validate.py <project-slug>   # one project
    python3 scripts/validate.py --all            # every project in projects/

Checks:
  1. Each of project.json, backlog.json, competition.json, literature.json exists and matches its schema.
     feedback.json is optional and checked only when it exists.
  2. Ids are unique inside each list.
  3. Cross references point to existing ids (backlog sources and dependsOn, comparison, takeaway
     and feedback competitor ids), and the "project" field matches the folder name.

Exit code 0 when everything is valid, 1 otherwise. Needs the `jsonschema` package.
"""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas"
PROJECTS = ROOT / "projects"
FILES = ["project", "backlog", "competition", "literature"]
OPTIONAL_FILES = ["feedback"]


def load_json(path, errors):
    try:
        with path.open(encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        errors.append(f"{path.name}: file is missing")
    except json.JSONDecodeError as e:
        errors.append(f"{path.name}: invalid JSON at line {e.lineno}, column {e.colno}: {e.msg}")
    return None


def check_unique(items, label, errors):
    seen = set()
    for item in items or []:
        item_id = item.get("id")
        if item_id in seen:
            errors.append(f"{label}: duplicate id '{item_id}'")
        seen.add(item_id)
    return seen


def validate_project(slug):
    errors = []
    folder = PROJECTS / slug
    if not folder.is_dir():
        return [f"projects/{slug}/ does not exist"]

    data = {}
    for name in FILES + [n for n in OPTIONAL_FILES if (folder / f"{n}.json").exists()]:
        doc = load_json(folder / f"{name}.json", errors)
        if doc is None:
            continue
        schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
        for err in sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path)):
            where = "/".join(str(p) for p in err.absolute_path) or "(root)"
            errors.append(f"{name}.json: {where}: {err.message}")
        data[name] = doc

    # The project's identity must match the folder.
    if "project" in data and data["project"].get("slug") != slug:
        errors.append(f"project.json: slug '{data['project'].get('slug')}' does not match folder '{slug}'")
    for name in ["backlog", "competition", "literature", "feedback"]:
        if name in data and data[name].get("project") != slug:
            errors.append(f"{name}.json: project '{data[name].get('project')}' does not match folder '{slug}'")

    competitor_ids = set()
    literature_ids = set()
    feedback_ids = set()
    if "competition" in data:
        comp = data["competition"]
        competitor_ids = check_unique(comp.get("competitors"), "competition.json competitors", errors)
        check_unique(comp.get("comparison"), "competition.json comparison", errors)
        check_unique(comp.get("takeaways"), "competition.json takeaways", errors)
        for row in comp.get("comparison", []):
            for cid in row.get("competitors", {}):
                if cid not in competitor_ids:
                    errors.append(f"competition.json: comparison row '{row.get('id')}' names unknown competitor '{cid}'")
        for t in comp.get("takeaways", []):
            for cid in t.get("competitorIds", []):
                if cid not in competitor_ids:
                    errors.append(f"competition.json: takeaway '{t.get('id')}' names unknown competitor '{cid}'")
    if "literature" in data:
        literature_ids = check_unique(data["literature"].get("sources"), "literature.json sources", errors)
    if "feedback" in data:
        findings = data["feedback"].get("findings", [])
        feedback_ids = check_unique(findings, "feedback.json findings", errors)
        for finding in findings:
            for ev in finding.get("evidence", []):
                cid = ev.get("competitorId")
                if cid is not None and "competition" in data and cid not in competitor_ids:
                    errors.append(f"feedback.json: finding '{finding.get('id')}' names unknown competitor '{cid}'")
    if "backlog" in data:
        features = data["backlog"].get("features", [])
        feature_ids = check_unique(features, "backlog.json features", errors)
        for f in features:
            for ref in f.get("sources", []):
                kind, ref_id = ref.get("type"), ref.get("id")
                if ref_id is None:
                    continue  # already reported by the schema check
                if kind == "competitor" and "competition" in data and ref_id not in competitor_ids:
                    errors.append(f"backlog.json: feature '{f.get('id')}' cites unknown competitor '{ref_id}'")
                if kind == "literature" and "literature" in data and ref_id not in literature_ids:
                    errors.append(f"backlog.json: feature '{f.get('id')}' cites unknown literature source '{ref_id}'")
                if kind == "feedback" and ref_id not in feedback_ids:
                    errors.append(f"backlog.json: feature '{f.get('id')}' cites unknown feedback finding '{ref_id}'")
            for dep in f.get("dependsOn", []):
                if dep not in feature_ids:
                    errors.append(f"backlog.json: feature '{f.get('id')}' depends on unknown feature '{dep}'")
                if dep == f.get("id"):
                    errors.append(f"backlog.json: feature '{f.get('id')}' depends on itself")
    return errors


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    if argv[1] == "--all":
        slugs = sorted(p.name for p in PROJECTS.iterdir() if p.is_dir())
    else:
        slugs = [argv[1]]

    failed = False
    for slug in slugs:
        errors = validate_project(slug)
        if errors:
            failed = True
            print(f"{slug}: {len(errors)} problem(s)")
            for e in errors:
                print(f"  - {e}")
        else:
            print(f"{slug}: OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
