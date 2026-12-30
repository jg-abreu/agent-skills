"""Adds newly installed skills to skills.json and pushes them.

Runs from a Claude Code SessionStart hook. The skills CLI records each global
install in ~/.agents/.skill-lock.json; a skill from a public GitHub repository
that is not in the list yet gets an entry. Each name is handled once, so a skill
deleted from the list stays out. Skills copied by hand are never published.
"""
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

import build

ROOT = build.ROOT
LOCK = Path.home() / ".agents" / ".skill-lock.json"
CLAUDE = Path.home() / ".claude"
SEEN, LOG, BUSY = (CLAUDE / f"agent-skills-sync.{ext}" for ext in ("json", "log", "lock"))


def log(text):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} {text}\n")


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True, encoding="utf-8", timeout=90,
                          env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}).stdout.strip()


def public(source):
    """Asked without credentials, so a private repository answers 404."""
    try:
        with urllib.request.urlopen(f"https://api.github.com/repos/{source}", timeout=20) as r:
            return not json.load(r)["private"]
    except urllib.error.HTTPError as err:
        if err.code == 404: return False
        raise


def sync():
    if not LOCK.exists(): return
    seen = set(json.loads(SEEN.read_text(encoding="utf-8"))) if SEEN.exists() else set()
    installed = json.loads(LOCK.read_text(encoding="utf-8")).get("skills", {})
    new = {n: s for n, s in installed.items() if n not in seen and (CLAUDE / "skills" / n / "SKILL.md").exists()}
    if not new: return

    if git("status", "--porcelain") or git("branch", "--show-current") != "main":
        return log(f"waiting, the repository has work in progress: {', '.join(new)}")
    git("pull", "--ff-only", "-q")
    if git("rev-parse", "HEAD") != git("rev-parse", "origin/main"):
        return log(f"waiting, main has commits that were not pushed: {', '.join(new)}")

    path = ROOT / "skills.json"
    text = path.read_text(encoding="utf-8")
    listed = {s["name"] for s in json.loads(text)["skills"]}
    added = []
    for name, skill in new.items():
        if name in listed: continue
        source = skill.get("source", "")
        if skill.get("sourceType") != "github" or not public(source):
            log(f"left out, not in a public GitHub repository: {name}")
            continue
        try:
            build.upstream(source, name)
        except SystemExit as err:
            log(f"left out: {err}")
            continue
        added.append({"name": name, "source": source})

    if added:
        end = "\n  ]\n}\n"
        assert text.endswith(end), "skills.json does not end as expected"
        text = text[:-len(end)] + "".join(",\n    " + json.dumps(a) for a in added) + end
        json.loads(text)
        names = ", ".join(a["name"] for a in added)
        before = git("rev-parse", "HEAD")
        path.write_text(text, encoding="utf-8", newline="\n")
        try:
            git("commit", "-q", "-m", f"feat: add {names}", "--", "skills.json")
            git("push", "-q", "origin", "main")
        except subprocess.SubprocessError:
            git("reset", "-q", before)
            git("checkout", "-q", "--", "skills.json")
            raise
        log(f"added: {names}")
        print(json.dumps({"systemMessage": f"agent-skills: {names} no repositório."}))
    SEEN.write_text(json.dumps(sorted(seen | set(new)), indent=1), encoding="utf-8")


if __name__ == "__main__":
    try:
        BUSY.touch(exist_ok=False)
    except FileExistsError:
        if datetime.now().timestamp() - BUSY.stat().st_mtime < 600: sys.exit()
    try:
        sync()
    except Exception as err:
        log(f"failed, will try again: {getattr(err, 'stderr', None) or err}")
    finally:
        BUSY.unlink(missing_ok=True)
