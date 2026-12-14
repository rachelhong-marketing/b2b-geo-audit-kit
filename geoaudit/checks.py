"""The checks. Each returns Finding objects: pass, warn, fail or info.

These follow common recommendations. No search engine or AI tool publishes its ranking or citation rules,
so a pass is a readiness signal, not a promise of a ranking or a citation."""
import re

from .parse import word_count
from collections import namedtuple
from urllib.parse import urlparse

from . import robots as rb

Finding = namedtuple("Finding", "id category status message fix weight")

CATEGORIES = ["Access", "Answers", "Markup", "Trust", "Basics"]
QUESTION_CJK = re.compile(r"(吗|如何|怎么|怎样|为什么|为何|什么|哪些|哪个|是否|多少|[?？]$)")
QUESTION_START = re.compile(r"(?i)^(what|how|why|when|where|which|who|can|should|does|do|is|are|will)\b")


def _f(id_, cat, status, msg, fix="", weight=1):
    return Finding(id_, cat, status, msg, fix, weight)


def page_checks(page):
    out = []
    title = page.title.strip()
    heads = page.headings()
    h1s = [t for lvl, t in heads if lvl == 1]
    meta = page.meta
    robots_meta = meta.get("robots", "").lower()

    # Access
    if "noindex" in robots_meta:
        out.append(_f("noindex", "Access", "fail", "The page has a noindex tag, so search and AI tools are told not to use it.",
                      "Remove noindex if this page should be found.", 3))
    elif "nosnippet" in robots_meta or re.search(r"max-snippet:\s*0", robots_meta):
        out.append(_f("nosnippet", "Access", "fail", "The page forbids snippets, so it cannot be quoted in results.",
                      "Remove nosnippet or max-snippet:0 unless you mean to hide this page.", 3))
    else:
        out.append(_f("indexable", "Access", "pass", "No tag blocks indexing or quoting.", weight=3))
    if page.words >= 300:
        out.append(_f("text-in-html", "Access", "pass", f"{page.words} words of text are in the HTML itself.", weight=2))
    elif page.words >= 120:
        out.append(_f("text-in-html", "Access", "warn", f"Only {page.words} words are in the HTML. Thin pages are harder to quote.",
                      "Add the substance: definitions, steps, numbers, a short FAQ.", 2))
    else:
        out.append(_f("text-in-html", "Access", "fail", f"Only {page.words} words are in the HTML. The content may load with JavaScript, which many crawlers do not run.",
                      "Put the main text in the HTML the server sends, not only in scripts.", 2))
    if page.canonical:
        out.append(_f("canonical", "Access", "pass", "A canonical link is set.", weight=1))
    else:
        out.append(_f("canonical", "Access", "warn", "No canonical link.", "Add <link rel=canonical> pointing at the preferred URL.", 1))

    # Basics
    if not title:
        out.append(_f("title", "Basics", "fail", "No title tag.", "Add a clear title of about 30 to 65 characters.", 2))
    elif 25 <= len(title) <= 65:
        out.append(_f("title", "Basics", "pass", f"Title is {len(title)} characters.", weight=2))
    else:
        out.append(_f("title", "Basics", "warn", f"Title is {len(title)} characters (aim for about 25 to 65).", "Rewrite it to say what the page answers.", 2))
    desc = meta.get("description", "").strip()
    if not desc:
        out.append(_f("meta-description", "Basics", "warn", "No meta description.", "Write one or two sentences of 70 to 170 characters.", 1))
    elif 70 <= len(desc) <= 170:
        out.append(_f("meta-description", "Basics", "pass", "Meta description length is fine.", weight=1))
    else:
        out.append(_f("meta-description", "Basics", "warn", f"Meta description is {len(desc)} characters (aim for 70 to 170).", "Tighten or expand it.", 1))
    if len(h1s) == 1:
        out.append(_f("h1", "Basics", "pass", "Exactly one H1.", weight=2))
    elif not h1s:
        out.append(_f("h1", "Basics", "fail", "No H1.", "Add one H1 that states the page's main question or topic.", 2))
    else:
        out.append(_f("h1", "Basics", "warn", f"{len(h1s)} H1 tags.", "Keep one H1 and make the others H2.", 2))
    levels = [lvl for lvl, _ in heads]
    skips = sum(1 for a, b in zip(levels, levels[1:]) if b - a > 1)
    if heads and skips == 0:
        out.append(_f("heading-order", "Basics", "pass", "Headings step down in order.", weight=1))
    elif skips:
        out.append(_f("heading-order", "Basics", "warn", f"Heading levels skip {skips} time(s), for example H2 straight to H4.", "Use H2, then H3, without gaps.", 1))
    if page.images:
        missing = sum(1 for a in page.images if not a)
        share = 1 - missing / len(page.images)
        if share >= 0.8:
            out.append(_f("alt-text", "Basics", "pass", "Most images have alt text.", weight=1))
        else:
            out.append(_f("alt-text", "Basics", "warn", f"{missing} of {len(page.images)} images have no alt text.", "Describe each meaningful image in plain words.", 1))

    # Answers
    subs = [t for lvl, t in heads if lvl in (2, 3)]
    if subs:
        q = [t for t in subs if t.rstrip().endswith(("?", "？")) or QUESTION_START.match(t) or QUESTION_CJK.search(t)]
        share = len(q) / len(subs)
        if share >= 0.3:
            out.append(_f("question-headings", "Answers", "pass", f"{len(q)} of {len(subs)} subheadings are questions.", weight=2))
        elif q:
            out.append(_f("question-headings", "Answers", "warn", f"Only {len(q)} of {len(subs)} subheadings read as questions.",
                          "Rewrite some subheadings as the question a buyer would type.", 2))
        else:
            out.append(_f("question-headings", "Answers", "warn", "No subheading reads as a question.",
                          "Rewrite subheadings as buyer questions, for example 'How do duplicate records happen?'", 2))
        # Is the first paragraph under each subheading a short direct answer?
        good = total = 0
        blocks = page.blocks
        for i, (tag, _) in enumerate(blocks):
            if tag in ("h2", "h3"):
                total += 1
                for tag2, text in blocks[i + 1:]:
                    if tag2 == "p":
                        n = word_count(text)
                        if 12 <= n <= 70:
                            good += 1
                        break
                    if tag2.startswith("h"):
                        break
        share = good / total if total else 0
        if share >= 0.6:
            out.append(_f("answer-first", "Answers", "pass", f"{good} of {total} sections open with a short, direct answer.", weight=3))
        elif share >= 0.3:
            out.append(_f("answer-first", "Answers", "warn", f"Only {good} of {total} sections open with a short direct answer (12 to 70 words).",
                          "Start each section with a one or two sentence answer, then explain.", 3))
        else:
            out.append(_f("answer-first", "Answers", "fail", f"{good} of {total} sections open with a short direct answer.",
                          "Start each section with a one or two sentence answer, then explain.", 3))
    else:
        out.append(_f("question-headings", "Answers", "fail", "No H2 or H3 subheadings, so there are no sections to quote.",
                      "Break the page into sections with question headings.", 2))
    stats = len(re.findall(r"\d+(?:\.\d+)?\s?%|\$\s?\d|\b(?!(?:19|20)\d\d\b)\d{2,}\b", page.text))
    if (page.lists or page.tables) and stats >= 2:
        out.append(_f("quotable", "Answers", "pass", "The page has a list or table and specific numbers, which are easy to quote.", weight=2))
    else:
        out.append(_f("quotable", "Answers", "warn", "Few quotable facts: needs a list or table and at least two specific numbers.",
                      "Add a short list, a comparison table and sourced numbers.", 2))

    # Markup
    types = page.schema_types()
    if page.jsonld_errors:
        out.append(_f("jsonld-valid", "Markup", "fail", f"{page.jsonld_errors} structured data block(s) are not valid JSON.", "Fix the syntax; test in Google's Rich Results Test.", 3))
    if not page.jsonld:
        out.append(_f("schema", "Markup", "fail", "No structured data (JSON-LD).",
                      "Add Article (or BlogPosting) markup, plus FAQPage if the page has a Q and A block.", 3))
    else:
        useful = types & {"Article", "BlogPosting", "NewsArticle", "FAQPage", "Product", "SoftwareApplication", "Organization", "HowTo", "WebPage"}
        if useful:
            out.append(_f("schema", "Markup", "pass", "Structured data found: " + ", ".join(sorted(useful)) + ".", weight=3))
        else:
            out.append(_f("schema", "Markup", "warn", "Structured data found, but no Article, FAQPage or Organization type.", "Add the type that matches the page.", 3))
    for art in page.schema_nodes("Article") + page.schema_nodes("BlogPosting"):
        gaps = [k for k in ("headline", "datePublished", "author") if not art.get(k)]
        if gaps:
            out.append(_f("article-fields", "Markup", "warn", "Article markup is missing: " + ", ".join(gaps) + ".", "Fill those fields.", 2))
        else:
            out.append(_f("article-fields", "Markup", "pass", "Article markup has headline, date and author.", weight=2))
        break
    for faq in page.schema_nodes("FAQPage"):
        ents = faq.get("mainEntity") or []
        ents = ents if isinstance(ents, list) else [ents]
        ok = ents and all(isinstance(e, dict) and e.get("name") and (e.get("acceptedAnswer") or {}).get("text") for e in ents)
        if ok:
            out.append(_f("faq-markup", "Markup", "pass", f"FAQ markup has {len(ents)} complete question and answer pair(s).", weight=1))
        else:
            out.append(_f("faq-markup", "Markup", "warn", "FAQ markup has an incomplete question or answer.", "Each Question needs a name and an acceptedAnswer text.", 1))
        break
    if meta.get("og:title") and meta.get("og:description"):
        out.append(_f("open-graph", "Markup", "pass", "Open Graph title and description are set.", weight=1))
    else:
        out.append(_f("open-graph", "Markup", "warn", "Open Graph title or description is missing.", "Add og:title and og:description for link previews.", 1))

    # Trust
    has_author = bool(meta.get("author")) or any(
        (n.get("author") for n in page.schema_nodes("Article") + page.schema_nodes("BlogPosting"))
    ) or bool(re.search(r"(?i)\bby [A-Z][a-z]+ [A-Z][a-z]+", page.text))
    if has_author:
        out.append(_f("author", "Trust", "pass", "An author is named.", weight=2))
    else:
        out.append(_f("author", "Trust", "warn", "No named author.", "Show a real author with a role, and mark it up.", 2))
    has_date = page.has_time_tag or bool(meta.get("article:published_time")) or any(
        n.get("datePublished") for n in page.schema_nodes("Article") + page.schema_nodes("BlogPosting"))
    if has_date:
        out.append(_f("date", "Trust", "pass", "A publish or update date is present.", weight=2))
    else:
        out.append(_f("date", "Trust", "warn", "No visible or marked-up date.", "Show a published and updated date.", 2))
    host = urlparse(page.url).netloc
    ext = [h for h, _ in page.links if h.startswith("http") and urlparse(h).netloc and urlparse(h).netloc != host]
    if len(set(ext)) >= 2:
        out.append(_f("sources", "Trust", "pass", f"{len(set(ext))} outside sources are linked.", weight=2))
    else:
        out.append(_f("sources", "Trust", "warn", f"{len(set(ext))} outside source(s) linked.", "Link to the original source for each statistic.", 2))
    return out


def site_checks(robots_text, has_sitemap, has_llms):
    """robots_text may be None (no file found)."""
    out = []
    if robots_text is None:
        out.append(_f("robots", "Access", "info", "No robots.txt found. Crawlers will treat everything as allowed.", "Add one that lists your sitemap.", 1))
        groups, sitemaps = [], []
    else:
        groups, sitemaps = rb.parse(robots_text)
        closed_search = [b for b in rb.SEARCH_BOTS if rb.blocked(groups, b)]
        if closed_search:
            names = ", ".join(closed_search)
            out.append(_f("robots-search", "Access", "fail", f"robots.txt blocks AI search and answer crawlers: {names}.",
                          "Allow them unless you mean to stay out of AI answers and search results.", 3))
        else:
            out.append(_f("robots-search", "Access", "pass", "robots.txt does not block the AI search and answer crawlers checked.", weight=3))
        closed_train = [b for b in rb.TRAINING_BOTS if rb.blocked(groups, b)]
        if closed_train:
            out.append(_f("robots-training", "Access", "info",
                          "robots.txt blocks AI training crawlers: " + ", ".join(closed_train) + ". This is a policy choice and does not remove you from AI answers by itself.", "", 0))
    if sitemaps or has_sitemap:
        out.append(_f("sitemap", "Access", "pass", "A sitemap is available.", weight=1))
    else:
        out.append(_f("sitemap", "Access", "warn", "No sitemap found.", "Publish sitemap.xml and list it in robots.txt.", 1))
    out.append(_f("llms-txt", "Access", "info",
                  "llms.txt found." if has_llms else "No llms.txt. It is a proposed convention; no major AI tool has confirmed it uses it, so treat it as optional.", "", 0))
    return out


def score(findings):
    """Return (overall 0-100, {category: 0-100}). Pass=1, warn=0.5, fail=0; info is ignored."""
    totals, got = {}, {}
    for f in findings:
        if f.status == "info" or f.weight == 0:
            continue
        v = {"pass": 1.0, "warn": 0.5, "fail": 0.0}[f.status]
        totals[f.category] = totals.get(f.category, 0) + f.weight
        got[f.category] = got.get(f.category, 0) + f.weight * v
    cats = {c: round(100 * got[c] / totals[c]) for c in totals}
    all_t, all_g = sum(totals.values()), sum(got.values())
    return (round(100 * all_g / all_t) if all_t else 0), cats
