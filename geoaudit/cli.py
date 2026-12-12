import argparse
import os
import sys

from datetime import date

from . import checks, fetch, parse, report, strategy


def audit(folder=None, urls=None, base=None):
    if folder:
        pages, robots_text, sitemap, llms = fetch.from_folder(folder, base) if base else fetch.from_folder(folder)
        label = os.path.basename(os.path.normpath(folder))
    else:
        pages, robots_text, sitemap, llms = fetch.from_urls(urls)
        label = urls[0].split("/")[2]
    if not pages:
        raise SystemExit("No pages found.")
    site = checks.site_checks(robots_text, sitemap, llms)
    per_page = [(u, checks.page_checks(parse.Page(u, h))) for u, h in pages]
    return report.render(site, per_page, label)


def audit_strategy(folder, questions_csv, inventory_csv=None, as_of=None):
    pages, robots_text, sitemap, llms = fetch.from_folder(folder)
    if not pages:
        raise SystemExit("No pages found.")
    parsed = [parse.Page(u, h) for u, h in pages]
    findings = {p.url: checks.page_checks(p) for p in parsed}
    questions = strategy.read_csv(questions_csv)
    inventory = strategy.read_csv(inventory_csv) if inventory_csv else None
    a = strategy.analyze(parsed, findings, questions, inventory, as_of)
    return strategy.render(a, os.path.basename(os.path.normpath(folder)))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="geoaudit", description="GEO and SEO readiness audit for B2B web pages.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("audit", help="audit a folder of HTML files, or URLs you have permission to audit")
    a.add_argument("target", nargs="+", help="a folder, or one or more https URLs on the same site")
    a.add_argument("--base-url", help="for a folder: the live address the folder is published at, so links are read correctly")
    a.add_argument("--out", help="write the report to this file")
    st = sub.add_parser("strategy", help="audit the content strategy: question coverage, competing pages, stale pages, funnel balance")
    st.add_argument("folder", help="a folder of HTML files")
    st.add_argument("--questions", required=True, help="CSV with columns question, stage, priority")
    st.add_argument("--inventory", help="CSV of published pieces (url, title, stage, publish_date, visits, conversions, ...)")
    st.add_argument("--as-of", help="date for the freshness check, YYYY-MM-DD (default today)")
    st.add_argument("--out", help="write the report to this file")
    args = ap.parse_args(argv)
    if args.cmd == "strategy":
        as_of = date.fromisoformat(args.as_of) if args.as_of else None
        text = audit_strategy(args.folder, args.questions, args.inventory, as_of)
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(text)
            print(f"Wrote {args.out}")
        else:
            sys.stdout.write(text)
        return
    if args.cmd == "audit":
        t = args.target
        text = audit(folder=t[0], base=args.base_url) if os.path.isdir(t[0]) else audit(urls=t)
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(text)
            print(f"Wrote {args.out}")
        else:
            sys.stdout.write(text)
