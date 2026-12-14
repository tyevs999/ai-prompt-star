from __future__ import annotations

from dataclasses import dataclass, field
from typing import List
from urllib.parse import quote_plus


@dataclass(frozen=True)
class Prompt:
    id: str
    title: str
    category: str
    goal: str
    prompt_template: str
    sample_input: str
    sample_output: str
    tips: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)


CATEGORIES = [
    "Writing",
    "Coding",
    "Analysis",
    "Marketing",
    "Learning",
    "Productivity",
]


PROMPTS: List[Prompt] = [
    Prompt(
        id="blog-post-draft",
        title="Blog Post Draft from Notes",
        category="Writing",
        goal="Turn rough notes into a structured, publish-ready blog post draft.",
        prompt_template=(
            "You are an expert content writer.\n\n"
            "Write a blog post based on the notes below.\n\n"
            "Requirements:\n"
            "- Audience: {audience}\n"
            "- Tone: {tone}\n"
            "- Length: {length}\n"
            "- Include: a catchy title, an intro, 3-5 section headings, a short conclusion, and a call to action.\n"
            "- Keep it clear and practical.\n\n"
            "Notes:\n"
            "{notes}\n"
        ),
        sample_input=(
            "audience: small business owners\n"
            "tone: friendly, practical\n"
            "length: ~800 words\n"
            "notes:\n"
            "- many owners struggle to post consistently on social media\n"
            "- batching content saves time\n"
            "- start with 3 content pillars (educate, behind-the-scenes, social proof)\n"
            "- use a simple weekly schedule (plan Monday, create Tuesday, schedule Wednesday)\n"
            "- repurpose one idea into multiple formats"
        ),
        sample_output=(
            "Title: How to Post Consistently on Social Media (Without Burning Out)\n\n"
            "Intro: If you run a small business, social media can feel like a full-time job...\n\n"
            "## 1. Pick 3 Content Pillars\n... (educate, behind-the-scenes, social proof) ...\n\n"
            "## 2. Batch Your Content in One Sitting\n... \n\n"
            "## 3. Use a Simple Weekly Schedule\n... \n\n"
            "Conclusion: Consistency doesn't require more hours—just a simple system.\n"
            "CTA: Pick your three pillars today and schedule your first batch."
        ),
        tips=[
            "Replace the placeholders in {braces} with your own details.",
            "Ask for 3 alternative titles if you want more options.",
            "Follow up with: 'Make it 20% shorter and add a concrete example.'",
        ],
        tags=["blog", "content", "writing"],
    ),
    Prompt(
        id="email-rewrite-professional",
        title="Rewrite an Email to be Clear & Professional",
        category="Writing",
        goal="Improve an email's clarity, tone, and structure without changing the meaning.",
        prompt_template=(
            "Rewrite the email below to be {tone} and professional.\n\n"
            "Constraints:\n"
            "- Keep the original meaning and all key details.\n"
            "- Make it concise and easy to scan.\n"
            "- Use a clear subject line.\n"
            "- End with a specific call to action.\n\n"
            "Email:\n"
            "\"\"\"\n"
            "{email_text}\n"
            "\"\"\""
        ),
        sample_input=(
            "tone: polite but direct\n"
            "email_text:\n"
            "hey, just checking in about the report. i thought it was gonna be done last week but i didnt see it. "
            "can you send it? also we need to fix the numbers in the second section because they look off. thanks"
        ),
        sample_output=(
            "Subject: Check-in on the Report and Needed Revisions\n\n"
            "Hi [Name],\n\n"
            "I wanted to follow up on the report we expected last week. Could you please share the latest version?\n\n"
            "When you send it, please also review the numbers in Section 2—they appear to be off.\n\n"
            "Could you confirm when you'll be able to send the updated report?\n\n"
            "Best regards,\n[Your Name]"
        ),
        tips=[
            "Specify the relationship (client, manager, peer) for better tone matching.",
            "Ask for a shorter or more formal variant if needed.",
        ],
        tags=["email", "communication", "tone"],
    ),
    Prompt(
        id="code-explain-debug",
        title="Explain & Debug a Code Snippet",
        category="Coding",
        goal="Understand what code does, why it fails, and how to fix it.",
        prompt_template=(
            "You are a senior {language} developer.\n\n"
            "1. Explain what the following code does (briefly).\n"
            "2. Identify the bug(s) or issues.\n"
            "3. Provide a corrected version of the code.\n"
            "4. Explain the fix and suggest one small improvement.\n\n"
            "Code:\n"
            "```{language}\n"
            "{code}\n"
            "```\n\n"
            "Error / context (if any):\n"
            "{context}\n"
        ),
        sample_input=(
            "language: python\n"
            "code:\n"
            "def average(nums):\n"
            "    total = 0\n"
            "    for n in nums:\n"
            "        total += n\n"
            "    return total / len(nums)\n\n"
            "print(average([]))\n"
            "context: I get ZeroDivisionError when the list is empty."
        ),
        sample_output=(
            "1. The function sums numbers in a list and returns the mean.\n"
            "2. Bug: dividing by len(nums) fails when nums is empty (ZeroDivisionError).\n"
            "3. Fixed code: return 0 (or None) when the list is empty...\n"
            "4. Fix: guard against empty input. Improvement: add type hints and a docstring."
        ),
        tips=[
            "Include the exact error message and expected behavior for best results.",
            "Ask for unit tests to prevent regressions.",
        ],
        tags=["debugging", "code", "python"],
    ),
    Prompt(
        id="sql-from-question",
        title="Natural Language to SQL Query",
        category="Coding",
        goal="Generate a correct SQL query from a plain-English question.",
        prompt_template=(
            "You are a data analyst. Given the database schema and a question, write a SQL query.\n\n"
            "Rules:\n"
            "- Use only the tables/columns in the schema.\n"
            "- Prefer readable SQL with CTEs if helpful.\n"
            "- Add a brief explanation of the query.\n"
            "- If the question is ambiguous, state the assumption you made.\n\n"
            "Schema:\n"
            "{schema}\n\n"
            "Question:\n"
            "{question}\n"
        ),
        sample_input=(
            "schema:\n"
            "orders(id, customer_id, total_amount, created_at)\n"
            "customers(id, name, country)\n\n"
            "question: What are the top 5 customers by total spend in 2026?"
        ),
        sample_output=(
            "SELECT c.id, c.name, SUM(o.total_amount) AS total_spend\n"
            "FROM customers c\n"
            "JOIN orders o ON o.customer_id = c.id\n"
            "WHERE o.created_at >= '2026-01-01' AND o.created_at < '2027-01-01'\n"
            "GROUP BY c.id, c.name\n"
            "ORDER BY total_spend DESC\n"
            "LIMIT 5;\n\n"
            "Explanation: joins orders to customers, filters to 2026, aggregates spend per customer..."
        ),
        tips=[
            "Mention your SQL dialect (PostgreSQL, MySQL, SQLite) for syntax accuracy.",
            "Ask the model to suggest indexes if performance matters.",
        ],
        tags=["sql", "data", "analytics"],
    ),
    Prompt(
        id="summarize-meeting",
        title="Meeting Notes Summarizer",
        category="Analysis",
        goal="Turn raw meeting notes into a clean summary with decisions and action items.",
        prompt_template=(
            "Summarize the meeting notes below.\n\n"
            "Output format:\n"
            "## Summary (3-5 bullets)\n"
            "## Decisions\n"
            "## Action Items (owner, task, due date if mentioned)\n"
            "## Open Questions\n\n"
            "Be factual. Do not invent details. If something is missing, write \"Not specified\".\n\n"
            "Meeting notes:\n"
            "\"\"\"\n"
            "{notes}\n"
            "\"\"\""
        ),
        sample_input=(
            "notes:\n"
            "Product sync - May 12. Attendees: Ana, Ben, Cara.\n"
            "Discussed launch date for Prompt Star MVP. Agreed to target June 3.\n"
            "Ben will finish the prompt catalog by May 20. Cara to set up analytics, no date given.\n"
            "Open question: do we need user accounts for MVP? Ana will check with 3 users this week."
        ),
        sample_output=(
            "## Summary\n- Team aligned on MVP launch target (June 3)...\n\n"
            "## Decisions\n- Target MVP launch date: June 3.\n\n"
            "## Action Items\n- Ben — Finish prompt catalog — Due: May 20\n- Cara — Set up analytics — Due: Not specified\n- Ana — Interview 3 users about accounts need — Due: This week\n\n"
            "## Open Questions\n- Do we need user accounts for the MVP?"
        ),
        tips=[
            "Paste raw transcript text — the model can handle messy notes.",
            "Ask for a version formatted for Slack or email.",
        ],
        tags=["meeting", "summary", "productivity"],
    ),
    Prompt(
        id="feedback-themes",
        title="Extract Themes from Customer Feedback",
        category="Analysis",
        goal="Group qualitative feedback into themes with evidence and priorities.",
        prompt_template=(
            "You are a UX researcher. Analyze the customer feedback below.\n\n"
            "Produce:\n"
            "1. Top 5 themes (name, short description, # of mentions, priority High/Med/Low)\n"
            "2. 2-3 representative quotes per theme (paraphrase if needed)\n"
            "3. Recommended next actions (3 bullets)\n\n"
            "Feedback:\n"
            "{feedback}\n"
        ),
        sample_input=(
            "feedback:\n"
            "- \"I love the prompts but I can't find the one I need. Search would help.\"\n"
            "- \"Great examples, but I want to save my favorites.\"\n"
            "- \"The copy button is nice. Wish there was a dark mode.\"\n"
            "- \"Hard to browse on my phone.\"\n"
            "- \"I want to filter by category and by tool (ChatGPT vs Claude).\"\n"
            "- \"Please add a way to bookmark prompts.\""
        ),
        sample_output=(
            "1. Theme: Discoverability (mentions: 2, priority: High) — users struggle to find prompts...\n"
            "2. Theme: Saving/Favorites (mentions: 2, priority: High)...\n"
            "3. Theme: Mobile experience (mentions: 1, priority: Med)...\n"
            "... Recommended next actions: add search + filters, add favorites, improve mobile layout."
        ),
        tips=[
            "Provide 20+ feedback items for more reliable themes.",
            "Ask for a CSV-ready table if you want to import into a spreadsheet.",
        ],
        tags=["research", "feedback", "ux"],
    ),
    Prompt(
        id="marketing-angles",
        title="Product Marketing Angles & Headlines",
        category="Marketing",
        goal="Generate positioning angles and headline options for a product.",
        prompt_template=(
            "You are a senior product marketer.\n\n"
            "Create marketing copy for the product below.\n\n"
            "Deliver:\n"
            "- 3 positioning angles (name + 1-sentence pitch)\n"
            "- 5 headline options per angle (15 total)\n"
            "- 1 short homepage hero section (headline, subhead, CTA)\n\n"
            "Product:\n"
            "{product_description}\n\n"
            "Target audience: {audience}\n"
            "Primary benefit: {benefit}\n"
            "Tone: {tone}\n"
        ),
        sample_input=(
            "product_description: AI Prompt Star is a library of ready-to-use AI prompts with sample data and one-click links to test them in ChatGPT, Claude, Gemini, and more.\n"
            "audience: professionals who use AI occasionally but don't know how to prompt well\n"
            "benefit: get better AI results faster without learning prompt engineering\n"
            "tone: confident, friendly, clear"
        ),
        sample_output=(
            "Angle 1: 'Better results, zero guesswork' — pitch...\n"
            "Headlines: 1) Stop Guessing. Start Getting Great AI Answers. 2) ...\n"
            "...\n"
            "Hero: Headline: 'Great AI results start with a great prompt.' Subhead: ... CTA: 'Browse prompts'"
        ),
        tips=[
            "Ask for variants tailored to a specific channel (LinkedIn, landing page, ads).",
            "Request a version that avoids hypey words if your brand is conservative.",
        ],
        tags=["marketing", "copywriting", "positioning"],
    ),
    Prompt(
        id="landing-page-outline",
        title="Landing Page Outline",
        category="Marketing",
        goal="Draft a conversion-focused landing page structure and copy.",
        prompt_template=(
            "Create a landing page outline for the product below.\n\n"
            "Include sections:\n"
            "- Hero (headline, subhead, primary CTA, secondary CTA)\n"
            "- Problem\n"
            "- Solution / How it works (3 steps)\n"
            "- Key benefits (3-5)\n"
            "- Social proof (suggest what to collect)\n"
            "- FAQ (5 questions)\n"
            "- Final CTA\n\n"
            "Product: {product}\n"
            "Audience: {audience}\n"
            "Main objection to address: {objection}\n"
        ),
        sample_input=(
            "product: AI Prompt Star — a curated prompt library with sample data and test links\n"
            "audience: marketers and small business owners\n"
            "objection: \"I can just write my own prompts\""
        ),
        sample_output=(
            "Hero: 'Write better prompts in seconds' ...\n"
            "Problem: Blank-page prompting wastes time...\n"
            "Solution: 1) Pick a prompt 2) Fill in your details 3) Test in your favorite AI...\n"
            "FAQ includes: 'How is this different from just asking ChatGPT?'..."
        ),
        tips=[
            "Follow up by asking for full draft copy for one section at a time.",
            "Provide real testimonials to replace placeholder social proof.",
        ],
        tags=["landing-page", "copy", "conversion"],
    ),
    Prompt(
        id="explain-like-im-five",
        title="Explain a Concept at the Right Level",
        category="Learning",
        goal="Learn a complex topic with a clear explanation tailored to your level.",
        prompt_template=(
            "Explain {topic} to me.\n\n"
            "My level: {level} (e.g., beginner / intermediate / expert).\n"
            "Goal: {goal}.\n\n"
            "Please:\n"
            "- Start with a simple explanation and an analogy.\n"
            "- Then give a more precise explanation.\n"
            "- Give 2 real-world examples.\n"
            "- Give 3 common misconceptions.\n"
            "- End with 3 questions to check my understanding."
        ),
        sample_input=(
            "topic: vector databases\n"
            "level: beginner developer\n"
            "goal: understand when to use one in a RAG app"
        ),
        sample_output=(
            "Simple explanation: A vector database stores 'meaning fingerprints' of text so you can find similar items...\n"
            "Analogy: like a librarian who finds books by theme, not just exact title...\n"
            "Examples: semantic search over docs, product recommendations...\n"
            "Misconceptions: 'It replaces SQL' (no), ...\n"
            "Check questions: 1) When would keyword search be enough? ..."
        ),
        tips=[
            "Ask for a follow-up plan: 'Give me a 3-day learning plan with exercises.'",
            "Specify your domain so examples are relevant.",
        ],
        tags=["learning", "explainer", "study"],
    ),
    Prompt(
        id="study-plan",
        title="Personalized Study Plan",
        category="Learning",
        goal="Create a realistic study plan based on time, level, and goals.",
        prompt_template=(
            "Create a personalized study plan for learning {subject}.\n\n"
            "My current level: {level}\n"
            "My goal: {goal}\n"
            "Time available: {time_available}\n"
            "Deadline: {deadline}\n"
            "Preferred learning style: {style}\n\n"
            "Output:\n"
            "- Week-by-week plan\n"
            "- Specific resources/types of practice (no fake links)\n"
            "- Milestones and a small project\n"
            "- How to measure progress"
        ),
        sample_input=(
            "subject: practical prompt engineering for work\n"
            "level: beginner\n"
            "goal: write reliable prompts for writing and analysis tasks\n"
            "time_available: 4 hours per week\n"
            "deadline: 4 weeks\n"
            "style: hands-on, examples first"
        ),
        sample_output=(
            "Week 1: Prompt basics (role, task, constraints, examples)... practice: rewrite 5 prompts...\n"
            "Week 2: Iteration & evaluation...\n"
            "Milestone project: build a personal prompt library of 10 prompts...\n"
            "Progress: track time saved and output quality with a simple rubric."
        ),
        tips=[
            "Be honest about your time — a realistic plan beats an ambitious one.",
            "Ask to adjust the plan after week 1 based on what was hard.",
        ],
        tags=["study", "planning", "skills"],
    ),
    Prompt(
        id="weekly-plan",
        title="Weekly Plan from a Brain Dump",
        category="Productivity",
        goal="Turn a messy task list into a realistic prioritized weekly plan.",
        prompt_template=(
            "You are a productivity coach. Turn my brain dump into a realistic weekly plan.\n\n"
            "Constraints:\n"
            "- I have {hours_per_day} hours per day for focused work.\n"
            "- My top priority this week is: {priority}.\n"
            "- I want to avoid overloading any single day.\n\n"
            "Output:\n"
            "1. Top 3 outcomes for the week\n"
            "2. A day-by-day plan (Mon-Fri) with time blocks\n"
            "3. What to delegate / defer / drop\n"
            "4. One risk and a mitigation\n\n"
            "Brain dump:\n"
            "{brain_dump}\n"
        ),
        sample_input=(
            "hours_per_day: 5\n"
            "priority: ship the MVP landing page\n"
            "brain_dump:\n"
            "- finish prompt catalog (12 prompts)\n"
            "- write README\n"
            "- set up analytics\n"
            "- reply to 30 emails\n"
            "- fix mobile CSS bug\n"
            "- draft launch tweet\n"
            "- dentist appointment Wed 2pm\n"
            "- review PR from Sam"
        ),
        sample_output=(
            "Top 3 outcomes: 1) MVP landing page live 2) catalog complete 3) launch comms drafted...\n"
            "Mon: 9:00-11:30 finish catalog ...\n"
            "Defer: analytics (next week) ...\n"
            "Risk: email overload; mitigation: batch replies 30 min/day."
        ),
        tips=[
            "Include fixed appointments so the plan is realistic.",
            "Ask for a version that fits your energy (hard tasks in the morning).",
        ],
        tags=["planning", "productivity", "prioritization"],
    ),
    Prompt(
        id="decision-matrix",
        title="Decision Matrix for a Tough Choice",
        category="Productivity",
        goal="Compare options against clear criteria to make a confident decision.",
        prompt_template=(
            "Help me make a decision using a weighted decision matrix.\n\n"
            "Decision: {decision}\n"
            "Options: {options}\n"
            "Criteria (with weights 1-5): {criteria}\n"
            "Context/constraints: {context}\n\n"
            "Output:\n"
            "- A table scoring each option against each criterion (1-5)\n"
            "- Weighted totals\n"
            "- A recommendation with reasoning\n"
            "- 2 risks / assumptions to validate"
        ),
        sample_input=(
            "decision: Which AI engine link to feature as the default on Prompt Star?\n"
            "options: ChatGPT, Claude, Gemini\n"
            "criteria: ease of use (5), prompt quality (5), free access (4), shareability (3)\n"
            "context: audience is non-technical professionals; we want the lowest-friction first test"
        ),
        sample_output=(
            "Table: ... weighted totals ...\n"
            "Recommendation: Feature ChatGPT as default for lowest friction, but show Claude/Gemini equally.\n"
            "Risks: free-tier limits vary; user preference differs by region."
        ),
        tips=[
            "Adjust weights to reflect what actually matters to you.",
            "Ask the model to challenge your criteria for blind spots.",
        ],
        tags=["decision", "analysis", "framework"],
    ),
]


def get_all_prompts() -> List[Prompt]:
    return list(PROMPTS)


def get_prompt_by_id(prompt_id: str) -> Prompt | None:
    for p in PROMPTS:
        if p.id == prompt_id:
            return p
    return None


def get_categories() -> List[str]:
    return list(CATEGORIES)


AI_ENGINES = [
    {
        "name": "ChatGPT",
        "url_template": "https://chatgpt.com/?q={prompt}",
        "note": "Opens ChatGPT with the prompt prefilled.",
    },
    {
        "name": "Claude",
        "url_template": "https://claude.ai/new?q={prompt}",
        "note": "Opens a new Claude chat with the prompt prefilled.",
    },
    {
        "name": "Gemini",
        "url_template": "https://gemini.google.com/app?text={prompt}",
        "note": "Opens Gemini with the prompt text.",
    },
    {
        "name": "Microsoft Copilot",
        "url_template": "https://copilot.microsoft.com/?q={prompt}",
        "note": "Opens Copilot with the prompt prefilled.",
    },
    {
        "name": "Perplexity",
        "url_template": "https://www.perplexity.ai/?q={prompt}",
        "note": "Opens Perplexity with the prompt as a query.",
    },
]


def build_engine_links(prompt_text: str) -> list[dict[str, str]]:
    encoded = quote_plus(prompt_text)
    links = []
    for engine in AI_ENGINES:
        links.append(
            {
                "name": engine["name"],
                "url": engine["url_template"].format(prompt=encoded),
                "note": engine["note"],
            }
        )
    return links
