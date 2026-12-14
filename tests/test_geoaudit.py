import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import date  # noqa: E402

from geoaudit import checks, cli, fetch, parse, robots, strategy  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
SAMPLE = os.path.join(ROOT, "sample-site")


def page(name):
    pages = dict(fetch.from_folder(SAMPLE)[0])
    return parse.Page("https://fernhill.example/" + name, pages["https://fernhill.example/" + name])


def status(findings, id_):
    return [f.status for f in findings if f.id == id_]


class Parse(unittest.TestCase):
    def test_reads_structure(self):
        p = page("blog/duplicate-customer-records.html")
        self.assertEqual(len([1 for l, _ in p.headings() if l == 1]), 1)
        self.assertIn("Article", p.schema_types())
        self.assertIn("FAQPage", p.schema_types())
        self.assertEqual(p.jsonld_errors, 0)

    def test_script_text_is_not_counted(self):
        p = parse.Page("u", "<html><body><h1>Hi</h1><script>var secret='x y z';</script><p>Hello world</p></body></html>")
        self.assertNotIn("secret", p.text)

    def test_bad_json_ld_is_counted(self):
        p = parse.Page("u", '<script type="application/ld+json">{bad</script>')
        self.assertEqual(p.jsonld_errors, 1)


class Robots(unittest.TestCase):
    def test_blocks_named_bot(self):
        g, _ = robots.parse("User-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n")
        self.assertTrue(robots.blocked(g, "GPTBot"))
        self.assertFalse(robots.blocked(g, "PerplexityBot"))

    def test_wildcard_block_covers_everyone(self):
        g, _ = robots.parse("User-agent: *\nDisallow: /\n")
        self.assertTrue(robots.blocked(g, "OAI-SearchBot"))

    def test_allow_root_wins(self):
        g, _ = robots.parse("User-agent: *\nDisallow: /\nAllow: /\n")
        self.assertFalse(robots.blocked(g, "OAI-SearchBot"))

    def test_sitemap_and_grouped_agents(self):
        g, s = robots.parse("User-agent: A\nUser-agent: B\nDisallow: /\nSitemap: https://x/s.xml\n")
        self.assertTrue(robots.blocked(g, "B"))
        self.assertEqual(s, ["https://x/s.xml"])


class PageChecks(unittest.TestCase):
    def test_good_page_scores_high(self):
        f = checks.page_checks(page("blog/duplicate-customer-records.html"))
        self.assertEqual([x for x in f if x.status == "fail"], [])
        self.assertGreaterEqual(checks.score(f)[0], 95)

    def test_weak_page_fails_the_big_things(self):
        f = checks.page_checks(page("platform.html"))
        for id_ in ("nosnippet", "schema", "text-in-html", "question-headings"):
            self.assertIn("fail", status(f, id_), id_)
        self.assertLess(checks.score(f)[0], 45)

    def test_noindex_is_a_fail(self):
        p = parse.Page("https://a.example/x", '<meta name="robots" content="noindex"><h1>T</h1>')
        self.assertIn("fail", status(checks.page_checks(p), "noindex"))

    def test_years_are_not_counted_as_stats(self):
        p = parse.Page("https://a.example/x", "<h1>T</h1><ul><li>a</li></ul><p>In 2026 and 2025 we wrote this.</p>")
        self.assertIn("warn", status(checks.page_checks(p), "quotable"))

    def test_bad_faq_markup_warns(self):
        html = '<script type="application/ld+json">{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Q"}]}</script>'
        self.assertIn("warn", status(checks.page_checks(parse.Page("u", html)), "faq-markup"))


class SiteChecks(unittest.TestCase):
    def test_sample_site_findings(self):
        _, r, sm, llms = fetch.from_folder(SAMPLE)
        f = checks.site_checks(r, sm, llms)
        self.assertIn("fail", status(f, "robots-search"))   # PerplexityBot blocked
        self.assertIn("info", status(f, "robots-training"))  # GPTBot blocked: a choice, not a fail
        self.assertIn("pass", status(f, "sitemap"))
        self.assertIn("info", status(f, "llms-txt"))

    def test_no_robots_file_is_info_not_fail(self):
        self.assertIn("info", status(checks.site_checks(None, False, False), "robots"))

    def test_info_does_not_change_score(self):
        f = [checks.Finding("a", "Access", "pass", "m", "", 2), checks.Finding("b", "Access", "info", "m", "", 0)]
        self.assertEqual(checks.score(f)[0], 100)


class Report(unittest.TestCase):
    def test_report_has_scores_and_fix_list(self):
        text = cli.audit(folder=SAMPLE)
        self.assertIn("Overall readiness", text)
        self.assertIn("## Fix first", text)
        self.assertIn("does not promise a ranking or a citation", text)


DATA = os.path.join(ROOT, "sample-data")


def strat():
    pages = [parse.Page(u, h) for u, h in fetch.from_folder(SAMPLE)[0]]
    findings = {p.url: checks.page_checks(p) for p in pages}
    q = strategy.read_csv(os.path.join(DATA, "questions.csv"))
    inv = strategy.read_csv(os.path.join(DATA, "inventory.csv"))
    return strategy.analyze(pages, findings, q, inv, date(2026, 12, 12))


class Strategy(unittest.TestCase):
    def test_tokens_drop_stop_words_and_plurals(self):
        self.assertEqual(strategy.tokens("How do the records work?"), {"record", "work"})

    def test_migrate_and_migration_match(self):
        self.assertEqual(strategy.tokens("migrate"), strategy.tokens("migration"))

    def test_statuses(self):
        res = {r["question"]: r for r in strat()["results"]}
        self.assertEqual(res["How do you find duplicate customer records in your CRM?"]["status"], "Covered")
        self.assertEqual(res["How much do duplicate records cost a B2B company?"]["status"], "Gap")
        self.assertEqual(res["How do you choose a data matching tool?"]["status"], "Gap")

    def test_competing_pages_are_flagged(self):
        res = {r["question"]: r for r in strat()["results"]}
        self.assertTrue(res["How do you find duplicate customer records in your CRM?"]["competing"])

    def test_stale_and_orphan_pages(self):
        a = strat()
        self.assertTrue(any("what-is-data-quality" in u for u in a["stale"]))
        self.assertTrue(any("crm-migration-checklist" in u for u in a["orphans"]))

    def test_report_lists_actions(self):
        text = strategy.render(strat(), "sample")
        self.assertIn("## Do next", text)
        self.assertIn("Write a page", text)
        self.assertIn("Merge or differentiate", text)

    def test_cli_strategy_runs(self):
        text = cli.audit_strategy(SAMPLE, os.path.join(DATA, "questions.csv"), os.path.join(DATA, "inventory.csv"), date(2026, 12, 12))
        self.assertIn("Question coverage", text)


class CJK(unittest.TestCase):
    def test_chinese_text_is_counted_by_characters(self):
        from geoaudit.parse import word_count
        self.assertGreater(word_count("我最近在用AI搭一套做营销的工具" * 40), 200)
        self.assertEqual(word_count("one two three"), 3)

    def test_chinese_question_headings_are_recognized(self):
        from geoaudit.checks import QUESTION_CJK
        self.assertTrue(QUESTION_CJK.search("怎么写一份美国简历"))
        self.assertTrue(QUESTION_CJK.search("简历要不要写summary？"))
        self.assertFalse(QUESTION_CJK.search("我的求职经历"))


class Hygiene(unittest.TestCase):
    def test_no_private_names(self):
        banned = [w[::-1] for w in ("nolispe", "tramlaw", "citambup", "ratsuen")] + ["rachel", "@gmail"]
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "output")]
            for n in files:
                if n.endswith((".pyc", ".DS_Store")) or n == "LICENSE":
                    continue
                with open(os.path.join(base, n), encoding="utf-8", errors="ignore") as fh:
                    text = fh.read().lower()
                for w in banned:
                    if w == "rachel" and n == "README.md":
                        continue  # the README links to the author's GitHub account
                    if w in text and n != "test_geoaudit.py":
                        self.fail(f"{w!r} found in {n}")


if __name__ == "__main__":
    unittest.main()
