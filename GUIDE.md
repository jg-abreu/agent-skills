# Skills guide

Each entry includes a task, an example prompt and the original source. In Codex, name the skill in your request. In Claude Code, use `/skill-name` followed by your request. Entries marked **manual** show the slash command.

<!-- index:start -->
- [Engineering and project work](#engineering-and-project-work) (37)
- [Back-end and data](#back-end-and-data) (13)
- [Interface and accessibility](#interface-and-accessibility) (14)
- [Writing and documentation](#writing-and-documentation) (6)
- [Business planning](#business-planning) (11)
- [Skill discovery](#skill-discovery) (2)
- [Reading sources](#reading-sources) (1)
<!-- index:end -->

## Common flows

| Goal | Skills, in order |
| --- | --- |
| Shape and build a feature | `grill-with-docs` → `to-spec` → `to-tickets` → `implement` → `code-review` → `pr` |
| Fix a hard bug | `diagnosing-bugs` → `tdd` (regression test first) → `pr` |
| Build a UI | `frontend-design` or `emil-design-eng` → `web-design-guidelines` → `accessibility` |
| Before launching a site | `web-quality-audit` → `performance` if something is slow |
| Test a business idea | `founder-board` → `founder-competitors` → `founder-consumer` → `founder-pricing` → `founder-offer` → `founder-cfo` → `founder-marketing` → `founder-brand` → `founder-ops` → `founder-launch` → `founder-plan` |
| Write an article | `writing-fragments` → `writing-beats` → `writing-shape` → `humanizer` |
| Don't know where to start | `ask-matt` (for mattpocock skills) or `find-skills` (for new ones) |

<!-- skills:start -->
## Engineering and project work

| Skill | When to use it | Example prompt | Source |
| --- | --- | --- | --- |
| `grill-with-docs` · manual | Interviews you about a plan until it holds up, writing ADRs and glossary entries along the way. | `/grill-with-docs checkout with Paddle` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `grill-me` · manual | A relentless interview to sharpen a plan. | `/grill-me my study plan` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `grilling` | Same interview, loaded by phrases like "grill me". | Grill me on moving reminders from email to SMS. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `to-spec` · manual | Turns the current conversation into a spec and publishes it to the issue tracker. No new interview. | `/to-spec` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `to-tickets` · manual | Splits a plan or spec into small end-to-end tickets with their blocking order. | `/to-tickets` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `wayfinder` · manual | For work too big for one session: a map of decision tickets on the tracker, resolved one at a time. | `/wayfinder phase 2 of the site` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `to-questionnaire` · manual | Turns a decision you can't answer alone into a questionnaire for someone else. | `/to-questionnaire questions for the CEO about refunds` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `research` | Researches a question in primary sources and saves the findings as Markdown in the repo. | "research Paddle's Pix support" | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `domain-modeling` | Keeps the project's glossary and ADRs: terms, definitions, decisions. | "add 'Material' to the glossary" | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `prototype` | A throwaway prototype to answer one design question (a state model or a UI). | "prototype the cart states" | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `implement` · manual | Implements a piece of work from a spec or tickets. | `/implement #12` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `implement-spec` · manual | Implements the output of `/to-spec` + `/to-tickets`. | `/implement-spec` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `tdd` | Test-first, red-green-refactor, for features and bug fixes. | Use tdd to check that cancelling one enrollment frees exactly one seat. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `diagnosing-bugs` | A disciplined loop for hard bugs and performance regressions: reproduce, hypothesise, prove. | Investigate why the enrollment test passes locally but fails in CI. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `codebase-design` | Vocabulary for deep modules: interfaces, seams, testability. | "design the interface of the payments module" | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `improve-codebase-architecture` · manual | Scans the code for modules worth deepening, shows an HTML report, then grills you on the one you pick. | `/improve-codebase-architecture` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `migrate-to-shoehorn` | Replaces `as` assertions in TypeScript tests with `@total-typescript/shoehorn`. | "migrate these tests to shoehorn" | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `setup-ts-deep-modules` · manual | Adds dependency-cruiser so each TypeScript package is only reachable through its entry files. | `/setup-ts-deep-modules` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `e2e-testing` | Playwright tests: page objects, configuration, CI and flaky tests. | write an E2E test for the checkout | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `code-review` | Reviews changes since a commit or branch on two axes: the repo's standards and what the issue asked for. | `/code-review since main` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `pr` | Writes the pull request description. | Draft a PR description explaining the waitlist fix and its regression test. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `triage` · manual | Moves issues and outside PRs through triage states and writes briefs an agent can pick up. | `/triage` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `retro` · manual | Retrospective of a coding session: what worked, what to change. | `/retro` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `git-guardrails-claude-code` | Adds Claude Code hooks that block dangerous git commands (`push`, `reset --hard`, `clean`, `branch -D`). | "add git guardrails to this repo" | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `git-workflow` | Branching, commit conventions, merge versus rebase and conflict resolution. | tidy my commits before the PR | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `docker-patterns` | Dockerfiles and Compose: security, networking, volumes and multiple services. | write a Compose file for the API and Postgres | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `deployment-patterns` | CI/CD pipelines, health checks, rollback and production readiness. | check whether the API is ready for production | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `setup-matt-pocock-skills` · manual | One-time setup per repo: issue tracker, triage labels and where domain docs live. Run it before the other engineering skills. | `/setup-matt-pocock-skills` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `ea` · manual | An executive assistant: hand it any task and it remembers what it learns. | `/ea migrate the tests to Vitest` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `handoff` · manual | Compacts the conversation into a handoff document for the next agent. | `/handoff` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `claude-handoff` · manual | Hands the conversation to a fresh background agent that keeps working. | `/claude-handoff` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `loop-me` · manual | Interviews you about the workflows you want to automate in the workspace. | `/loop-me` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `wizard` | Generates an interactive bash script that walks a human through steps only they can do (logins, dashboards, secrets). | "make a wizard to set up the Cloudflare secrets" | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `software-factory` · manual | Shared language for designing a software factory: the tasks agents run and the services they plug into. | `/software-factory` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `teach` · manual | Teaches a concept inside the current workspace. | `/teach React Server Components` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `wait-what` · manual | "That didn't land": makes the agent explain its last message again, differently. | `/wait-what` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `scaffold-exercises` | Creates folders of exercises (problem, solution, explainer) for a course. | "scaffold a section on arrays" | [mattpocock/skills](https://github.com/mattpocock/skills) |

## Back-end and data

| Skill | When to use it | Example prompt | Source |
| --- | --- | --- | --- |
| `springboot-patterns` | Structure of a Spring Boot back end: REST layer, services, data access, caching and async work. | review the structure of the orders service | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `springboot-tdd` | Test-first Spring Boot with JUnit 5, Mockito, MockMvc, Testcontainers and JaCoCo. | build the orders endpoint, tests first | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `springboot-security` | Reviews Spring Security: authentication, authorization, validation, CSRF, secrets and rate limiting. | review the security of the JWT login | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `springboot-verification` | Build, static analysis, tests with coverage and security scans before a pull request. | verify the project before I open the PR | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `jpa-patterns` | JPA and Hibernate: entities, relationships, transactions, pagination and N+1 queries. | find the N+1 query in the orders list | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `java-coding-standards` | Java conventions for Spring Boot and Quarkus: naming, immutability, Optional, streams and exceptions. | review this class against the Java standards | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `api-design` | REST design: resource names, status codes, pagination, errors, versioning and rate limits. | design the cart endpoints | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `backend-patterns` | Server-side patterns for Node.js, Express and Next.js API routes. | review this Next.js API route | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `hexagonal-architecture` | Ports and Adapters in Java, Kotlin, TypeScript and Go, when domain logic is mixed with I/O. | move the discount rule out of the controller | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `error-handling` | Typed errors, retries, circuit breakers and user-facing messages in TypeScript, Python and Go. | design the error types for the checkout | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `postgres-patterns` | PostgreSQL schemas, indexes, security and slow queries. | why is this query slow? | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `database-migrations` | Safe schema changes: zero-downtime renames, concurrent indexes and batched backfills. | rename this column with no downtime | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `redis-patterns` | Redis for caching, distributed locks, rate limiting and pub/sub. | cache the product list | [affaan-m/ECC](https://github.com/affaan-m/ECC) |

## Interface and accessibility

| Skill | When to use it | Example prompt | Source |
| --- | --- | --- | --- |
| `frontend-design` | Picks a visual direction (type, colour, layout) that doesn't look like a template. In a project with its own theme, name the theme file in the request. | "design the home page following docs/theme.md" | [anthropics/skills](https://github.com/anthropics/skills) |
| `theme-factory` | Applies one of 10 preset themes, or a new one, to slides, docs or landing pages. Not for projects that already have a theme. | "apply a theme to this deck" | [anthropics/skills](https://github.com/anthropics/skills) |
| `web-artifacts-builder` | Builds larger claude.ai artifacts with React, Tailwind and shadcn/ui. | "build a budget tracker artifact" | [anthropics/skills](https://github.com/anthropics/skills) |
| `webapp-testing` | Drives a local app with Playwright: clicks, screenshots, browser logs. | "open localhost:3000 and test the checkout" | [anthropics/skills](https://github.com/anthropics/skills) |
| `web-design-guidelines` | Reviews UI code against Vercel's Web Interface Guidelines (focus, forms, touch, typography, i18n, hover) and lists findings as `file:line`. Reads code only; changes nothing. | `/web-design-guidelines src/components/Header.tsx` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) |
| `vercel-react-best-practices` | 70 React and Next.js performance rules (waterfalls, bundle size, server components, re-renders). Loads on its own when writing React. | "review the product page for performance" | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) |
| `accessibility` | WCAG 2.2 audit: alt text, contrast, headings, ARIA, keyboard, screen readers. Measures the live page when it is running. | `/accessibility audit the home page` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) |
| `web-quality-audit` | Lighthouse-style audit of performance, accessibility, SEO and best practices, measured on the running page. Best before a launch. | `/web-quality-audit http://localhost:3000 on mobile` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) |
| `performance` | Loading speed: images, fonts, cache, render-blocking JS, LCP, INP and CLS. Also used by `web-quality-audit`. | "the store page loads slowly on mobile" | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) |
| `emil-design-eng` | Builds an animation or interface detail in the order that makes it feel right: whether to animate at all, property, curve, duration, interruption and exit. Writes the code. | `/emil-design-eng mobile menu sliding up, CSS only, with prefers-reduced-motion` | [emilkowalski/skills](https://github.com/emilkowalski/skills) |
| `improve-animations` | Reviews, audits and fixes existing motion, and finds where motion would help or should go. | `/improve-animations review src/components/Menu.tsx` | [emilkowalski/skills](https://github.com/emilkowalski/skills) |
| `react-patterns` | React 18 and 19: hooks, server and client components, Suspense, forms and data fetching. | review the hooks in this component | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `typescript-patterns` | Strict TypeScript: type design, narrowing, generics, async code and module boundaries. | remove the any types from this file | [affaan-m/ECC](https://github.com/affaan-m/ECC) |
| `nextjs-turbopack` | Next.js 16+ and Turbopack: slow dev startup, hot reload and bundler choices. | the dev server takes too long to start | [affaan-m/ECC](https://github.com/affaan-m/ECC) |

## Writing and documentation

| Skill | When to use it | Example prompt | Source |
| --- | --- | --- | --- |
| `writing-fragments` · manual | Writing, step 1: collect raw fragments, no structure yet. | `/writing-fragments` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `writing-beats` · manual | Writing, step 2: arrange the material into a sequence of beats. | `/writing-beats` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `writing-shape` · manual | Writing, step 3: shape it into an article, paragraph by paragraph. | `/writing-shape` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `humanizer` | Rewrites text that sounds AI-written (dashes everywhere, forced triads, inflated claims) without changing what it says. | "humanize this README" | [blader/humanizer](https://github.com/blader/humanizer) |
| `writing-for-agents` | How to write skills, `AGENTS.md` and `CLAUDE.md` that agents follow. | "review this AGENTS.md" | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `perfect-docs` | The target state for a library's docs site, with every code example checked against the source. | audit the docs of this library | [mattpocock/skills](https://github.com/mattpocock/skills) |

## Business planning

| Skill | When to use it | Example prompt | Source |
| --- | --- | --- | --- |
| `founder-board` | A three-member board scores the idea, names the risks and votes fund, fund with conditions, or pass. | Review my idea for a paid tutoring service for first-year students. | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-competitors` | Maps direct and indirect competitors and substitutes from public sources, with prices and complaints, and finds the gap. | Which alternatives do first-year students use for calculus tutoring, and what do they pay? | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-consumer` | A panel of simulated buyers (100, or 20 with `--quick`) sees the pitch; tallies who buys, who doesn't and why. | Run a simulated buyer panel for my weekly calculus group. What objections come up? | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-pricing` | Turns the panel's price answers into a price range, a good/better/best ladder and an opening offer. | Compare the panel’s price estimates with my break-even cost per seat. | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-offer` | Builds the offer: solutions to each buyer problem, honest bonuses, a guarantee and real urgency. | Build a four-session calculus package around the students’ top two objections. | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-cfo` | Unit economics: margin, break-even, year 1 month by month, cash needed and what-if scenarios. | How many seats must I fill to cover the tutor and room each week? | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-marketing` | Positioning, channels, a dated 30-day campaign, the first hooks and a budget split. | Draft the first two weeks of outreach for my evening tutoring group. | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-brand` | Name (with trademark and domain checks), voice, tagline and a brief for the look. | Suggest names for my tutoring service that a student can remember after hearing once. | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-ops` | Suppliers, staffing, opening and closing routines, permits and a risk register. | Plan booking, tutor scheduling and cancellations for the first week. | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-launch` | A cheap real-world test first, then a dated launch plan and the first 30 days. | Design a paid pilot for one calculus group before I rent a classroom. | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |
| `founder-plan` | Compiles everything into one business plan with a verdict computed from the numbers. | Compile the pilot results, pricing and costs into a plan I can share with a partner. | [jakeschincariol/founder-skill](https://github.com/jakeschincariol/founder-skill) |

## Skill discovery

| Skill | When to use it | Example prompt | Source |
| --- | --- | --- | --- |
| `ask-matt` · manual | Tells you which skill or flow fits your situation. | `/ask-matt I have a vague feature idea, where do I start?` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `find-skills` | Searches [skills.sh](https://skills.sh/) for a skill, checks installs and source, and installs it. | `/find-skills accessibility` | [vercel-labs/skills](https://github.com/vercel-labs/skills) |

## Reading sources

| Skill | When to use it | Example prompt | Source |
| --- | --- | --- | --- |
| `baoyu-youtube-transcript` | Downloads a YouTube video's transcript (manual or auto captions) with chapters and timestamps, so the agent can summarize it or answer questions about it. | "get the transcript of https://www.youtube.com/watch?v=... and summarize it" | [jimliu/baoyu-skills](https://github.com/jimliu/baoyu-skills) |
<!-- skills:end -->

[Installation and package licenses](README.md)
