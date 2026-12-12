# GEO and SEO readiness audit: sample-site

These are readiness checks. No search engine or AI tool publishes its ranking or citation rules, so a good score does not promise a ranking or a citation.
Measure the result separately by testing the same buyer questions each month.

**Overall readiness: 80 out of 100**

| Area | Score |
|---|---|
| Access | 63 |
| Answers | 88 |
| Markup | 76 |
| Trust | 87 |
| Basics | 89 |

## Pages

| Page | Score | Fails | Warnings |
|---|---|---|---|
| https://fernhill.example/platform.html | 31 | 4 | 11 |
| https://fernhill.example/blog/crm-migration-checklist.html | 76 | 2 | 2 |
| https://fernhill.example/blog/duplicate-customer-records.html | 100 | 0 | 0 |
| https://fernhill.example/blog/duplicate-records-guide.html | 97 | 0 | 1 |
| https://fernhill.example/blog/what-is-data-quality.html | 97 | 0 | 1 |

## Site-wide

- **FAIL** robots.txt blocks AI search and answer crawlers: PerplexityBot. Fix: Allow them unless you mean to stay out of AI answers and search results.
- **INFO** robots.txt blocks AI training crawlers: GPTBot. This is a policy choice and does not remove you from AI answers by itself.
- **INFO** No llms.txt. It is a proposed convention; no major AI tool has confirmed it uses it, so treat it as optional.
- **PASS** A sitemap is available.

## https://fernhill.example/platform.html

- **FAIL** The page forbids snippets, so it cannot be quoted in results. Fix: Remove nosnippet or max-snippet:0 unless you mean to hide this page.
- **FAIL** Only 68 words are in the HTML. The content may load with JavaScript, which many crawlers do not run. Fix: Put the main text in the HTML the server sends, not only in scripts.
- **FAIL** No H2 or H3 subheadings, so there are no sections to quote. Fix: Break the page into sections with question headings.
- **FAIL** No structured data (JSON-LD). Fix: Add Article (or BlogPosting) markup, plus FAQPage if the page has a Q and A block.
- **WARN** No canonical link. Fix: Add <link rel=canonical> pointing at the preferred URL.
- **WARN** Title is 8 characters (aim for about 25 to 65). Fix: Rewrite it to say what the page answers.
- **WARN** No meta description. Fix: Write one or two sentences of 70 to 170 characters.
- **WARN** 2 H1 tags. Fix: Keep one H1 and make the others H2.
- **WARN** Heading levels skip 1 time(s), for example H2 straight to H4. Fix: Use H2, then H3, without gaps.
- **WARN** 2 of 2 images have no alt text. Fix: Describe each meaningful image in plain words.
- **WARN** Few quotable facts: needs a list or table and at least two specific numbers. Fix: Add a short list, a comparison table and sourced numbers.
- **WARN** Open Graph title or description is missing. Fix: Add og:title and og:description for link previews.
- **WARN** No named author. Fix: Show a real author with a role, and mark it up.
- **WARN** No visible or marked-up date. Fix: Show a published and updated date.
- **WARN** 0 outside source(s) linked. Fix: Link to the original source for each statistic.

## https://fernhill.example/blog/crm-migration-checklist.html

- **FAIL** Only 89 words are in the HTML. The content may load with JavaScript, which many crawlers do not run. Fix: Put the main text in the HTML the server sends, not only in scripts.
- **FAIL** No structured data (JSON-LD). Fix: Add Article (or BlogPosting) markup, plus FAQPage if the page has a Q and A block.
- **WARN** No subheading reads as a question. Fix: Rewrite subheadings as buyer questions, for example 'How do duplicate records happen?'
- **WARN** 0 outside source(s) linked. Fix: Link to the original source for each statistic.
- **PASS** No tag blocks indexing or quoting.
- **PASS** A canonical link is set.
- **PASS** Title is 56 characters.
- **PASS** Meta description length is fine.
- **PASS** Exactly one H1.
- **PASS** Headings step down in order.
- **PASS** 2 of 2 sections open with a short, direct answer.
- **PASS** The page has a list or table and specific numbers, which are easy to quote.
- **PASS** Open Graph title and description are set.
- **PASS** An author is named.
- **PASS** A publish or update date is present.

## https://fernhill.example/blog/duplicate-customer-records.html

- **PASS** No tag blocks indexing or quoting.
- **PASS** 329 words of text are in the HTML itself.
- **PASS** A canonical link is set.
- **PASS** Title is 55 characters.
- **PASS** Meta description length is fine.
- **PASS** Exactly one H1.
- **PASS** Headings step down in order.
- **PASS** 5 of 5 subheadings are questions.
- **PASS** 5 of 5 sections open with a short, direct answer.
- **PASS** The page has a list or table and specific numbers, which are easy to quote.
- **PASS** Structured data found: Article, FAQPage, Organization.
- **PASS** Article markup has headline, date and author.
- **PASS** FAQ markup has 2 complete question and answer pair(s).
- **PASS** Open Graph title and description are set.
- **PASS** An author is named.
- **PASS** A publish or update date is present.
- **PASS** 2 outside sources are linked.

## https://fernhill.example/blog/duplicate-records-guide.html

- **WARN** Only 128 words are in the HTML. Thin pages are harder to quote. Fix: Add the substance: definitions, steps, numbers, a short FAQ.
- **PASS** No tag blocks indexing or quoting.
- **PASS** A canonical link is set.
- **PASS** Title is 50 characters.
- **PASS** Meta description length is fine.
- **PASS** Exactly one H1.
- **PASS** Headings step down in order.
- **PASS** 2 of 2 subheadings are questions.
- **PASS** 2 of 2 sections open with a short, direct answer.
- **PASS** The page has a list or table and specific numbers, which are easy to quote.
- **PASS** Structured data found: Article.
- **PASS** Article markup has headline, date and author.
- **PASS** Open Graph title and description are set.
- **PASS** An author is named.
- **PASS** A publish or update date is present.
- **PASS** 2 outside sources are linked.

## https://fernhill.example/blog/what-is-data-quality.html

- **WARN** Only 134 words are in the HTML. Thin pages are harder to quote. Fix: Add the substance: definitions, steps, numbers, a short FAQ.
- **PASS** No tag blocks indexing or quoting.
- **PASS** A canonical link is set.
- **PASS** Title is 49 characters.
- **PASS** Meta description length is fine.
- **PASS** Exactly one H1.
- **PASS** Headings step down in order.
- **PASS** 2 of 2 subheadings are questions.
- **PASS** 2 of 2 sections open with a short, direct answer.
- **PASS** The page has a list or table and specific numbers, which are easy to quote.
- **PASS** Structured data found: Article.
- **PASS** Article markup has headline, date and author.
- **PASS** Open Graph title and description are set.
- **PASS** An author is named.
- **PASS** A publish or update date is present.
- **PASS** 2 outside sources are linked.

## Fix first

1. **nosnippet** (FAIL): Remove nosnippet or max-snippet:0 unless you mean to hide this page.
2. **schema** (FAIL): Add Article (or BlogPosting) markup, plus FAQPage if the page has a Q and A block.
3. **robots-search** (FAIL): Allow them unless you mean to stay out of AI answers and search results.
4. **text-in-html** (FAIL): Put the main text in the HTML the server sends, not only in scripts.
5. **question-headings** (FAIL): Break the page into sections with question headings.
6. **title** (WARN): Rewrite it to say what the page answers.
7. **h1** (WARN): Keep one H1 and make the others H2.
8. **quotable** (WARN): Add a short list, a comparison table and sourced numbers.
