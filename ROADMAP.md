# AI Prompt Star — Roadmap

> Last updated: 2026-12-14  
> Status: **Active** — Phase 0 (MVP) shipped; Phase 1 next.

A practical plan for turning AI Prompt Star into a go-to tool for getting better results from AI. This roadmap is organized into phases so we can ship value early, learn from real use, and keep the product simple.

## Vision

Help people get consistently better results from AI by giving them **ready-to-use prompts, real sample data, and a fast way to test**—without requiring prompt-engineering expertise.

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

## Phase 1: Discoverability & prompt quality — next

**Goal:** make it easier to find the right prompt and trust that it works.  
**Status:** Next

### Deliverables
- [ ] **Tag-based filtering & sorting** — filter by tag/use case; sort by newest/popular/recommended.
- [ ] **Prompt detail enrichment** — add "when to use / when not to use", expected inputs, and variations.
- [ ] **Prompt quality checklist** — a consistent rubric (clear role, task, constraints, format, examples) applied to every prompt.
- [ ] **Catalog expansion** — add prompts for data analysis, HR, sales, support, and education (target: 25+ total).
- [ ] **Model-specific notes** — practical tips for how a prompt behaves in different engines (where relevant).
- [ ] **Feedback widget** — "Was this prompt helpful?" (thumbs up/down + optional comment) stored locally first.
- [ ] **Improved search** — match placeholders/keywords and rank better results.
- [ ] **Metadata** — difficulty (beginner/intermediate/advanced) and estimated time to use.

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

## Phase 2: Personalization & workflow — planned

**Goal:** help people adapt prompts to their own work and reuse them.

### Deliverables
- [ ] **Prompt builder with variables** — detect `{placeholders}`, render a form, generate a ready-to-run prompt.
- [ ] **Save favorites** — bookmark prompts (localStorage MVP, no account required).
- [ ] **Personal prompt library** — user accounts to save, edit, and organize custom prompts.
- [ ] **Prompt history & versioning** — track edits and compare versions.
- [ ] **Collections / playlists** — grouped prompts for a workflow (e.g., "Launch a blog post").
- [ ] **Export** — copy/download as Markdown or JSON; "copy as system + user message".
- [ ] **Shareable links** — URL that preserves filled-in variables (opt-in).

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

## Phase 3: Community & collaboration — planned

**Goal:** let the best prompts surface through real use.

### Deliverables
- [ ] **Community submissions** — submit a prompt with sample input/output for review.
- [ ] **Moderation queue** — review/approve flow to keep quality high.
- [ ] **Ratings & reviews** — surface what actually works.
- [ ] **Comments & improvement suggestions** — iterate on prompts in the open.
- [ ] **Team workspaces** — shared prompt libraries for teams with roles/permissions.
- [ ] **Public profiles & sharing** — share a prompt or collection via link.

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

## Phase 4: Power features & integrations — exploring

**Goal:** support advanced users and teams who want prompts in their workflow.

### Deliverables
- [ ] **API** — read/search prompts programmatically; export packs.
- [ ] **Prompt testing & evaluation** — run a prompt against sample cases and compare outputs (A/B notes).
- [ ] **Prompt linting** — automated checks for missing context, unclear output format, or risky instructions.
- [ ] **Integrations** — browser extension, Slack/Teams command, IDE snippet export.
- [ ] **Localization** — prompts and UI in multiple languages.
- [ ] **Analytics (privacy-respecting)** — see which prompts are used and where users get stuck.
- [ ] **CLI** — pull prompts into a local workflow.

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

## Milestones (suggested sequence)

| Milestone | Target | Focus | Definition of done |
|---|---|---|---|
| M0 — MVP | 2026-12-14 | Usable prompt library | Shipped: catalog, sample data, engine links, docs, tests |
| M1 — Better discovery | Next | Find the right prompt fast | Tag filter + 25 prompts + quality checklist + feedback |
| M2 — Build your own | After M1 | Personalize & reuse | Placeholder builder + favorites + export |
| M3 — Community | After M2 | Shared quality | Submissions + moderation + ratings |
| M4 — Workflow power | After M3 | Integrations & scale | API + linter + one integration prototype |

*Dates are intentionally relative; we prioritize validated value over a fixed calendar.*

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
