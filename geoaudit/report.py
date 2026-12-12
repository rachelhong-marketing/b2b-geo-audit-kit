"""Write the audit as a plain markdown report."""
from . import checks

ICON = {"pass": "PASS", "warn": "WARN", "fail": "FAIL", "info": "INFO"}


def render(site_findings, pages_findings, label):
    lines = [f"# GEO and SEO readiness audit: {label}", ""]
    lines += ["These are readiness checks. No search engine or AI tool publishes its ranking or citation rules, so a good score does not promise a ranking or a citation.",
              "Measure the result separately by testing the same buyer questions each month.", ""]
    all_f = list(site_findings)
    for _, f in pages_findings:
        all_f += f
    overall, cats = checks.score(all_f)
    lines += [f"**Overall readiness: {overall} out of 100**", "", "| Area | Score |", "|---|---|"]
    for c in checks.CATEGORIES:
        if c in cats:
            lines.append(f"| {c} | {cats[c]} |")
    lines += ["", "## Pages", "", "| Page | Score | Fails | Warnings |", "|---|---|---|---|"]
    for url, f in pages_findings:
        s, _ = checks.score(f)
        lines.append(f"| {url} | {s} | {sum(x.status == 'fail' for x in f)} | {sum(x.status == 'warn' for x in f)} |")
    lines += ["", "## Site-wide", ""]
    lines += _list(site_findings)
    for url, f in pages_findings:
        lines += ["", f"## {url}", ""]
        lines += _list(f)
    todo = sorted((x for _, f in pages_findings for x in f if x.status in ("fail", "warn") and x.fix),
                  key=lambda x: (x.status != "fail", -x.weight))
    todo += sorted((x for x in site_findings if x.status in ("fail", "warn") and x.fix), key=lambda x: (x.status != "fail", -x.weight))
    seen, top = set(), []
    for x in sorted(todo, key=lambda x: (x.status != "fail", -x.weight)):
        if x.id not in seen:
            seen.add(x.id)
            top.append(x)
    lines += ["", "## Fix first", ""]
    lines += [f"{i}. **{x.id}** ({ICON[x.status]}): {x.fix}" for i, x in enumerate(top[:8], 1)] or ["Nothing to fix."]
    return "\n".join(lines) + "\n"


def _list(findings):
    order = {"fail": 0, "warn": 1, "info": 2, "pass": 3}
    out = []
    for f in sorted(findings, key=lambda x: order[x.status]):
        out.append(f"- **{ICON[f.status]}** {f.message}" + (f" Fix: {f.fix}" if f.fix and f.status in ("fail", "warn") else ""))
    return out
