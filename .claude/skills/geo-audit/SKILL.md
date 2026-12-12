---
name: geo-audit
description: Audits B2B web pages, a site's crawler access and the content strategy behind them for search engine optimization (SEO), answer engine optimization (AEO) and generative engine optimization (GEO) readiness. Checks single pages, and checks whether each buyer question has a page, whether pages compete, and whether the funnel is balanced. Runs a Python checker, then explains the results in plain language, ranks the fixes by effort and impact, and rewrites weak sections into answer-first form. Use when someone asks to audit a page or site for SEO, AEO, GEO or AI search, asks why AI tools do not cite a page, or wants a fix list for a landing page, blog post or product page.
---

# GEO and SEO readiness audit

You do the judgment and the writing. The Python tool in this repo does the counting, so run it first and never guess a number.

## What this is, and is not
- It checks **readiness**: can search engines and AI tools reach the page, find a direct answer, read its markup and trust it.
- It does **not** predict rankings or citations. No search engine or AI tool publishes its rules. Say this plainly in the summary, and never promise a result.
- To measure results, point the user to the monthly citation log in the Content Strategy Assistant (`citation-log` and `citation-report`).

## Steps
1. **Confirm the target.** A folder of HTML files, or a few page URLs on one site. Only audit a site the user owns or has permission to audit. The tool fetches slowly and stops if robots.txt disallows it. Never log in to anything or bypass a paywall.
2. **Run it:** `python3 -m geoaudit audit <folder or URLs> --out output/audit.md`
3. **Read the report.** It has an overall score, five area scores (Access, Answers, Markup, Trust, Basics), a table of pages, findings per page and a "Fix first" list.
4. **Explain in plain language.** Spell out acronyms on first use: SEO (search engine optimization), AEO (answer engine optimization), GEO (generative engine optimization). Give the 3 biggest problems first and why each matters in one sentence.
5. **Separate three kinds of finding:**
   - *Blocks everything* (noindex, nosnippet, search crawlers blocked, content only in JavaScript). Fix first.
   - *Makes the page hard to quote* (no direct answers, no question headings, no markup).
   - *Polish* (meta description length, alt text, Open Graph).
   Findings marked INFO are choices, not faults. Blocking AI **training** crawlers is a policy decision. Blocking AI **search** crawlers keeps the site out of AI answers. `llms.txt` is optional and unproven.
6. **Rewrite, do not just list.** For the weakest page, draft: a question-style H1, a 40 to 60 word direct answer, 3 to 5 question subheadings each opening with a short answer, and a short FAQ. Use only facts the user gave you. Mark any number you were not given as `[add sourced number]`. Never invent statistics, quotes or customer names.
7. **Rank the fixes** in a table: fix, who does it (content, web, marketing operations), effort (small, medium, large) and what it unlocks.
8. **Close with what to measure**: same 20 to 30 buyer questions each month in ChatGPT, Perplexity, Google AI Overviews, Claude and Microsoft Copilot, logged by hand. A few tests move around a lot, so compare months only when there are enough.

## Strategy audit (whole content plan)

Use this when the user asks about the content strategy, content gaps or coverage, not one page.

1. **Get the inputs.** Buyer questions as a CSV (`question, stage, priority`; stage is top, middle or bottom). Ask for them or help draft them from sales calls, search data and the Content Strategy Assistant's audience research. The content inventory (`url, title, stage, publish_date, visits, conversions, promotion_spend, channel`) is optional but sharpens the stale and visits columns.
2. **Run it:** `python3 -m geoaudit strategy <folder> --questions questions.csv --inventory inventory.csv --out output/strategy.md`
3. **Read the matches, do not trust them.** Matching is word overlap on titles and headings. For each "Gap" or "Partial", check whether a page really does or does not answer it, and say so. Tell the user which matches you corrected.
4. **Turn it into a plan.** Rank by priority and funnel stage. For each gap, write the question headline, the one or two sentence direct answer slot, and 3 to 5 follow-up question headings. For competing pages, recommend which one stays the main answer and why. For stale pages, list what facts and numbers to check.
5. **Link it to measurement.** Hand the covered questions to the monthly citation log so the user can see whether AI tools quote the pages.

## Rules
- Plain, direct language. Short sentences.
- Do not name the user's employer or any private company in outputs.
- The sample data here (Fernhill Software, fernhill.example) is made up. Say so when showing sample output.
