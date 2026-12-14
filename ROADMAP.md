# AI Prompt Star — Roadmap

A practical plan for turning this prompt library into a go-to tool for getting better results from AI. Organized into phases so we can ship value early and often.

## Guiding principles

- **Practical over flashy** — every prompt should be copy-paste useful.
- **Show, don't tell** — real sample data and example outputs beat abstract advice.
- **Engine-agnostic** — prompts should work across major AI tools.
- **Honest about limits** — AI outputs need review; we don't oversell.
- **Simple first** — ship the smallest thing that helps, then iterate.

---

## Phase 0: Useful prompt library (MVP) — shipped

The foundation: a browsable set of high-quality prompts anyone can use immediately.

- [x] **Curated prompt catalog** — prompts across writing, coding, analysis, marketing, learning, and productivity.
- [x] **Sample data per prompt** — each prompt includes example input and an example of good output.
- [x] **One-click test links** — open a prompt in ChatGPT, Claude, Gemini, Copilot, or Perplexity.
- [x] **Copy-to-clipboard** — quickly copy a prompt or its sample input.
- [x] **Search & category filter** — find the right prompt fast.
- [x] **Roadmap & docs** — transparent direction and easy local setup.

## Phase 1: Discoverability & prompt quality

Make it easier to find the right prompt and trust that it works.

- [ ] **Tag-based filtering & sorting** — filter by tag, use case, or difficulty.
- [ ] **Prompt detail enrichment** — add "when to use / when not to use", expected inputs, and variations.
- [ ] **Prompt quality checklist** — a consistent rubric (clear role, task, constraints, format, examples).
- [ ] **More prompts** — grow the catalog (data analysis, HR, sales, support, education).
- [ ] **Model-specific notes** — tips for how a prompt behaves in different engines.
- [ ] **Feedback widget** — "Was this prompt helpful?" to guide improvements.

## Phase 2: Personalization & workflow

Help people adapt prompts to their own work and reuse them.

- [ ] **Prompt builder with variables** — fill in `{placeholders}` via a form and generate a ready-to-run prompt.
- [ ] **Save favorites** — bookmark prompts (local storage first, then accounts).
- [ ] **Personal prompt library** — user accounts to save, edit, and organize custom prompts.
- [ ] **Prompt history & versioning** — track edits and compare versions.
- [ ] **Collections / playlists** — grouped prompts for a workflow (e.g., "Launch a blog post").
- [ ] **Export** — copy as Markdown/JSON, or download a prompt pack.

## Phase 3: Community & collaboration

Let the best prompts surface through real use.

- [ ] **Community submissions** — submit a prompt with sample input/output for review.
- [ ] **Ratings & reviews** — surface what actually works.
- [ ] **Comments & improvement suggestions** — iterate on prompts in the open.
- [ ] **Team workspaces** — shared prompt libraries for teams with roles/permissions.
- [ ] **Public profiles & sharing** — share a prompt or collection via link.

## Phase 4: Power features & integrations

For advanced users and teams who want prompts in their workflow.

- [ ] **API** — read/search prompts programmatically; export packs.
- [ ] **Prompt testing & evaluation** — run a prompt against sample cases and compare outputs (A/B notes).
- [ ] **Prompt linting** — automated checks for missing context, unclear output format, or risky instructions.
- [ ] **Integrations** — browser extension, Slack/Teams command, IDE snippet export.
- [ ] **Localization** — prompts and UI in multiple languages.
- [ ] **Analytics (privacy-respecting)** — see which prompts are used and where users get stuck.

---

## Feature backlog (unsorted ideas)

- "Remix this prompt" button that suggests variations.
- Difficulty labels (beginner / intermediate / advanced).
- Estimated time-to-fill and time-to-run.
- Prompt of the day.
- Dark mode.
- Keyboard shortcuts and command palette.
- Import prompts from a YAML/JSON file.
- CLI tool for pulling prompts into a local workflow.
- "Copy as system + user message" for API users.

## Contributing

Have a prompt or feature idea? Open an issue or PR on GitHub describing:
- the use case
- the prompt template
- sample input and expected output
- which AI engines you tested it on
