"""Audit a content strategy, not just single pages.

Inputs
- the pages (a folder of HTML, or fetched URLs) and their readiness scores from checks.py
- questions.csv: the buyer questions you want to be found for (question, stage, priority)
- inventory.csv (optional): your published pieces, the same columns the Content Strategy Assistant uses
  (url, title, stage, publish_date, visits, conversions, promotion_spend, channel)

What it finds: which buyer questions have a page, which have two pages competing for the same question,
which pages are stale or have no internal links pointing at them, whether the funnel stages are balanced,
and which covered pages are not yet ready to be quoted.

Matching is by shared words in each page's title and headings. It is a heuristic: read the matches, do not trust them blindly."""
import csv
import re
from datetime import date, datetime
from urllib.parse import urljoin, urlparse

from . import checks

STOP = set("a an the and or of to in on for with your you how what why when which who is are do does can should will it its be by at as from this that our we i about into without".split())
STAGES = {"tofu": "Top", "top": "Top", "awareness": "Top", "mofu": "Middle", "middle": "Middle", "consideration": "Middle",
          "bofu": "Bottom", "bottom": "Bottom", "decision": "Bottom"}
PRIORITY = {"high": 3, "medium": 2, "low": 1}


def tokens(text):
    out = set()
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP or len(w) < 2:
            continue
        if w.endswith("ies") and len(w) > 4:
            w = w[:-3] + "y"
        elif w.endswith("s") and len(w) > 3 and not w.endswith("ss"):
            w = w[:-1]
        for suffix in ("ation", "ate"):  # migrate and migration meet at "migr"
            if w.endswith(suffix) and len(w) - len(suffix) >= 4:
                w = w[: -len(suffix)]
                break
        out.add(w)
    return out


def stage_of(text):
    return STAGES.get((text or "").strip().lower(), "")


def path_of(url):
    p = urlparse(url).path.rstrip("/")
    return p or "/"


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _page_date(page, inv_row):
    for node in page.schema_nodes("Article") + page.schema_nodes("BlogPosting"):
        for k in ("dateModified", "datePublished"):
            if node.get(k):
                return _d(node[k])
    d = _d((inv_row or {}).get("publish_date", ""))
    return d


def _d(s):
    try:
        return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def analyze(pages, page_findings, questions, inventory=None, as_of=None):
    """pages: list of parse.Page. page_findings: {url: [Finding]}. Returns a dict for the report."""
    as_of = as_of or date.today()
    inv = {path_of(r["url"]): r for r in (inventory or []) if r.get("url")}
    info = {}
    for p in pages:
        score = checks.score(page_findings[p.url])[0]
        row = inv.get(path_of(p.url))
        heads = [t for lvl, t in p.headings() if lvl <= 3]
        info[p.url] = {
            "page": p, "score": score, "row": row,
            "title": p.title.strip() or (heads[0] if heads else p.url),
            "tokens": tokens(" ".join([p.title] + heads)),
            "heads": [tokens(h) for h in heads] + [tokens(p.title)],
            "date": _page_date(p, row),
            "stage": stage_of((row or {}).get("stage", "")),
            "visits": _num((row or {}).get("visits")),
        }
    # internal links
    inbound = {u: 0 for u in info}
    by_path = {path_of(u): u for u in info}
    for u, i in info.items():
        seen = set()
        for href, _ in i["page"].links:
            if href.startswith(("#", "mailto:", "tel:")):
                continue
            target = by_path.get(path_of(urljoin(u, href)))
            if target and target != u and target not in seen:
                seen.add(target)
                inbound[target] += 1

    results = []
    for q in questions:
        qt = tokens(q["question"])
        if not qt:
            continue
        scored = []
        for u, i in info.items():
            overlap = len(qt & i["tokens"]) / len(qt)
            best_head = max((len(qt & h) / len(qt) for h in i["heads"]), default=0)
            scored.append((0.5 * overlap + 0.5 * best_head, overlap, best_head, u))
        scored.sort(reverse=True)
        strong = [s for s in scored if s[1] >= 0.8 and s[2] >= 0.7]
        partial = [s for s in scored if s[1] >= 0.5]
        if strong:
            status, best = "Covered", strong[0][3]
        elif partial:
            status, best = "Partial", partial[0][3]
        else:
            status, best = "Gap", None
        results.append({
            "question": q["question"], "stage": stage_of(q.get("stage")) or "Unlabelled",
            "priority": (q.get("priority") or "medium").strip().lower(), "status": status, "best": best,
            "competing": [s[3] for s in strong[1:]],
        })

    stale = [u for u, i in info.items() if i["date"] and (as_of - i["date"]).days > 365]
    undated = [u for u, i in info.items() if not i["date"]]
    orphans = [u for u in info if inbound[u] == 0 and len(info) > 1]
    stage_counts = {}
    for s in ("Top", "Middle", "Bottom"):
        stage_counts[s] = {
            "pages": sum(1 for i in info.values() if i["stage"] == s),
            "questions": sum(1 for r in results if r["stage"] == s),
            "covered": sum(1 for r in results if r["stage"] == s and r["status"] == "Covered"),
        }
    return {"info": info, "inbound": inbound, "results": results, "stale": stale, "undated": undated,
            "orphans": orphans, "stages": stage_counts, "as_of": as_of}


def _num(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def render(a, label):
    info, res = a["info"], a["results"]
    n = len(res) or 1
    cov = sum(r["status"] == "Covered" for r in res)
    par = sum(r["status"] == "Partial" for r in res)
    gap = sum(r["status"] == "Gap" for r in res)
    avg = round(sum(i["score"] for i in info.values()) / len(info)) if info else 0
    short = lambda u: u.split("//", 1)[-1].split("/", 1)[-1] or u
    L = [f"# Content strategy audit for SEO and GEO: {label}", "",
         "This looks at the whole content plan, not one page: which buyer questions have a page, whether pages compete, and whether the pages you have are ready to be quoted.",
         "Matching uses shared words in titles and headings, so read the matches. No search engine or AI tool publishes its ranking or citation rules; this is a readiness view, not a ranking forecast.", "",
         "## Summary", "",
         f"- Buyer questions: {len(res)}. Covered {cov}, partly covered {par}, no page {gap}.",
         f"- Pages audited: {len(info)}. Average readiness score {avg} out of 100.",
         f"- Stale pages (over a year since last update, as of {a['as_of']}): {len(a['stale'])}. Pages with no date: {len(a['undated'])}.",
         f"- Pages with no internal links pointing at them: {len(a['orphans'])}.",
         f"- Questions with two or more competing pages: {sum(1 for r in res if r['competing'])}.", "",
         "## Funnel balance", "", "| Stage | Pages | Questions | Covered |", "|---|---|---|---|"]
    for s, c in a["stages"].items():
        L.append(f"| {s} | {c['pages']} | {c['questions']} | {c['covered']} |")
    L += ["", "## Question coverage", "", "| Question | Stage | Priority | Status | Best page | Page readiness |", "|---|---|---|---|---|---|"]
    for r in sorted(res, key=lambda r: ({"Gap": 0, "Partial": 1, "Covered": 2}[r["status"]], -PRIORITY.get(r["priority"], 2))):
        b = r["best"]
        L.append(f"| {r['question']} | {r['stage']} | {r['priority']} | {r['status']} | {short(b) if b else '-'} | {info[b]['score'] if b else '-'} |")
    L += ["", "## Pages", "", "| Page | Readiness | Stage | Last updated | Inbound links | Visits |", "|---|---|---|---|---|---|"]
    for u, i in sorted(info.items(), key=lambda kv: kv[1]["score"]):
        L.append(f"| {short(u)} | {i['score']} | {i['stage'] or '-'} | {i['date'] or 'none'} | {a['inbound'][u]} | {int(i['visits']) if i['visits'] else '-'} |")

    act = []
    for r in sorted(res, key=lambda r: -PRIORITY.get(r["priority"], 2)):
        if r["status"] == "Gap":
            act.append(f"**Write a page** that answers \"{r['question']}\" ({r['stage']}, {r['priority']} priority). Open with a one or two sentence direct answer.")
        elif r["status"] == "Partial":
            act.append(f"**Add a section** to {short(r['best'])} that answers \"{r['question']}\" as its own question heading.")
    for r in res:
        if r["competing"]:
            names = ", ".join(short(x) for x in [r["best"]] + r["competing"])
            act.append(f"**Merge or differentiate** pages that compete for \"{r['question']}\": {names}. Keep one as the main answer and link the others to it.")
    for u, i in sorted(info.items(), key=lambda kv: kv[1]["score"]):
        if i["score"] < 80 and any(r["best"] == u and r["status"] == "Covered" for r in res):
            act.append(f"**Fix before promoting:** {short(u)} answers a target question but scores {i['score']}. Run the page audit and fix the red items first.")
    for u in a["stale"]:
        act.append(f"**Refresh** {short(u)}: last updated {info[u]['date']}. Update facts and numbers, then change the date.")
    for u in a["orphans"]:
        act.append(f"**Link to** {short(u)} from related pages. Nothing points at it.")
    L += ["", "## Do next", ""]
    L += [f"{k}. {t}" for k, t in enumerate(act[:12], 1)] or ["Nothing to do."]
    L += ["", "Measure the result separately: test the same buyer questions each month in ChatGPT, Perplexity, Google AI Overviews, Claude and Microsoft Copilot, and log what happens (see the citation log in the Content Strategy Assistant).", ""]
    return "\n".join(L)
