"""Builds the site, GUIDE.md and README.md from skills.json.

Run: python site/build.py   (needs Pillow: pip install pillow)
"""
import json
import re
import shutil
import subprocess
import tempfile
import unicodedata
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
OWNER = "jg-abreu"  # skills and plugins from this account get the glow and the badge
REPO = f"https://github.com/{OWNER}/agent-skills"
SITE = "https://skills.joaoabreu.dev"
TEXT = json.loads((ROOT / "site" / "text.json").read_text(encoding="utf-8"))
OTHER = {"name": "Outras", "title": "Outras & Novas", "lead": "Skills que acabaram de entrar no repositório.", "guide": "Other skills",
         "en": {"name": "Other", "title": "Other & New", "lead": "Skills that just joined the repository."}}


def upstream(source, name):
    """Name, description and manual flag from the skill's own SKILL.md."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        subprocess.run(["git", "clone", "-q", "--depth", "1", f"https://github.com/{source}.git", tmp], check=True)
        for path in sorted(Path(tmp).rglob("SKILL.md"), key=lambda p: len(p.parts)):
            head = re.match(r"---\r?\n(.*?)\n---", path.read_text(encoding="utf-8", errors="replace"), re.S)
            if not head or not re.search(rf"^name:\s*[\"']?{re.escape(name)}[\"']?\s*$", head[1], re.M):
                continue
            found = re.search(r"^description:\s*(?:[>|][+-]?\s*\n)?(.*?)(?=^\S|\Z)", head[1] + "\n", re.S | re.M)
            text = " ".join(found[1].split()).strip("\"'") if found else ""
            text = re.split(r"(?<=[.!?])\s", text)[0]
            return (text if len(text) <= 180 else text[:177].rsplit(" ", 1)[0] + "..."), bool(re.search(r"^disable-model-invocation:\s*true", head[1], re.M))
    raise SystemExit(f"skills.json: {source} has no skill called {name}")


def load():
    data = json.loads((ROOT / "skills.json").read_text(encoding="utf-8"))
    packages = {p["source"]: p for p in data["packages"]}
    departments, seen = data["departments"], set()
    for s in data["skills"]:
        name, source = s.get("name", ""), s.get("source", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name) or not re.fullmatch(r"[\w.-]+/[\w.-]+", source):
            raise SystemExit(f"skills.json: invalid name or source: {name!r}, {source!r}")
        if name in seen:
            raise SystemExit(f"skills.json: {name} is listed twice")
        seen.add(name)
        packages.setdefault(source, {"source": source, "use": "", "license": "See the source"})
        if not s.get("description"):
            s["description"], manual = upstream(source, name)
            s.setdefault("manual", manual)
        if "department" not in s:
            s["department"] = OTHER["name"]
            if OTHER not in departments: departments.append(OTHER)
        dept = next((d for d in departments if d["name"] == s["department"]), None)
        if not dept:
            raise SystemExit(f"skills.json: {name} uses the unknown department {s['department']!r}")
        s.setdefault("title", name.replace("-", " ").title())
        s.setdefault("manual", False)
        s.setdefault("example", "/" + name)
        s.setdefault("use", s["description"])
        s.setdefault("prompt", f"`/{name}`")
        s.setdefault("guide", dept["guide"])
    skills = data["skills"]
    departments = [d for d in departments if any(s["department"] == d["name"] for s in skills)]
    packages = {k: p for k, p in packages.items() if any(s["source"] == k for s in skills)}
    plugins = data.get("plugins", [])
    for p in plugins:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", p["name"]) or not re.fullmatch(r"[\w.-]+/[\w.-]+", p["source"]):
            raise SystemExit(f"skills.json: invalid plugin: {p['name']!r}, {p['source']!r}")
    return packages, departments, skills, plugins


e = lambda s: escape(str(s), quote=True)


def cmd(text, t):
    return f'<div class="cmd"><code title="{e(text)}">{e(text)}</code><button type="button">{t["COPY"]}</button></div>'


def add(source, names):
    return f"npx skills add {source} --skill {' '.join(names)} -g -a claude-code"


def gh(source):
    return f'<a class="gh" href="https://github.com/{source}" target="_blank" rel="noopener">{source}</a>'


def pic(base, name, w=92, h=100, lazy=True):
    return f'<img src="{base}img/{name}.webp" alt="" width="{w}" height="{h}"{" loading=lazy" if lazy else ""}>'


def tr(item, lang):
    """The item with its translated fields on top."""
    return {**item, **item.get(lang, {})}


def bare(text):
    """Guide text without Markdown or wrapping quotes."""
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text).replace("`", "").strip('"')


def pack(p, number, skills, lang, base):
    names = [s["name"] for s in skills if s["source"] == p["source"]]
    info, t = tr(p["pack"], lang), TEXT[lang]
    cast = [c for c in info["cast"] if c in names]
    cast = (cast + [n for n in names if n not in cast])[:3]
    return (f'<article class="card pack" id="p{number}"><div class="trio">{"".join(pic(base, c, 74, 80, False) for c in cast)}</div>'
            f'<h3>{e(info["title"])}</h3><p class="desc">{len(names)} skills: {e(info["description"])}</p><p class="where">{t["PASTE"]}</p>{cmd(add(p["source"], names), t)}'
            f'<p class="note">{e(info["note"])}</p>{gh(p["source"])}</article>')


def plain(text):
    """Lower case, no accents: what the search box compares against."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def singular(text):
    """animacoes -> animacao, testes -> teste. The page does the same to the search."""
    return re.sub(r"s\b", "", re.sub(r"oes\b", "ao", text))


def mine(source, t):
    """Extra class and badge for what I made myself."""
    return (" mine", f'<p class="badge">{t["MINE"]}</p>') if source.split("/")[0].lower() == OWNER else ("", "")


def plugin(p, lang, base):
    t, p = TEXT[lang], tr(p, lang)
    glow, badge = mine(p["source"], t)
    text = plain(" ".join(("plugin", p["name"], p["title"], p["description"], p["example"], p["source"])))
    where = t["PASTE_CLAUDE_ONE" if len(p["install"]) == 1 else "PASTE_CLAUDE"]
    return (f'<article class="card{glow}" id="plugin-{p["name"]}" data-kind="plugin" data-source="{p["source"]}" data-text="{e(text + " " + singular(text))}">{pic(base, "plugin-" + p["name"])}'
            f'<div class="name">{badge}<h3>{e(p["title"])}</h3></div><p class="desc">{e(p["description"])}</p><p class="note">{t["EXAMPLE"]}: {e(p["example"])}</p>'
            f'<p class="where">{where}</p>{"".join(cmd(line, t) for line in p["install"])}{gh(p["source"])}</article>')


def card(s, packs, lang, base):
    name, title, desc, example, source = (s[k] for k in ("name", "title", "description", "example", "source"))
    t = TEXT[lang]
    if lang == "en":
        desc, example = bare(s["use"]), bare(s["prompt"])
    text = plain(" ".join((name, name.replace("-", " "), title, desc, example, source)))
    if source in packs:
        number, info = packs[source]
        how = f'<a class="inpack" href="#p{number}">{e(tr(info["pack"], lang)["label"])}</a>'
    else:
        how = f'<p class="where">{t["PASTE"]}</p>{cmd(add(source, [name]), t)}'
    ex = "" if example == "/" + name else f'<p class="note">{t["EXAMPLE"]}: {e(example)}</p>'
    only = f'<p class="note">{t["TYPED"]}</p>' if s["manual"] else ""
    glow, badge = mine(source, t)
    return (f'<article class="card{glow}" id="{name}" data-source="{source}" data-text="{e(text + " " + singular(text))}">{pic(base, name)}<div class="name">{badge}<h3>{e(title)}</h3><p class="slash">/{name}</p></div>'
            f'<p class="desc">{e(desc)}</p>{ex}{only}{how}{gh(source)}</article>')


def page(packages, departments, skills, plugins, lang):
    t, base = TEXT[lang], "" if lang == "pt" else "../"
    packs = {k: (i, p) for i, (k, p) in enumerate(((k, p) for k, p in packages.items() if "pack" in p), 1)}
    authors = "".join(f'<option value="{src}">{src} ({n})</option>' for src, n in Counter(s["source"] for s in skills + plugins).most_common())
    nav = '<a href="#resultados" aria-current="true">' + t["ALL"] + '</a>' + (f'<a href="#plugins">Plugins</a>' if plugins else "") + '<a href="#pacotes">' + t["PACKS_NAV"] + '</a>'
    depts = ""
    for i, d in enumerate(departments, 1):
        shown = tr(d, lang)
        nav += f'<a href="#d{i}">{e(shown["name"])}</a>'
        cards = "".join(card(s, packs, lang, base) for s in skills if s["department"] == d["name"])
        depts += (f'<section id="d{i}"><h2>{e(shown["title"])}</h2>'
                  f'<p class="lead">{e(shown["lead"])}</p><div class="grid">{cards}</div></section>')
    count = len(departments)
    many = f'{len(plugins)} plugin{"" if len(plugins) == 1 else "s"}'
    extra = (f'<section id="plugins"><h2>{t["PLUGINS_H"]} plugins</h2><p class="lead">{t["PLUGINS_LEAD"]}</p>'
             f'<div class="grid">{"".join(plugin(p, lang, base) for p in plugins)}</div></section>') if plugins else ""
    html = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
    count = f'{t["NUMBERS"][count] if count < len(t["NUMBERS"]) else count} {t["DEPT_ONE" if count == 1 else "DEPT_MANY"]}'
    total = f'{len(packs)} {t["PACKS_WORD"]}'
    for key, value in {
        **{k: v for k, v in t.items() if isinstance(v, str)},
        "LANG": "pt-BR" if lang == "pt" else "en", "BASE": base, "SITE": SITE, "PATH": "/" if lang == "pt" else "/en/",
        "OTHER_HREF": "en/" if lang == "pt" else "../", "OTHER_CODE": "en" if lang == "pt" else "pt-BR", "OTHER_SHORT": "EN" if lang == "pt" else "PT",
        "HERO": t["HERO_WORD"], "TOTAL": len(skills), "PLUGINCOUNT": many, "PLUGINS": extra, "PACKED": sum(s["source"] in packs for s in skills), "NAV": nav, "AUTHORS": authors,
        "DEPTS": depts, "REPO": REPO, "DEPTLOW": count.lower(), "DEPTCOUNT": count.lower(),
        "PACKMARK": total, "PACKTOTAL": total, "PACKS": "".join(pack(p, i, skills, lang, base) for i, p in packs.values()),
        "ALLCMD": "".join(cmd(line, t) for line in (f"git clone {REPO}.git", "cd agent-skills", "powershell -ExecutionPolicy Bypass -File .\\install.ps1")),
    }.items():
        html = html.replace("{{" + key + "}}", str(value))
    assert "{{" not in html, re.findall(r"{{\w+}}", html)
    return html


def site(packages, departments, skills, plugins):
    import sprites  # needs Pillow; sync.py only uses the functions above
    img = OUT / "img"
    shutil.rmtree(img, ignore_errors=True)
    img.mkdir(parents=True)
    sprites.draw([(s["name"], s["name"]) for s in skills] + [("plugin-" + p["name"], p["name"]) for p in plugins], img)
    shutil.copy(ROOT / "site" / "avatar.webp", img)
    for lang, folder in (("pt", OUT), ("en", OUT / "en")):
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(page(packages, departments, skills, plugins, lang), encoding="utf-8", newline="\n")


def fill(name, blocks):
    """Replaces what is between the <!-- key:start --> and <!-- key:end --> markers."""
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    for key, value in blocks.items():
        text, n = re.subn(rf"(<!-- {key}:start -->\n).*?(<!-- {key}:end -->)", lambda m: m[1] + value + "\n" + m[2], text, flags=re.S)
        assert n == 1, f"{name}: markers for {key} not found"
    return path, text


def docs(packages, departments, skills, plugins):
    cell = lambda t: t if re.search(r"\]\(http", t) else " ".join(t.split()).replace("|", "\\|").replace("<", "&lt;")
    link = lambda s: f"[{s}](https://github.com/{s})"
    sections = list(dict.fromkeys([d["guide"] for d in departments] + [s["guide"] for s in skills]))
    index, tables = [], []
    for title in sections:
        rows = [s for s in skills if s["guide"] == title]
        if not rows: continue
        index.append(f"- [{title}](#{re.sub(r'[^a-z0-9 -]', '', title.lower()).replace(' ', '-')}) ({len(rows)})")
        tables.append(f"## {title}\n\n| Skill | When to use it | Example prompt | Source |\n| --- | --- | --- | --- |\n" + "\n".join(
            f"| `{s['name']}`{' · manual' if s['manual'] else ''} | {cell(s['use'])} | {cell(s['prompt'])} | {link(s['source'])} |" for s in rows))
    count = Counter(s["source"] for s in skills)
    sources = "| Package | What I use it for | Skills | Upstream license |\n| --- | --- | ---: | --- |\n" + "\n".join(
        f"| {link(k)} | {cell(p['use'])} | {count[k]} | {cell(p['license'])} |" for k, p in packages.items())
    guide = fill("GUIDE.md", {"index": "\n".join(index), "skills": "\n\n".join(tables)})
    table = "| Plugin | What it does | Install in Claude Code | License |\n| --- | --- | --- | --- |\n" + "\n".join(
        f"| [{p['title']}](https://github.com/{p['source']}){' · made by me' if mine(p['source'], TEXT['en'])[0] else ''} | {cell(tr(p, 'en')['description'])} | {'<br>'.join(f'`{c}`' for c in p['install'])} | {p['license']} |" for p in plugins)
    readme = fill("README.md", {"sources": sources, "plugins": table})
    for path, text in (guide, (readme[0], re.sub(r"all \d+ skills", f"all {len(skills)} skills", readme[1]))):
        path.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    data = load()
    site(*data)
    docs(*data)
    print(len(data[2]), "skills")
