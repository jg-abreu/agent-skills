# Agent skills

[![PowerShell installer](https://img.shields.io/badge/installer-PowerShell-2766A3)](install.ps1) [![MIT license](https://img.shields.io/badge/license-MIT-39764D)](LICENSE)

When I set up a new Windows machine, I want the skills I use in Claude Code and Codex back in one place. I keep my selection here with a PowerShell installer and a guide to when I use each skill.

**Live:** https://skills.joaoabreu.dev · **Stack:** PowerShell · Python · Cloudflare

[Open the site](https://skills.joaoabreu.dev/en/) · [Browse the skills guide](GUIDE.md) · [View the installer](install.ps1)

## What it does

### Usage examples

Suppose an enrollment test passes locally but fails in CI. Here is how I would work through it:

| Task | Skill | Example prompt |
| --- | --- | --- |
| Diagnose the failure | `diagnosing-bugs` | Use diagnosing-bugs to investigate why the enrollment test passes locally but fails in GitHub Actions. Start by comparing the two environments. |
| Capture the expected behavior | `tdd` | Use tdd to write a failing test for this case: when a student cancels, only the first person on the waitlist should get the seat. |
| Prepare the change for review | `pr` | Use pr to draft a pull request description from this branch. Explain what caused the failure, what changed, and how I tested it. |

[Explore all 93 skills and example prompts →](GUIDE.md)

### Sources

<!-- sources:start -->
| Package | What I use it for | Skills | Upstream license |
| --- | --- | ---: | --- |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Planning features, testing, reviewing changes and writing | 39 | MIT |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | Java and Spring Boot, APIs, databases, containers and TypeScript | 16 | MIT |
| [anthropics/skills](https://github.com/anthropics/skills) | Posters and MCP servers | 2 | Apache 2.0 in each selected skill |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | React and Next.js performance | 1 | Per skill. The React skill declares MIT |
| [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) | Auditing accessibility, page speed and site quality | 3 | MIT |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | Designing and reviewing interface motion | 2 | MIT |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | Finding skills for unfamiliar tasks | 1 | MIT |
| [blader/humanizer](https://github.com/blader/humanizer) | Editing drafts in the author's voice | 1 | MIT |
| [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) | Testing a business idea and planning its launch | 11 | MIT |
| [jimliu/baoyu-skills](https://github.com/jimliu/baoyu-skills) | Reading YouTube videos through their transcripts | 1 | MIT |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | Marketing pages, ads, SEO and social posts | 7 | MIT |
| [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) | Browser automation and Playwright tests | 1 | Apache 2.0 |
| [upstash/context7](https://github.com/upstash/context7) | Reading current library docs | 1 | MIT |
| [supabase/agent-skills](https://github.com/supabase/agent-skills) | Working with Supabase | 1 | MIT |
| [nidhinjs/prompt-master](https://github.com/nidhinjs/prompt-master) | Writing prompts for other AI tools | 1 | MIT |
| [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | Researching what is recent | 1 | MIT |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Choosing styles, palettes and type | 1 | MIT |
| [zarazhangrui/frontend-slides](https://github.com/zarazhangrui/frontend-slides) | HTML presentations | 1 | MIT |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Designing and auditing front ends | 1 | Apache 2.0 |
| [AndresCalvet/social-post-polish](https://github.com/AndresCalvet/social-post-polish) |  | 1 | See the source |
<!-- sources:end -->

### Plugins

A skill teaches Claude one task. A plugin is a package that can bring several skills and tools together.

<!-- plugins:start -->
| Plugin | What it does | Install in Claude Code | License |
| --- | --- | --- | --- |
| [DevKit](https://github.com/jg-abreu/devkit) · made by me | A career toolbox for developers in Brazil: résumé, LinkedIn, GitHub, posts, applications and messages. It speaks Portuguese. | `/plugin marketplace add jg-abreu/devkit`<br>`/plugin install devkit@devkit` | MIT |
| [Método dos Poliglotas](https://github.com/jg-abreu/metodo-dos-poliglotas) · made by me | An English teacher for Brazilians: suggests what to watch, practises by text or voice and keeps your progress. | `/plugin marketplace add jg-abreu/metodo-dos-poliglotas`<br>`/plugin install ingles@professor-ingles` | MIT |
| [Playwright](https://github.com/microsoft/playwright-mcp) | Lets Claude open sites, click, fill in forms and take screenshots. | `/plugin install playwright@claude-plugins-official` | Apache 2.0 |
<!-- plugins:end -->

## Run it

You need PowerShell 5.1 or later, Git, and Node.js 18 or later with npm. Some individual tools have extra requirements: Python 3.8+ for the founder tools, `jq` for the web audit helper, and Bun (or `npx`, which fetches it) plus optionally `yt-dlp` for the YouTube transcript tool.

```powershell
git clone https://github.com/jg-abreu/agent-skills.git
cd agent-skills
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

The script calls the [skills CLI](https://skills.sh/) once per source, installs the selected names at user level in `~/.agents/skills`, and links them into `~/.claude/skills`. It prints a per-package summary and exits with code 1 if a package fails.

Running it again reinstalls those names from upstream. The list fixes which skills to fetch, while their contents can change between runs. Review a skill’s `SKILL.md` and bundled scripts before installing it.

## How it is built

The list lives in [skills.json](skills.json). The installer reads it, and every push to `main` rebuilds the [site](https://skills.joaoabreu.dev), the guide and the table above. Cloudflare builds and hosts the site.

- **Add a skill:** an entry with `name` and `source` is enough. The description then comes from the skill's own `SKILL.md`, and `department`, `description` and `example` (Portuguese), `use` and `prompt` (English) override the defaults.
- **Remove a skill:** delete its entry.
- **Plugins:** they have their own `plugins` list, edited by hand. Skills and plugins from my account glow on the site.

On my machine, a Claude Code `SessionStart` hook runs [site/sync.py](site/sync.py), which adds the public skills I install with the skills CLI and removes the ones I delete. Turning a skill off doesn't change the list.

If a name doesn't exist in its source, the build fails and the published site stays as it was. To preview locally, run `pip install pillow`, then `python site/build.py`, and open `docs/index.html`.

## Tests

There is no test suite. `site/build.py` checks [skills.json](skills.json) before it writes anything, and stops with a message when:

- a name or a source is invalid;
- a skill is listed twice;
- a skill doesn't exist in its source;
- a skill uses a department that isn't in the list;
- a plugin has an invalid name or source.

GitHub Actions runs the build on every pull request and on every push to `main`.

## License

The installer and documentation are under the [MIT License](LICENSE). Each third-party skill is distributed by its author under its upstream terms.

---
[João Abreu](https://joaoabreu.dev) · Back-end · Java · Spring Boot
