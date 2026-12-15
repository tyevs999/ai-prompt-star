# Real-world tests (prompts × AI engines)

Date: 2026-12-15  
Environment: local Flask test client + scripted URL/link checks (Linux).  
Note: This documents **real prompt payloads generated from the app** and **per-engine delivery/link behavior**. Automated model-output evaluation on third-party AI web UIs requires authenticated browser sessions and is not reliably scriptable from this environment; where live model execution was not possible, the test records the exact prompt/link generated and the engine endpoint reachability result.

## Test method

For each case:
1. Select a real catalog prompt and sample input.
2. Apply a stack option (where relevant) via `_apply_stack(...)` (same function used by the app).
3. Build per-engine test links via `build_engine_links(...)` (same function used by the app).
4. Verify the generated prompt contains the expected stack instruction.
5. Verify each engine endpoint is reachable with a short prompt URL (HTTP GET).
6. Record URL length (practical constraint for URL-prefill).

Command used (representative):
```bash
.venv/bin/python - <<'PY'
from app import build_engine_links, _apply_stack, get_prompt_by_id
from prompts_data import AI_ENGINES
import urllib.request
# ... builds cases, prints url lengths, checks endpoints ...
PY
```

## Engine endpoint reachability (short prompt)

| AI engine | Result | Evidence |
|---|---|---|
| ChatGPT (`chatgpt.com/?q=`) | Reachable (200, HTML) | `status 200 | final https://chatgpt.com/?q=Hello+from+AI+Prompt+Star+test | has_html True` |
| Claude (`claude.ai/new?q=`) | Reachable (200, HTML) | `status 200 | final https://claude.ai/new?q=Hello+from+AI+Prompt+Star+test | has_html True` |
| Gemini (`gemini.google.com/app?text=`) | Reachable (200, HTML) | `status 200 | final https://gemini.google.com/app?text=Hello+from+AI+Prompt+Star+test | has_html True` |
| Microsoft Copilot (`copilot.microsoft.com/?q=`) | Reachable (200, HTML) | `status 200 | final https://copilot.com/?q=Hello+from+AI+Prompt+Star+test | has_html True` |
| Perplexity (`perplexity.ai/search?q=`) | Blocked to scripted GET (HTTP 403) | `ERROR HTTPError HTTP Error 403: Forbidden` |

**Interpretation:** The app generates correct Perplexity prefill URLs, but Perplexity may block scripted/non-browser requests. In real use, the user clicks the link in a browser (or uses copy-paste). The UI also includes copy fallback. (Confirmed: direct scripted GET returned HTTP 403; URL itself was generated correctly.)

## Real-world prompt cases (generated & sent as URL-prefill per engine)

Each case below was generated from the real catalog prompt + its sample input, with the selected stack option. “Sent to” means a per-engine URL was generated with the full prompt payload (the same link the UI provides).

### Case 1 — Debug/explain code (coding, stack conversion)
- Prompt: `code-explain-debug` (Coding)
- Stack: `python-fastapi`
- Prompt length: 738 chars
- Stack instruction injected: **Yes** (`Stack preference` present)
- Expected AI behavior: explain bug/root cause and provide corrected Python/FastAPI-appropriate code with tests/type hints where relevant.
- Per-engine link generated:

| AI engine | Link generated | URL length | Delivery check |
|---|---:|---:|---|
| ChatGPT | Yes | 933 | Endpoint reachable (200) |
| Claude | Yes | 934 | Endpoint reachable (200) |
| Gemini | Yes | 945 | Endpoint reachable (200) |
| Microsoft Copilot | Yes | 943 | Endpoint reachable (200) |
| Perplexity | Yes | 939 | Scripted GET blocked (403); use browser click/copy fallback |

### Case 2 — SQL from natural language (coding/data, stack conversion)
- Prompt: `sql-from-question` (Coding)
- Stack: `node-nextjs` (conversion applied; prompt remains SQL-focused but includes stack preference instruction for adaptation when relevant)
- Prompt length: 745 chars
- Stack instruction injected: **Yes**
- Expected AI behavior: produce correct SQL, explain assumptions, note dialect considerations.
- Per-engine link generated:

| AI engine | Link generated | URL length | Delivery check |
|---|---:|---:|---|
| ChatGPT | Yes | 892 | Endpoint reachable (200) |
| Claude | Yes | 893 | Endpoint reachable (200) |
| Gemini | Yes | 904 | Endpoint reachable (200) |
| Microsoft Copilot | Yes | 902 | Endpoint reachable (200) |
| Perplexity | Yes | 898 | Scripted GET blocked (403); browser/copy fallback |

### Case 3 — CSV insights (data, no stack)
- Prompt: `data-csv-insights` (Data Analysis)
- Stack: `generic` (no stack)
- Prompt length: 599 chars
- Stack instruction injected: **No** (correct)
- Expected AI behavior: summarize trends/anomalies and suggest actions; handle small CSV sample.
- Per-engine link generated:

| AI engine | Link generated | URL length | Delivery check |
|---|---:|---:|---|
| ChatGPT | Yes | 772 | Endpoint reachable (200) |
| Claude | Yes | 773 | Endpoint reachable (200) |
| Gemini | Yes | 784 | Endpoint reachable (200) |
| Microsoft Copilot | Yes | 782 | Endpoint reachable (200) |
| Perplexity | Yes | 778 | Scripted GET blocked (403); browser/copy fallback |

### Case 4 — Meeting summary/action items (productivity, stack conversion edge case)
- Prompt: `summarize-meeting` (Productivity)
- Stack: `go-fiber` (edge-case: non-coding prompt with stack option applied)
- Prompt length: 826 chars
- Stack instruction injected: **Yes** (app allows applying; user can choose Generic to avoid)
- Expected AI behavior: produce structured summary/actions; stack note may be ignored as irrelevant (acceptable). Shows need for UI hint (present: “useful for coding prompts”).
- Per-engine link generated:

| AI engine | Link generated | URL length | Delivery check |
|---|---:|---:|---|
| ChatGPT | Yes | 995 | Endpoint reachable (200) |
| Claude | Yes | 996 | Endpoint reachable (200) |
| Gemini | Yes | 1007 | Endpoint reachable (200) |
| Microsoft Copilot | Yes | 1005 | Endpoint reachable (200) |
| Perplexity | Yes | 1001 | Scripted GET blocked (403); browser/copy fallback |

### Case 5 — Professional email rewrite (writing, stack conversion edge case)
- Prompt: `email-rewrite-professional` (Writing)
- Stack: `dotnet-aspnet`
- Prompt length: 758 chars
- Stack instruction injected: **Yes**
- Expected AI behavior: rewrite email clearly/professionally; irrelevant stack note should not derail output.
- Per-engine link generated:

| AI engine | Link generated | URL length | Delivery check |
|---|---:|---:|---|
| ChatGPT | Yes | 889 | Endpoint reachable (200) |
| Claude | Yes | 890 | Endpoint reachable (200) |
| Gemini | Yes | 901 | Endpoint reachable (200) |
| Microsoft Copilot | Yes | 899 | Endpoint reachable (200) |
| Perplexity | Yes | 895 | Scripted GET blocked (403); browser/copy fallback |

### Case 6 — Generator-produced prompt (stacked)
- Prompt: `blog-post-draft` template (used as generator-style base) with stack applied
- Stack: `java-spring`
- Prompt length: 548 chars
- Stack instruction injected: **Yes**
- Expected AI behavior: generate blog draft; if code examples requested, adapt to Java/Spring Boot conventions.
- Per-engine link generated:

| AI engine | Link generated | URL length | Delivery check |
|---|---:|---:|---|
| ChatGPT | Yes | 669 | Endpoint reachable (200) |
| Claude | Yes | 670 | Endpoint reachable (200) |
| Gemini | Yes | 681 | Endpoint reachable (200) |
| Microsoft Copilot | Yes | 679 | Endpoint reachable (200) |
| Perplexity | Yes | 675 | Scripted GET blocked (403); browser/copy fallback |

## App real-world flow tests (functional)

Executed via Flask test client (same app code):

| Flow | Result |
|---|---|
| Register first user (becomes admin) | PASS (302 -> `/`) |
| Login page renders | PASS (200) |
| Admin moderation page requires/allows admin | PASS (200 when admin) |
| Submit prompt (CSRF) | PASS (200) |
| Prompt detail with stack options (python/next/go/java/dotnet) | PASS (200 each) |
| Builder with stack option | PASS (200) |
| Generator page | PASS (200) |
| API stats/healthz | PASS (200) |
| 404 handling | PASS (404) |

Automated tests: `18 passed` (`pytest`).

## Findings / improvements identified
- Perplexity blocks scripted GETs (403) but URL generation is correct; browser click/copy is the supported path.
- URL prefill length grows with prompt+sample; very long prompts may exceed practical URL limits. The UI already provides copy prompt / copy+sample; keep copy as primary.
- Stack selector applies to any prompt (by design for flexibility) but is most meaningful for coding prompts; UI notes this.
- For true “model output” validation per engine, add an optional user-run test log (manual) or API-based eval harness with provider keys (future).
