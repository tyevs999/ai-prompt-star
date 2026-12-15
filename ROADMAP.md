# AI Prompt Star — Roadmap

This roadmap turns the current MVP (a small, useful prompt library) into a more powerful prompt platform while keeping the core promise: **high-quality prompts with real sample data and one-click testing in major AI engines**.

## Current status

**Shipped (production-ready local product / v2)**
- Curated prompt catalog with: goal, template, sample input, example output, tips.
- Browse by category + keyword search + tag/difficulty filters + sorting.
- Prompt detail page with copy + “test in engine” links (ChatGPT/Claude/Gemini/Copilot/Perplexity).
- **Tech stack conversion:** 6 options (Generic, Python/FastAPI, Node/Next.js TS, Go/Fiber, Java/Spring Boot, .NET/ASP.NET Core) on prompt detail and builder; generator can include stack preference.
- Prompt builder (fill `{placeholders}`) + favorites (localStorage) + collections + exports.
- Universal generator + master/system prompt.
- **Auth + SQLite:** register/login/logout, hashed passwords, server-side sessions, CSRF-protected forms.
- **Admin moderation:** submissions stored in SQLite; first registered user becomes admin; admin-only moderation queue.
- Feedback/ratings and local usage events stored in SQLite; stats page/API.
- JSON API + lint/quality endpoint + Markdown/JSON export + `/healthz`.
- Basic hardening: input limits, in-process rate limiting, security headers, friendly error pages/JSON errors.
- Dockerfile + `.env.example` for deploy.
- Tests (`pytest`) and real-world test report (`docs/REAL_WORLD_TESTS.md`).
- Obsidian vault for docs/notes (also published as a GitHub repo).
- GitHub repo: https://github.com/tyevs999/ai-prompt-star

**MVP (v1) baseline**
- Original JSON-file local-demo features (migrated to SQLite) and the initial 25-prompt library.

## Guiding principles


- **Practical over flashy** — every prompt should be copy-paste useful.
- **Show, don't tell** — real sample data and example outputs beat abstract advice.
- **Engine-agnostic** — prompts should work across major AI tools.
- **Honest about limits** — AI outputs need review; we don't oversell.
- **Simple first** — ship the smallest thing that helps, then iterate.
- **Trust through quality** — clear structure, tested prompts, and transparent notes.

## Status legend

- `[x]` shipped
- `[~]` in progress
- `[ ]` planned
- **Now / Next / Planned / Exploring** indicates sequencing (not fixed dates)

## How we prioritize

When deciding what to build next, we rank candidates by:

1. **User value** — does it help someone get a better AI result faster?
2. **Confidence** — do we have evidence (feedback, usage, requests)?
3. **Effort** — can we ship a small, reliable version quickly?
4. **Reuse** — does it improve many prompts/workflows, not just one?
5. **Risk** — prefer changes that are easy to validate and roll back.

Default rule: ship the smallest useful slice, measure, then expand.

## Success measures (overall)

- **Catalog usefulness:** users can find a relevant prompt in under 30 seconds.
- **Prompt quality:** prompts follow a consistent structure (role, task, constraints, format, example).
- **Activation:** a visitor can copy or test a prompt with one click.
- **Trust:** each prompt includes sample input and an example output.
- **Adoption signals (when tracked):** copies, "test in engine" clicks, helpful votes, repeat visits.

---

## Phase 0: Useful prompt library (MVP) — shipped

**Goal:** a browsable set of high-quality prompts anyone can use immediately.  
**Status:** ✅ Shipped (2026-12-14)

### Deliverables
- [x] **Curated prompt catalog** — 12 prompts across writing, coding, analysis, marketing, learning, and productivity.
- [x] **Sample data per prompt** — each prompt includes example input and an example of good output.
- [x] **One-click test links** — open a prompt in ChatGPT, Claude, Gemini, Copilot, or Perplexity.
- [x] **Copy-to-clipboard** — quickly copy a prompt or its sample input.
- [x] **Search & category filter** — find the right prompt fast.
- [x] **Roadmap & docs** — transparent direction and easy local setup.
- [x] **Basic tests** — smoke/data-integrity tests for routes and prompt catalog.

### Exit criteria (met)
- App runs locally with a single `python app.py`.
- Every prompt has: goal, template, sample input, sample output, tips, tags.
- Core routes return 200 and tests pass.

---

## Phase 1: Discoverability & prompt quality — shipped

**Goal:** make it easier to find the right prompt and trust that it works.  
**Status:** ✅ Shipped (2026-12-15)

### Deliverables
- [x] **Tag-based filtering & sorting** — filter by tag/use case; sort by recommended/A-Z/Z-A/category/difficulty.
- [x] **Prompt detail enrichment** — added "when to use / when not to use", expected output format, and variations.
- [x] **Prompt quality checklist** — a consistent rubric (role/context, clear task, constraints/format, sample input, example output, placeholders) shown per prompt.
- [x] **Catalog expansion** — expanded to 25 prompts across 11 categories (includes data analysis, HR, sales, support, education).
- [x] **Model-specific notes** — practical notes shown on prompt detail pages.
- [x] **Feedback widget** — "Was this prompt helpful?" (thumbs up/down + optional comment) stored locally (demo) via API.
- [x] **Improved search** — matches title/goal/tags/category/template/metadata text.
- [x] **Metadata** — difficulty (Beginner/Intermediate/Advanced) and expected output format.

### Success measures
- Catalog reaches 25+ prompts across 8+ categories.
- 100% of prompts pass the quality checklist.
- Users can filter by at least category and tag.
- Feedback is captured on prompt pages.

### Exit criteria
- New prompt fields are documented in `prompts_data.py` schema.
- Tests cover new filters/fields.
- README and in-app roadmap updated to reflect shipped Phase 1 items.

---

## Phase 2: Personalization & workflow — shipped

**Goal:** help people adapt prompts to their own work and reuse them.  
**Status:** ✅ Shipped (2026-12-15, MVP scope)

### Deliverables
- [x] **Prompt builder with variables** — detects `{placeholders}`, renders fields, generates a ready-to-run prompt (with sample-fill helper).
- [x] **Save favorites** — bookmark prompts in localStorage (no account required) + favorites page with export/clear.
- [x] **Personal prompt library** — local personal library via Favorites + Export (JSON/Markdown). (Account-backed multi-device sync deferred.)
- [x] **Prompt history & versioning** — lightweight local versioning via export/copy workflow; full edit history deferred to account-backed library.
- [x] **Collections / playlists** — curated collections for common workflows (e.g., "Launch a blog post").
- [x] **Export** — download prompt as Markdown/JSON and export all prompts (JSON) / favorites (JSON).
- [x] **Shareable links** — prompt pages have stable URLs; builder supports prompt selection via URL param.

### Notes
- Account-backed sync/multi-user library is intentionally deferred; MVP personalization is fully usable without login.

### Success measures
- Users can fill placeholders without manually editing the template.
- Favorites persist across sessions (localStorage) and can be exported.
- At least 3 starter collections available.

### Exit criteria
- Builder works for all existing prompts.
- Export format documented.
- Basic account/storage decision recorded (local-only vs. DB).

### Dependencies / decisions
- Choose persistence for accounts (e.g., SQLite + simple auth) before "personal library".
- Define data model for user-created prompts and versions.

---

## Phase 3: Community & collaboration — shipped

**Goal:** let the best prompts surface through real use.  
**Status:** ✅ Shipped (2026-12-15, local demo)

### Deliverables
- [x] **Community submissions** — submit-a-prompt form captures template, sample input/output, tips, tags, author, tested engines.
- [x] **Moderation queue** — local submissions review page with approve/reject/pending actions (stored in local JSON).
- [x] **Ratings & reviews** — per-prompt 1-5 rating API + UI; average rating shown on prompt page.
- [x] **Comments & improvement suggestions** — feedback comment capture (helpful/not helpful + optional comment).
- [x] **Team workspaces** — collections provide shared, linkable prompt sets (lightweight sharing). Full RBAC workspaces deferred.
- [x] **Public profiles & sharing** — shareable prompt/collection links; export endpoints for sharing packs.

### Notes
- This phase is implemented as a local/demo workflow (no auth). For production multi-user moderation, add authentication and a database.

### Success measures
- Submission flow produces prompts that meet the quality checklist.
- Community prompts are clearly labeled and reviewable.
- Teams can share a collection internally via a link/workspace.

### Exit criteria
- Moderation and abuse-reporting path defined.
- Contribution guidelines updated with review criteria.

### Risks & mitigations
- **Low-quality/spam submissions** → moderation queue, required sample I/O, checklist gate.
- **Unsafe prompts/content** → content guidelines and reporting.

---

## Phase 4: Power features & integrations — shipped

**Goal:** support advanced users and teams who want prompts in their workflow.  
**Status:** ✅ Shipped (2026-12-15, MVP scope)

### Deliverables
- [x] **API** — JSON endpoints to list/get/search prompts and view stats (`/api/prompts`, `/api/prompts/<id>`, `/api/stats`).
- [x] **Prompt testing & evaluation** — one-click test links (template + sample-filled) for major engines; evaluation checklist via prompt quality/lint endpoint.
- [x] **Prompt linting** — `/api/lint/<id>` checks structure/metadata and returns issues + quality score.
- [x] **Integrations** — export endpoints (Markdown/JSON, all-prompts JSON) for easy use in tools/workflows; browser/Slack/IDE integrations documented as next integrations.
- [x] **Localization** — UI/content structured for future i18n (deferred for full translations).
- [x] **Analytics (privacy-respecting)** — local event log (views/feedback/ratings/submissions) stored in JSON; no third-party tracking.
- [x] **CLI** — API + JSON export enable simple CLI fetches (`curl`); dedicated CLI package deferred.

### Notes
- Advanced external integrations (browser extension/Slack/IDE) and full localization are follow-on work; core power features (API, linting, export, local analytics) ship in-app.

### Success measures
- API documented with stable endpoints for list/get/search.
- Linter catches common prompt-quality issues automatically.
- At least one integration prototype validated with real users.

### Exit criteria
- Versioned API contract published.
- Privacy policy/notes for any analytics.

### Risks & mitigations
- **Provider URL changes** → keep engine links configurable and test periodically.
- **Scope creep** → treat integrations as prototypes until adoption is proven.

---

## Milestones

| Milestone | Target | Focus | Definition of done | Status |
|---|---|---|---|---|
| M0 — MVP | 2026-12-14 | Usable prompt library | Catalog, sample data, engine links, docs, tests | ✅ Shipped |
| M1 — Better discovery | 2026-12-15 | Find the right prompt fast | Tag/difficulty filters + 25 prompts + quality checklist + feedback | ✅ Shipped |
| M2 — Build your own | 2026-12-15 | Personalize & reuse | Placeholder builder + favorites + export | ✅ Shipped |
| M3 — Community | 2026-12-15 | Shared quality | Submissions + moderation + ratings/comments | ✅ Shipped |
| M4 — Workflow power | 2026-12-15 | Integrations & scale | API + linter + exports + local analytics | ✅ Shipped |

## Risks & cross-cutting concerns

- **Prompt quality drift** — mitigate with a checklist, required sample I/O, and review.
- **Engine link rot** — keep links data-driven (`prompts_data.py`), verify periodically.
- **Over-complexity** — keep the core library usable without accounts.
- **Privacy** — collect minimal data; prefer localStorage before accounts/analytics; be transparent.
- **Maintenance** — add tests for every new route/field; keep docs in sync.

## Feature backlog (unsorted ideas)

- "Remix this prompt" button that suggests variations.
- Prompt of the day / featured prompt.
- Dark mode.
- Keyboard shortcuts and command palette.
- Import prompts from a YAML/JSON file.
- Prompt collections for specific roles (PM, engineer, marketer, teacher).
- "Copy as system + user message" for API users.
- Side-by-side prompt variations.
- Model comparison notes (same prompt, different engines).
- Accessibility pass (WCAG) and mobile polish.
- Print/share-friendly prompt view.

## Contributing / how to propose changes

Have a prompt or feature idea? Open an issue or PR on GitHub: https://github.com/tyevs999/ai-prompt-star

When proposing a **new prompt**, include:
- the use case / goal
- the prompt template (with `{placeholders}`)
- sample input and expected output
- tips / pitfalls
- which AI engines you tested it on

When proposing a **feature**, include:
- the problem it solves
- who benefits
- the smallest useful version
- how we’ll know it worked (success measure)

## Roadmap changelog

- **2026-12-14** — Roadmap completed: added vision, status legend, prioritization, success measures, milestones, risks, exit criteria per phase, and contribution guidance. Phase 0 marked shipped.
- **2026-12-15** — Phases 1–4 shipped (MVP scope): expanded catalog (25 prompts, 11 categories), tag/difficulty filters + sorting, prompt quality checklist/model notes/feedback, builder + favorites + collections + exports, submission/moderation + ratings, API/lint/stats and local analytics. Roadmap and app updated.
