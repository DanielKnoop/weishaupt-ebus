#!/usr/bin/env python3
"""The installation report attached to an issue: the link of the file, found in the issue's text.

    scripts/report_from_issue.py <issue.json> <comments.jsonl> --owner LOGIN

issue.json is `gh api repos/<repo>/issues/<n>`, comments.jsonl one comment per line
(`gh api --paginate repos/<repo>/issues/<n>/comments --jq '.[]'`). Prints the link of the last
report file (`weishaupt-installation-report*.json`, or any `.json` file) that the issue's author
or the repository's owner attached, in the issue or in a comment; exit 1 with the reason when the
issue is not an installation report, is a pull request, or has no such file.

Used by .github/workflows/report-to-bench.yml. The issue is untrusted: its text is only searched
for links of GitHub's attachment store, matched strictly; nothing of it is run or passed to a shell.
"""
import json
import re
import sys

LABEL = "installation report"
ATTACHMENT = re.compile(
    r"https://github\.com/(?:user-attachments/files/\d{1,12}/[A-Za-z0-9._-]{1,100}\.json"
    r"|aghulas/weishaupt-ebus/files/\d{1,12}/[A-Za-z0-9._-]{1,100}\.json)(?=[)\s\]>\"']|$)")


def links(text):
    return ATTACHMENT.findall(text or "")


def find(issue, comments, owner):
    """The link of the report, or raises ValueError with the reason."""
    if "pull_request" in issue:
        raise ValueError("this is a pull request, not an issue")
    labels = {(label.get("name") or "").lower() for label in issue.get("labels") or [] if isinstance(label, dict)}
    if LABEL not in labels:
        raise ValueError(f"the issue does not carry the label '{LABEL}'")
    author = (issue.get("user") or {}).get("login")
    allowed = {a.lower() for a in (author, owner) if a}
    found = []
    for item in [issue] + list(comments):
        login = ((item.get("user") or {}).get("login") or "").lower()
        if login in allowed:
            found += links(item.get("body"))
    if not found:
        raise ValueError("no .json file attached by the issue's author (or the owner) in the issue or its comments")
    named = [u for u in found if u.rsplit("/", 1)[-1].startswith("weishaupt-installation-report")]
    return (named or found)[-1]


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("issue")
    ap.add_argument("comments")
    ap.add_argument("--owner", required=True)
    a = ap.parse_args(argv)
    with open(a.issue, encoding="utf-8") as f:
        issue = json.load(f)
    comments = []
    with open(a.comments, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                comments.append(json.loads(line))
    try:
        print(find(issue, comments, a.owner))
    except ValueError as e:
        print(f"report_from_issue: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
