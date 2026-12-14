# AI Prompt Star

A small Flask app for discovering **ready-to-use AI prompt templates** with sample data and one-click links to major AI engines.

## What it includes

- Curated prompt examples across common use cases (writing, coding, analysis, marketing, learning, product).
- Each prompt includes:
  - a clear goal
  - a copy-ready prompt template
  - sample input data
  - an example of what good output looks like
  - tips for customizing the prompt
- "Test this prompt" links that open the prompt in popular AI engines (ChatGPT, Claude, Gemini, Microsoft Copilot, Perplexity).
- A built-in roadmap page describing planned features.

## Quick start

```bash
cd ai-prompt-star
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000.

## Run tests

```bash
pytest
```

## Project structure

```
ai-prompt-star/
├── app.py              # Flask app and routes
├── prompts_data.py     # Prompt catalog (examples + sample data)
├── templates/          # Jinja2 templates
├── static/             # CSS
├── tests/              # Basic tests
├── ROADMAP.md          # Product roadmap
└── requirements.txt
```

## Feature ideas (summary)

See [ROADMAP.md](ROADMAP.md) for the full roadmap. Highlights:

- Prompt search, filtering, and tags
- User accounts and saved prompt collections
- Custom prompt builder with variables/placeholders
- Prompt versioning and A/B testing notes
- Community submissions and ratings
- API for exporting prompts
- Team workspaces and sharing

## License

MIT (add a LICENSE file if you plan to distribute).
