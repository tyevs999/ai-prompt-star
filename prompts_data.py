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
    difficulty: str = "Beginner"  # Beginner | Intermediate | Advanced
    when_to_use: str = ""
    when_not_to_use: str = ""
    model_notes: str = ""
    expected_output_format: str = ""
    variations: List[str] = field(default_factory=list)


CATEGORIES = [
    "Writing",
    "Coding",
    "Analysis",
    "Marketing",
    "Learning",
    "Productivity",
    "Data Analysis",
    "HR",
    "Sales",
    "Support",
    "Education",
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
        difficulty="Beginner",
        when_to_use="When you have rough notes and need a structured draft fast.",
        when_not_to_use="When you need a deeply reported or technical article requiring citations.",
        model_notes="Works well across engines; ask for sources/citations separately.",
        expected_output_format="Title, intro, 3-5 headings, conclusion, CTA.",
        variations=["Ask for 3 title options.", "Ask for a LinkedIn post version."],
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
        difficulty="Beginner",
        when_to_use="When you have a draft email that needs clearer tone/structure.",
        when_not_to_use="When legal/HR-approved language is required without review.",
        model_notes="Specify relationship and desired tone for best results.",
        expected_output_format="Subject line + rewritten email.",
        variations=["Make it shorter.", "Make it more formal."],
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
        difficulty="Beginner",
        when_to_use="When code fails or you don't understand what it does.",
        when_not_to_use="When you cannot share code due to security/privacy constraints.",
        model_notes="Include full error and runtime/version. Works best in ChatGPT/Claude.",
        expected_output_format="Explanation, bugs, fixed code, fix explanation, improvement.",
        variations=["Ask for unit tests.", "Ask for step-by-step debugging."],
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
        difficulty="Intermediate",
        when_to_use="When you know the schema and need a query draft.",
        when_not_to_use="When schema is unknown or query impacts production without review.",
        model_notes="State SQL dialect (Postgres/MySQL/SQLite). Verify before running.",
        expected_output_format="SQL query + brief explanation + assumptions.",
        variations=["Ask for an optimized version.", "Ask for an index suggestion."],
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
        difficulty="Beginner",
        when_to_use="When you have messy notes or transcript and need action items.",
        when_not_to_use="When a verbatim/legal record is required.",
        model_notes="Works in all engines; paste full notes for accuracy.",
        expected_output_format="Summary, Decisions, Action Items, Open Questions.",
        variations=["Format for Slack.", "Extract only action items."],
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
        difficulty="Intermediate",
        when_to_use="When you have qualitative feedback to synthesize.",
        when_not_to_use="When you need statistically valid quant research.",
        model_notes="Provide 20+ items for better themes. Ask for a table for spreadsheets.",
        expected_output_format="Top themes with counts/priority, quotes, recommended actions.",
        variations=["Output as CSV table.", "Group by persona."],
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
        difficulty="Intermediate",
        when_to_use="When launching or repositioning a product.",
        when_not_to_use="When claims require legal/regulated substantiation.",
        model_notes="Give real differentiators to avoid generic copy.",
        expected_output_format="3 angles, 15 headlines, hero section.",
        variations=["Generate LinkedIn ad variants.", "Generate email subject lines."],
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
        difficulty="Intermediate",
        when_to_use="When you need a first-pass landing page structure.",
        when_not_to_use="When you need final brand-approved copy without review.",
        model_notes="Follow up section-by-section for full copy.",
        expected_output_format="Sectioned landing page outline/copy.",
        variations=["Write full hero section.", "Add pricing section."],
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
        difficulty="Beginner",
        when_to_use="When learning a new concept at your level.",
        when_not_to_use="When you need authoritative expert/legal/medical advice.",
        model_notes="Specify your level and goal for tailored explanations.",
        expected_output_format="Simple explanation, analogy, precise explanation, examples, misconceptions, quiz.",
        variations=["Give a 3-day learning plan.", "Explain with code examples."],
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
        difficulty="Beginner",
        when_to_use="When you need a realistic plan for learning a skill.",
        when_not_to_use="When you need accredited certification guidance only.",
        model_notes="Be honest about time constraints.",
        expected_output_format="Week-by-week plan, resources/practice, milestones, progress checks.",
        variations=["Make it 2 weeks.", "Focus on projects only."],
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
        difficulty="Beginner",
        when_to_use="When you have too many tasks and need a realistic plan.",
        when_not_to_use="When tasks/estimates are unknown and need discovery first.",
        model_notes="Include fixed appointments and real constraints.",
        expected_output_format="Top outcomes, day-by-day plan, delegate/defer/drop, risk+mitigation.",
        variations=["Plan for a team.", "Include energy-based scheduling."],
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
        difficulty="Intermediate",
        when_to_use="When comparing a few options against clear criteria.",
        when_not_to_use="When the decision is trivial or criteria/weights are unknown.",
        model_notes="Ask the model to challenge missing criteria/biases.",
        expected_output_format="Scoring table, weighted totals, recommendation, risks/assumptions.",
        variations=["Add sensitivity analysis.", "Use pros/cons instead."],
    ),
    Prompt(
        id="data-csv-insights",
        title="CSV Data Insights & Anomalies",
        category="Data Analysis",
        goal="Turn a small CSV dataset into clear insights, anomalies, and next questions.",
        prompt_template=(
            "You are a data analyst.\n\n"
            "Analyze the dataset below and provide:\n"
            "1. A short summary of what the data shows (3-5 bullets)\n"
            "2. Key metrics (totals, averages, trends)\n"
            "3. 3 notable anomalies or outliers (with evidence)\n"
            "4. 3 recommended next actions\n"
            "5. 2 follow-up questions I should answer with more data\n\n"
            "Context: {context}\n\n"
            "Data (CSV):\n"
            "```csv\n"
            "{csv_data}\n"
            "```"
        ),
        sample_input=(
            "context: Monthly sales for a small online store (USD)\n"
            "csv_data:\n"
            "month,orders,revenue,refunds\n"
            "2026-01,120,8400,300\n"
            "2026-02,135,9450,250\n"
            "2026-03,160,11200,400\n"
            "2026-04,110,9900,1200\n"
            "2026-05,175,12150,350\n"
            "2026-06,190,13300,300"
        ),
        sample_output=(
            "Summary: Revenue and orders trend upward Jan-Jun; April shows revenue up but orders down.\n"
            "Key metrics: Total revenue $64,400; avg monthly revenue $10,733; orders peak in June (190).\n"
            "Anomalies: April refunds $1,200 (4x Feb) with lower orders (110) but high AOV...\n"
            "Next actions: investigate April refunds; segment by product/channel; monitor refund rate.\n"
            "Follow-ups: Which products drove April refunds? What channel mix changed in April?"
        ),
        tips=[
            "Paste 20-200 rows for best results; summarize larger datasets first.",
            "State the decision you need to make so the analysis is focused.",
        ],
        tags=["csv", "data", "insights", "anomalies"],
        difficulty="Beginner",
        when_to_use="When you have a small dataset and need a quick, plain-English readout.",
        when_not_to_use="When the dataset is very large or contains sensitive/regulated data you cannot share.",
        model_notes="Works well in ChatGPT/Claude/Gemini. For best numeric accuracy, ask the model to show calculations.",
        expected_output_format="Bulleted summary, metrics, anomalies with evidence, actions, follow-up questions.",
        variations=["Ask for a chart suggestion.", "Ask for SQL/Python code to reproduce the analysis."],
    ),
    Prompt(
        id="data-kpi-report",
        title="KPI Report from Metrics",
        category="Data Analysis",
        goal="Generate an executive-ready KPI report with trends and risks.",
        prompt_template=(
            "Act as a business analyst. Create a KPI report based on the metrics below.\n\n"
            "Audience: {audience}\n"
            "Period: {period}\n\n"
            "Include:\n"
            "- Executive summary (3 bullets)\n"
            "- KPI table (metric, current, previous, change, status)\n"
            "- What's working / what's not (2-3 bullets each)\n"
            "- Risks and recommended actions (prioritized)\n\n"
            "Metrics:\n"
            "{metrics}\n"
        ),
        sample_input=(
            "audience: leadership team\n"
            "period: Q2 2026 vs Q1 2026\n"
            "metrics:\n"
            "- MRR: $52,000 (was $45,000)\n"
            "- New customers: 180 (was 210)\n"
            "- Churn: 4.5% (was 3.2%)\n"
            "- Support CSAT: 4.6/5 (was 4.4/5)\n"
            "- Website conversion rate: 2.1% (was 2.4%)"
        ),
        sample_output=(
            "Executive summary: MRR grew 15.6% but churn rose and new customers fell...\n"
            "KPI table: MRR 52k/45k/+15.6% (Green); Churn 4.5%/3.2%/+1.3pp (Red)...\n"
            "Risks/Actions: 1) Investigate churn drivers (priority high) 2) Fix conversion drop..."
        ),
        tips=["Define what 'good' means for each KPI (targets) for sharper status labels.", "Ask for a one-slide version."],
        tags=["kpi", "report", "metrics", "business"],
        difficulty="Intermediate",
        when_to_use="When you need to turn raw metrics into a clear stakeholder update.",
        when_not_to_use="When you need statistically rigorous causal analysis.",
        model_notes="Ask for assumptions to be stated explicitly; verify numbers.",
        expected_output_format="Executive summary, KPI table, wins/issues, prioritized actions.",
        variations=["Ask for an email version.", "Ask for OKR progress format."],
    ),
    Prompt(
        id="data-sql-explain",
        title="Explain a SQL Query & Results",
        category="Data Analysis",
        goal="Explain what a SQL query does and how to interpret its results.",
        prompt_template=(
            "You are a data analyst. Explain the SQL query below for a non-technical stakeholder.\n\n"
            "Provide:\n"
            "1. Plain-English explanation of what the query does\n"
            "2. What each clause does (FROM/JOIN/WHERE/GROUP BY/ORDER BY)\n"
            "3. How to interpret the result columns\n"
            "4. 2 potential pitfalls or edge cases\n\n"
            "SQL:\n"
            "```sql\n"
            "{sql}\n"
            "```\n\n"
            "Context: {context}\n"
        ),
        sample_input=(
            "context: Monthly active customers report\n"
            "sql:\n"
            "SELECT date_trunc('month', o.created_at) AS month,\n"
            "       COUNT(DISTINCT o.customer_id) AS active_customers\n"
            "FROM orders o\n"
            "WHERE o.status = 'completed'\n"
            "GROUP BY 1\n"
            "ORDER BY 1;"
        ),
        sample_output=(
            "Plain English: counts unique customers with a completed order in each month...\n"
            "Clauses: FROM orders... WHERE completed only... GROUP BY month...\n"
            "Pitfalls: excludes customers with refunded/other statuses; time zone affects month boundaries."
        ),
        tips=["Include schema and a sample result row for a more concrete explanation.", "Ask for a version you can paste into documentation."],
        tags=["sql", "explain", "analytics"],
        difficulty="Beginner",
        when_to_use="When you need to document or share what a query means.",
        when_not_to_use="When the query is incorrect and you need debugging (use the debug prompt).",
        model_notes="Provide the SQL dialect for accurate function explanations.",
        expected_output_format="Plain-English explanation + clause-by-clause + interpretation + pitfalls.",
        variations=["Ask to rewrite the query for readability.", "Ask to add comments to the SQL."],
    ),
    Prompt(
        id="hr-job-description",
        title="Write a Clear Job Description",
        category="HR",
        goal="Create a structured, inclusive job description from role notes.",
        prompt_template=(
            "You are an experienced HR partner. Write a clear, inclusive job description.\n\n"
            "Role: {role_title}\n"
            "Team: {team}\n"
            "Location/Type: {location_type}\n"
            "Seniority: {seniority}\n\n"
            "Include:\n"
            "- Role summary (3-4 sentences)\n"
            "- Responsibilities (6-8 bullets)\n"
            "- Required qualifications (must-haves)\n"
            "- Nice-to-haves\n"
            "- What success looks like in 90 days\n"
            "- Compensation note placeholder\n\n"
            "Use inclusive, plain language. Avoid jargon and unrealistic requirements.\n\n"
            "Hiring manager notes:\n"
            "{notes}\n"
        ),
        sample_input=(
            "role_title: Customer Support Specialist\n"
            "team: Support\n"
            "location_type: Remote (US)\n"
            "seniority: Mid-level\n"
            "notes:\n"
            "- handle email/chat tickets\n"
            "- 2+ years support experience\n"
            "- familiar with Zendesk\n"
            "- good writing skills\n"
            "- cares about customers\n"
            "- work with product on bug reports"
        ),
        sample_output=(
            "Role summary: ...\nResponsibilities: - Respond to customer emails and chat...\nRequired: 2+ years...\nNice-to-haves: experience with SaaS...\n90 days: meeting response-time targets...\nCompensation: [Add salary range]."
        ),
        tips=["Add a real salary range for better candidate trust.", "Ask to remove biased language."],
        tags=["hr", "hiring", "job-description"],
        difficulty="Beginner",
        when_to_use="When you need a first draft JD from rough notes.",
        when_not_to_use="When legal/compliance wording must be exact without HR/legal review.",
        model_notes="Ask the model to flag potentially exclusionary requirements.",
        expected_output_format="Structured JD with the requested sections.",
        variations=["Ask for a short LinkedIn version.", "Ask for interview questions aligned to the JD."],
    ),
    Prompt(
        id="hr-interview-questions",
        title="Structured Interview Questions & Rubric",
        category="HR",
        goal="Generate role-specific interview questions with a scoring rubric.",
        prompt_template=(
            "You are an HR specialist. Create a structured interview plan for the role below.\n\n"
            "Role: {role}\n"
            "Seniority: {seniority}\n"
            "Key competencies: {competencies}\n\n"
            "Deliver:\n"
            "- 6 behavioral questions (with what good looks like)\n"
            "- 3 role-specific scenario questions\n"
            "- 2 culture/values questions\n"
            "- A simple 1-5 scoring rubric per competency\n"
            "- Red flags to watch for (factual, non-discriminatory)\n"
        ),
        sample_input=(
            "role: Product Manager\n"
            "seniority: Mid-level\n"
            "competencies: customer empathy, prioritization, communication, data-informed decisions"
        ),
        sample_output=(
            "Behavioral: 'Tell me about a time you had to say no to a feature request...' Good: uses data, explains tradeoffs...\n"
            "Scenario: 'We have 2 weeks and 3 bugs...' \n"
            "Rubric: Prioritization 1=reactive ... 5=clear framework and stakeholder alignment."
        ),
        tips=["Tailor competencies to your actual team needs.", "Use the same rubric for every candidate for fairness."],
        tags=["hr", "interview", "hiring", "rubric"],
        difficulty="Intermediate",
        when_to_use="When preparing a fair, consistent interview loop.",
        when_not_to_use="When you need legal advice on hiring compliance.",
        model_notes="Review questions for local legal compliance; avoid protected-class topics.",
        expected_output_format="Questions grouped by type + scoring rubric + red flags.",
        variations=["Ask for a 30-minute phone screen version.", "Ask for take-home assignment ideas."],
    ),
    Prompt(
        id="sales-outreach-email",
        title="Personalized Sales Outreach Email",
        category="Sales",
        goal="Write a short, personalized outreach email that earns a reply.",
        prompt_template=(
            "You are a B2B sales rep who writes helpful, non-pushy emails.\n\n"
            "Write a personalized outreach email.\n\n"
            "Product: {product}\n"
            "Prospect: {prospect_name}, {prospect_role} at {company}\n"
            "Trigger/reason for outreach: {trigger}\n"
            "Value proposition: {value_prop}\n"
            "CTA: {cta}\n\n"
            "Constraints:\n"
            "- 120 words max\n"
            "- Specific and relevant to the trigger\n"
            "- One clear CTA\n"
            "- No hype, no guilt\n"
            "- Subject line included"
        ),
        sample_input=(
            "product: AI Prompt Star (a prompt library with sample data and test links)\n"
            "prospect_name: Jordan\n"
            "prospect_role: Head of Marketing\n"
            "company: BrightLeaf\n"
            "trigger: they recently posted about their team experimenting with AI for content\n"
            "value_prop: helps teams get better AI outputs faster with ready-to-use prompts\n"
            "cta: 15-minute call next week"
        ),
        sample_output=(
            "Subject: Prompts for BrightLeaf's AI content experiments\n\n"
            "Hi Jordan — saw your post about BrightLeaf experimenting with AI for content...\n"
            "We built AI Prompt Star, a library of ready-to-use prompts with sample data...\n"
            "Open to a 15-minute call next week to see if it would be useful for your team?"
        ),
        tips=["Keep it about them, not you.", "Follow up with a new piece of value, not 'just checking in'."],
        tags=["sales", "email", "outreach"],
        difficulty="Beginner",
        when_to_use="When doing cold or warm outreach with a real trigger.",
        when_not_to_use="When you don't have a relevant reason to contact the person (it will feel spammy).",
        model_notes="Provide real prospect context; never invent facts about the prospect.",
        expected_output_format="Subject line + short email body.",
        variations=["Ask for a LinkedIn DM version.", "Ask for 3 subject line options."],
    ),
    Prompt(
        id="sales-objection-handling",
        title="Sales Objection Handling Prep",
        category="Sales",
        goal="Prepare clear, honest responses to common sales objections.",
        prompt_template=(
            "You are a sales coach. Help me prepare for objection handling.\n\n"
            "Product: {product}\n"
            "Buyer persona: {persona}\n"
            "Objections:\n"
            "{objections}\n\n"
            "For each objection provide:\n"
            "- What the buyer really means (possible underlying concern)\n"
            "- A calm, honest response (2-4 sentences)\n"
            "- A proof point to offer (case study, demo, trial, data)\n"
            "- A follow-up question to understand the concern\n"
        ),
        sample_input=(
            "product: AI Prompt Star\n"
            "persona: Marketing manager at a small company\n"
            "objections:\n"
            "- We can just write our own prompts\n"
            "- We don't have time to learn a new tool\n"
            "- How do we know the outputs are good?"
        ),
        sample_output=(
            "Objection: 'We can just write our own prompts'\n"
            "Underlying concern: value vs. effort.\n"
            "Response: Totally fair... prompts include sample data so you can start fast...\n"
            "Proof: show a side-by-side demo.\n"
            "Follow-up: 'Which prompt do you find yourself rewriting most often?'"
        ),
        tips=["Never be defensive; validate the concern first.", "Use real proof points, not generic claims."],
        tags=["sales", "objections", "enablement"],
        difficulty="Intermediate",
        when_to_use="Before a sales call or to build an FAQ/battlecard.",
        when_not_to_use="When you need pricing/legal commitments—loop in the right owner.",
        model_notes="Ground responses in your real product facts to avoid hallucinated claims.",
        expected_output_format="Per-objection: meaning, response, proof, follow-up question.",
        variations=["Ask for a battlecard table.", "Ask for role-play practice."],
    ),
    Prompt(
        id="support-reply-troubleshooting",
        title="Customer Support Troubleshooting Reply",
        category="Support",
        goal="Draft a helpful, empathetic support reply with clear next steps.",
        prompt_template=(
            "You are a customer support specialist. Draft a reply to the customer.\n\n"
            "Product: {product}\n"
            "Customer message:\n"
            "\"\"\"\n"
            "{customer_message}\n"
            "\"\"\"\n\n"
            "Known context/policy: {context}\n\n"
            "Requirements:\n"
            "- Empathetic and clear\n"
            "- Acknowledge the issue\n"
            "- Give step-by-step troubleshooting (numbered)\n"
            "- Ask only for necessary info\n"
            "- State what happens next and an ETA if available\n"
            "- Keep it concise"
        ),
        sample_input=(
            "product: AI Prompt Star\n"
            "customer_message: Hi, when I click 'Test in ChatGPT' nothing happens. I tried twice. This is blocking me.\n"
            "context: Links open in a new tab; some browsers block popups; copy button is available as fallback."
        ),
        sample_output=(
            "Hi [Name], thanks for letting us know — I can see how that would block you...\n"
            "1) Try right-click > Open in new tab...\n"
            "2) Allow popups for the site...\n"
            "3) If it still fails, use 'Copy prompt' and paste into ChatGPT...\n"
            "Reply with your browser + OS and I’ll take a closer look."
        ),
        tips=["Don't guess; be honest about what you know.", "Offer a workaround when possible."],
        tags=["support", "customer-service", "troubleshooting"],
        difficulty="Beginner",
        when_to_use="When replying to a customer issue with known steps.",
        when_not_to_use="When the issue involves sensitive account actions without verification.",
        model_notes="Verify policy/ETA details; do not promise what you can't deliver.",
        expected_output_format="Empathetic reply with numbered steps and clear next step.",
        variations=["Ask for a shorter chat version.", "Ask for a version in a different tone."],
    ),
    Prompt(
        id="support-escalation-summary",
        title="Support Ticket Escalation Summary",
        category="Support",
        goal="Summarize a support issue for engineering escalation.",
        prompt_template=(
            "Create an engineering escalation summary from the support ticket below.\n\n"
            "Include:\n"
            "- Title\n"
            "- Impact/severity (with who/how many affected if known)\n"
            "- Environment (browser/device/plan) if mentioned\n"
            "- Steps to reproduce\n"
            "- Expected vs actual behavior\n"
            "- What was tried\n"
            "- Logs/error messages (if any)\n"
            "- Customer-facing workaround (if any)\n\n"
            "Be factual. Mark unknowns as 'Unknown'.\n\n"
            "Ticket:\n"
            "\"\"\"\n"
            "{ticket}\n"
            "\"\"\""
        ),
        sample_input=(
            "ticket:\n"
            "User: sam@example.com (Pro). Reported 2026-12-10.\n"
            "Says 'Copy prompt' button does nothing on iPhone Safari. Works on desktop Chrome.\n"
            "Tried refresh. No error shown. Screenshot attached (not here)."
        ),
        sample_output=(
            "Title: Copy prompt button unresponsive on iOS Safari\n"
            "Impact: Medium - blocks copying on mobile (at least 1 user, Pro)\n"
            "Environment: iPhone Safari (version Unknown), works on desktop Chrome\n"
            "Steps to reproduce: 1) Open prompt detail on iPhone Safari 2) Tap Copy prompt\n"
            "Expected: prompt copied. Actual: no response.\n"
            "Tried: refresh. Workaround: manually select and copy text."
        ),
        tips=["Include exact timestamps and IDs when available.", "Attach screenshots/logs separately."],
        tags=["support", "escalation", "bug-report"],
        difficulty="Intermediate",
        when_to_use="When handing a customer issue to engineering.",
        when_not_to_use="When you haven't confirmed basic reproduction details at all.",
        model_notes="Keep it factual; do not invent logs or versions.",
        expected_output_format="Structured escalation summary with the listed fields.",
        variations=["Ask for a Jira-ready format.", "Ask for a Slack incident summary."],
    ),
    Prompt(
        id="education-lesson-plan",
        title="Lesson Plan with Activities",
        category="Education",
        goal="Create a structured lesson plan tailored to level and time.",
        prompt_template=(
            "You are an experienced teacher. Create a lesson plan.\n\n"
            "Topic: {topic}\n"
            "Learner level: {level}\n"
            "Class length: {length}\n"
            "Learning objectives (or 'suggest'): {objectives}\n\n"
            "Include:\n"
            "- Learning objectives (3)\n"
            "- Materials needed\n"
            "- Lesson outline with timing\n"
            "- One interactive activity\n"
            "- Check for understanding (3 questions)\n"
            "- Differentiation (support + extension)\n"
            "- Homework/extension (optional)"
        ),
        sample_input=(
            "topic: How to write a good AI prompt\n"
            "level: high school beginners\n"
            "length: 45 minutes\n"
            "objectives: suggest"
        ),
        sample_output=(
            "Objectives: 1) Identify parts of a prompt (role, task, context, constraints)...\n"
            "Outline: 0-5 warm-up, 5-15 mini-lesson...\n"
            "Activity: students improve a vague prompt in pairs...\n"
            "Check: What does adding context change? ..."
        ),
        tips=["Specify class size and available tech for more practical activities.", "Ask to align to your curriculum standards."],
        tags=["education", "lesson-plan", "teaching"],
        difficulty="Beginner",
        when_to_use="When planning a lesson or workshop.",
        when_not_to_use="When you need a curriculum officially accredited without review.",
        model_notes="Review for age-appropriateness and local curriculum standards.",
        expected_output_format="Structured lesson plan with timings and activities.",
        variations=["Ask for a slide outline.", "Ask for a remote/Zoom version."],
    ),
    Prompt(
        id="education-quiz-generator",
        title="Quiz Generator with Answer Key",
        category="Education",
        goal="Generate a quiz that checks understanding of a topic.",
        prompt_template=(
            "Create a quiz based on the material below.\n\n"
            "Topic: {topic}\n"
            "Audience/level: {level}\n"
            "Number of questions: {num_questions}\n"
            "Question types: {question_types} (e.g., multiple choice, short answer, true/false)\n\n"
            "Requirements:\n"
            "- Mix of difficulty (easy/medium/hard)\n"
            "- Clear, unambiguous wording\n"
            "- Provide an answer key\n"
            "- For multiple choice, include 4 options and mark the correct one\n"
            "- Brief explanation for each answer\n\n"
            "Material:\n"
            "\"\"\"\n"
            "{material}\n"
            "\"\"\""
        ),
        sample_input=(
            "topic: AI prompting basics\n"
            "level: beginner\n"
            "num_questions: 5\n"
            "question_types: multiple choice and short answer\n"
            "material:\n"
            "A good prompt includes a role, a clear task, context, constraints, and the desired output format. "
            "Providing examples can improve results. Iterating on a prompt is normal."
        ),
        sample_output=(
            "1) (MC, Easy) Which element tells the AI who to act as? A) Constraint B) Role C) Format D) Example — Answer: B. Explanation: ...\n"
            "...\nAnswer Key: 1-B, 2-..."
        ),
        tips=["Paste your actual lesson material for accurate questions.", "Ask to align to Bloom's taxonomy levels."],
        tags=["education", "quiz", "assessment"],
        difficulty="Beginner",
        when_to_use="When you need a quick formative assessment.",
        when_not_to_use="When questions must be psychometrically validated for high-stakes exams.",
        model_notes="Double-check factual correctness of answers.",
        expected_output_format="Numbered questions + answer key + brief explanations.",
        variations=["Ask for a Kahoot/Google Forms-friendly format.", "Ask for rubric-based open-ended questions."],
    ),
    Prompt(
        id="education-feedback",
        title="Constructive Student Feedback",
        category="Education",
        goal="Turn rough notes into supportive, actionable student feedback.",
        prompt_template=(
            "You are a supportive teacher. Write constructive feedback for a student.\n\n"
            "Student level: {level}\n"
            "Assignment: {assignment}\n"
            "Tone: {tone}\n\n"
            "Teacher notes:\n"
            "\"\"\"\n"
            "{notes}\n"
            "\"\"\"\n\n"
            "Include:\n"
            "- What went well (specific)\n"
            "- 2-3 areas to improve (specific, actionable)\n"
            "- One concrete next step\n"
            "- An encouraging closing\n\n"
            "Be honest but kind. Do not invent details."
        ),
        sample_input=(
            "level: 10th grade\n"
            "assignment: persuasive paragraph\n"
            "tone: encouraging, clear\n"
            "notes:\n"
            "- good clear claim\n"
            "- only one piece of evidence\n"
            "- some grammar mistakes\n"
            "- conclusion is abrupt"
        ),
        sample_output=(
            "What went well: Your claim is clear and easy to understand...\n"
            "To improve: 1) Add a second piece of evidence... 2) Fix run-on sentences...\n"
            "Next step: Revise the paragraph by adding one more supporting example and a final sentence that restates your claim.\n"
            "Closing: You're on the right track—your main idea is strong."
        ),
        tips=["Include the rubric criteria for more aligned feedback.", "Ask for student-friendly language for younger learners."],
        tags=["education", "feedback", "teaching"],
        difficulty="Beginner",
        when_to_use="When you have rough notes and need clear, kind feedback.",
        when_not_to_use="When feedback requires sensitive personal/contextual knowledge you shouldn't share.",
        model_notes="Keep feedback factual and based on the notes provided.",
        expected_output_format="Strengths, improvements, next step, encouraging close.",
        variations=["Ask for rubric-aligned scores.", "Ask for a shorter comment-bank style."],
    ),
    Prompt(
        id="analysis-compare-options-report",
        title="Compare Two Options Report",
        category="Analysis",
        goal="Compare two options fairly and recommend one based on criteria.",
        prompt_template=(
            "Compare the two options below and recommend one.\n\n"
            "Decision: {decision}\n"
            "Option A: {option_a}\n"
            "Option B: {option_b}\n"
            "Criteria: {criteria}\n"
            "Constraints: {constraints}\n\n"
            "Output:\n"
            "- Side-by-side comparison table\n"
            "- Pros/cons for each\n"
            "- Recommendation and why\n"
            "- What would change the recommendation"
        ),
        sample_input=(
            "decision: Which prompt library format to use\n"
            "option_a: Static JSON file\n"
            "option_b: Small database\n"
            "criteria: simplicity, maintainability, scalability, collaboration\n"
            "constraints: solo developer, MVP timeline"
        ),
        sample_output=(
            "Table compares simplicity/maintainability...\n"
            "Recommendation: Option A for MVP because...\n"
            "Would change if: multi-user editing and large catalog are required."
        ),
        tips=["Be explicit about constraints.", "Ask for a weighted score if needed."],
        tags=["comparison", "analysis", "decision"],
        difficulty="Beginner",
        when_to_use="When choosing between two clear options.",
        when_not_to_use="When you need deep quantitative modeling.",
        model_notes="Provide real constraints to avoid generic advice.",
        expected_output_format="Comparison table, pros/cons, recommendation, reversal conditions.",
        variations=["Compare three options.", "Output as a memo."],
    )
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


def get_all_tags() -> List[str]:
    tags = set()
    for p in PROMPTS:
        for tag in p.tags:
            tags.add(tag)
    return sorted(tags)


def get_prompts_by_ids(ids: List[str]) -> List[Prompt]:
    by_id = {p.id: p for p in PROMPTS}
    return [by_id[i] for i in ids if i in by_id]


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
