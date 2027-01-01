"""Prepare Kanboard createTask JSON-RPC requests locally; never sends them."""
import argparse
from datetime import date
import json
from pathlib import Path

def prepare(data, project_id, today, existing=None):
    """Prepare requests; optionally skip title/date matches in a local project snapshot."""
    if project_id < 1 or not isinstance(data, list):
        raise ValueError("Positive project id and array required")
    signatures = set()
    if existing is not None:
        if not isinstance(existing, list):
            raise ValueError("Existing snapshot must be an array")
        for entry in existing:
            title = str(entry["title"]).strip().casefold()
            due = date.fromisoformat(entry["due"])
            if not title:
                raise ValueError("Existing title is empty")
            signatures.add((title, due))
    requests, overdue, seen, skipped = [], [], set(), []
    for task in data:
        key = str(task.get("id", "")).strip()
        title = str(task.get("title", "")).strip()
        if not key or key in seen or not title:
            raise ValueError("Missing or duplicate task id / title: " + key)
        seen.add(key)
        due = date.fromisoformat(task["due"])
        if task.get("done", False):
            continue
        signature = (title.casefold(), due)
        if existing is not None and signature in signatures:
            skipped.append(key)
            continue
        signatures.add(signature)
        if due < today:
            overdue.append(key)
        requests.append({"jsonrpc": "2.0", "id": key, "method": "createTask",
                         "params": {"project_id": project_id, "title": title,
                                    "date_due": due.isoformat() + " 17:00",
                                    "description": str(task.get("description", ""))}})
    result = {"requests": requests, "overdue_ids": overdue}
    if existing is not None:
        result["skipped_ids"] = skipped
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--project-id", type=int, required=True)
    p.add_argument("--existing", type=Path, help="Local JSON snapshot of tasks in this project: title and due")
    p.add_argument("--today", default=date.today().isoformat())
    a = p.parse_args()
    try:
        print(json.dumps(prepare(json.loads(a.input.read_text(encoding="utf-8")),
                                 a.project_id, date.fromisoformat(a.today),
                                 json.loads(a.existing.read_text(encoding="utf-8")) if a.existing else None),
                         ensure_ascii=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
        p.error(str(exc))
if __name__ == "__main__":
    main()
