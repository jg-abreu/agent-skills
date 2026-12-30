"""Keeps skills.json in step with the skills installed on this computer.

Runs from a Claude Code SessionStart hook.
- Installed: the skills CLI records each global install in ~/.agents/.skill-lock.json.
  A skill from a public GitHub repository gets an entry. One deleted from the list by
  hand stays out, and skills copied by hand are never published.
- Deleted: a listed skill that was in ~/.claude/skills and is gone leaves the list. Its
  entry is kept in the local state file and comes back if the skill is installed again.
Turning a skill off changes nothing here.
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
MANY = 15  # more than this gone at once looks like a problem, not a choice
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


def dump(data):
    line = lambda o: json.dumps(o, ensure_ascii=False)
    skills = ",\n".join("    {\n" + ",\n".join(f"      {line(k)}: {line(v)}" for k, v in s.items()) + "\n    }" for s in data["skills"])
    rows = lambda key: ",\n".join("    " + line(o) for o in data[key])
    return f'{{\n  "packages": [\n{rows("packages")}\n  ],\n  "departments": [\n{rows("departments")}\n  ],\n  "plugins": [\n{rows("plugins")}\n  ],\n  "skills": [\n{skills}\n  ]\n}}\n'


def sync():
    state = {"seen": [], "present": [], "removed": {}}
    if SEEN.exists():
        saved = json.loads(SEEN.read_text(encoding="utf-8"))
        state.update(saved if isinstance(saved, dict) else {"seen": saved})
    folder, path = CLAUDE / "skills", ROOT / "skills.json"
    if not folder.is_dir(): return
    here = {p.parent.name for p in folder.glob("*/SKILL.md")}
    installed = json.loads(LOCK.read_text(encoding="utf-8")).get("skills", {}) if LOCK.exists() else {}
    listed = {s["name"] for s in json.loads(path.read_text(encoding="utf-8"))["skills"]}
    new = {n: s for n, s in installed.items() if n in here and n not in state["seen"]}
    gone = sorted((set(state["present"]) & listed) - here)

    if len(gone) > MANY:
        log(f"nothing removed, {len(gone)} skills disappeared at once: {', '.join(gone)}")
        gone = []
    if new or gone:
        what = ", ".join([*new, *gone])
        if git("status", "--porcelain") or git("branch", "--show-current") != "main":
            return log(f"waiting, the repository has work in progress: {what}")
        git("pull", "--ff-only", "-q")
        if git("rev-parse", "HEAD") != git("rev-parse", "origin/main"):
            return log(f"waiting, main has commits that were not pushed: {what}")

        data = json.loads(path.read_text(encoding="utf-8"))
        listed = {s["name"] for s in data["skills"]}
        added, dropped = [], {s["name"]: {"entry": s, "after": data["skills"][i - 1]["name"] if i else ""}
                              for i, s in enumerate(data["skills"]) if s["name"] in gone}
        data["skills"] = [s for s in data["skills"] if s["name"] not in dropped]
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
            old = state["removed"].get(name)
            known = old and old["entry"]["source"].lower() == source.lower()
            names = [s["name"] for s in data["skills"]]
            at = names.index(old["after"]) + 1 if known and old["after"] in names else len(names)
            data["skills"].insert(at, old["entry"] if known else {"name": name, "source": source})
            added.append(name)

        changes = [f"{verb} {', '.join(names)}" for verb, names in (("add", added), ("remove", list(dropped))) if names]
        if changes:
            before = git("rev-parse", "HEAD")
            path.write_text(dump(data), encoding="utf-8", newline="\n")
            try:
                git("commit", "-q", "-m", "feat: " + " and ".join(changes), "--", "skills.json")
                git("push", "-q", "origin", "main")
            except subprocess.SubprocessError:
                git("reset", "-q", before)
                git("checkout", "-q", "--", "skills.json")
                raise
            log("; ".join(changes))
            print(json.dumps({"systemMessage": "agent-skills: " + "; ".join(changes)}))
        listed = {s["name"] for s in data["skills"]}
        state["removed"] = {n: r for n, r in {**state["removed"], **dropped}.items() if n not in added}
        state["seen"] = sorted((set(state["seen"]) | set(new)) - set(dropped))
    keep = set(state["present"]) & listed - here  # gone but not removed: too many at once
    state["present"] = sorted(here & listed | keep)
    SEEN.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")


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
