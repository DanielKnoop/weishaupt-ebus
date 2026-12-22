#!/usr/bin/env python3
"""Cheap first pass of the outside watch: report only what changed.

Reads every watched thread with `gh` and public JSON (no account, read only),
compares a small fingerprint of each with the previous run, and prints the
changes as JSON lines. The state lives in out/veille/state.json (not versioned).

    python3 scripts/tools/watch-diff.py            # print changes, update the state
    python3 scripts/tools/watch-diff.py --dry-run  # print changes, keep the state

Exit code 0 with no output means nothing new: the watch then needs no model run.
Sources are listed in out/veille/sources.json (not versioned: it names people).
"""
import json
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "out/veille/state.json"
SOURCES = ROOT / "out/veille/sources.json"
UA = {"User-Agent": "weishaupt-ebus-watch/1.0"}


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:200])
    return json.loads(r.stdout or "null")


def http_text(url, tries=3):
    # Discourse answers 429 to bursts: wait and retry
    for i in range(tries):
        try:
            return _curl(url)
        except RuntimeError:
            if i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def _curl(url):
    # curl uses the system certificates, which python.org builds do not see
    r = subprocess.run(["curl", "-sfL", "--max-time", "30", "-A", UA["User-Agent"], url],
                       capture_output=True, timeout=60)
    if r.returncode:
        raise RuntimeError(f"curl exit {r.returncode} for {url}")
    return r.stdout.decode("utf-8", "replace")


def http_json(url):
    return json.loads(http_text(url))


def issue(ref):
    """owner/repo#n -> fingerprint of an issue or pull request."""
    repo, n = ref.split("#")
    it = gh("api", f"repos/{repo}/issues/{n}")
    last = gh("api", f"repos/{repo}/issues/{n}/comments?per_page=1&page={max(it['comments'], 1)}") if it["comments"] else []
    who = last[0]["user"]["login"] if last else it["user"]["login"]
    return {"state": it["state"], "comments": it["comments"], "last_by": who,
            "url": (last[0]["html_url"] if last else it["html_url"])}


def repo_activity(repo):
    """New issues/PRs, the last comments on any of them, and the last push of a repository.

    The last five comments cover the threads that have no source of their own (a closed issue
    reopened by a comment, an issue opened after the sources were listed)."""
    r = gh("api", f"repos/{repo}")
    items = gh("api", f"repos/{repo}/issues?state=all&sort=created&direction=desc&per_page=1")
    top = items[0] if items else None
    notes = gh("api", f"repos/{repo}/issues/comments?sort=created&direction=desc&per_page=5")
    return {"pushed_at": r["pushed_at"], "newest": top["number"] if top else None,
            "newest_by": top["user"]["login"] if top else None,
            "comments": [f'{c["user"]["login"]} {c["html_url"]}' for c in notes]}


def discussion(ref):
    repo, n = ref.split("#")
    owner, name = repo.split("/")
    q = ('query($o:String!,$n:String!,$i:Int!){repository(owner:$o,name:$n){discussion(number:$i)'
         '{comments(last:1){totalCount nodes{author{login} url replies{totalCount}}}}}}')
    d = gh("api", "graphql", "-f", f"query={q}", "-F", f"o={owner}", "-F", f"n={name}", "-F", f"i={n}")
    c = d["data"]["repository"]["discussion"]["comments"]
    node = c["nodes"][0] if c["nodes"] else {}
    return {"comments": c["totalCount"], "replies": node.get("replies", {}).get("totalCount"),
            "last_by": (node.get("author") or {}).get("login"), "url": node.get("url")}


def commits_by(repo, author, branch):
    cs = gh("api", f"repos/{repo}/commits?author={author}&sha={branch}&per_page=1")
    return {"last": cs[0]["sha"][:7] if cs else None}


def behind(fork, up_branch, branch):
    up = gh("api", f"repos/{fork}")["parent"]["owner"]["login"]
    c = gh("api", f"repos/{fork}/compare/{up}:{up_branch}...{fork.split('/')[0]}:{branch}")
    return {"behind": c["behind_by"]}


def discourse(base, topic):
    t = http_json(f"{base}/t/{topic}.json")
    posts = t["post_stream"]["posts"]
    return {"posts": t["posts_count"], "last_by": posts[-1]["username"] if posts else None,
            "url": f"{base}/t/{topic}/{t['posts_count']}"}


def discourse_search(base, term, days=2):
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    r = http_json(f"{base}/search.json?q={urllib.request.quote(term)}%20after%3A{since}")
    return {"topics": sorted(t["id"] for t in r.get("topics", []))}


def page_size(url):
    """A page with no API (forum page, blog): a change in length is enough to look."""
    return {"length_bucket": len(http_text(url)) // 200}


KINDS = {"issue": issue, "repo": repo_activity, "discussion": discussion,
         "commits": lambda s: commits_by(*s.split()), "behind": lambda s: behind(*s.split()),
         "discourse": lambda s: discourse(*s.split()), "search": lambda s: discourse_search(*s.split(" ", 1)),
         "page": page_size}


def main():
    dry = "--dry-run" in sys.argv
    sources = json.loads(SOURCES.read_text())
    old = json.loads(STATE.read_text()) if STATE.exists() else {}
    new, out = {}, []
    for src in sources:
        key = f"{src['kind']}:{src['ref']}"
        try:
            fp = KINDS[src["kind"]](src["ref"])
        except Exception as e:  # report once, keep the old fingerprint
            fp = old.get(key)
            if not old.get(key + ":error"):
                out.append({"source": key, "error": str(e)[:200], "route": src.get("route")})
            new[key + ":error"] = True
        else:
            if old.get(key) is not None and old[key] != fp:
                ignore = src.get("ignore_by", ["aghulas"])
                if fp.get("last_by") not in ignore:
                    out.append({"source": key, "before": old[key], "now": fp, "route": src.get("route"),
                                "note": src.get("note")})
            elif old.get(key) is None:
                out.append({"source": key, "first_seen": fp, "route": src.get("route")})
        new[key] = fp
    for line in out:
        print(json.dumps(line, ensure_ascii=False))
    if not dry:
        STATE.write_text(json.dumps(new, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
