"""Read one HTML page into the parts the checks need."""
import json
import re
from html.parser import HTMLParser

SKIP = {"script", "style", "noscript", "template", "svg"}
BLOCKS = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "table"}


CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\u3040-\u30ff\uac00-\ud7af]")


def word_count(text):
    """Words for spaced languages; for Chinese, Japanese and Korean, about 1.7 characters make a word."""
    cjk = len(CJK.findall(text))
    return len(CJK.sub(" ", text).split()) + round(cjk / 1.7)


class Page:
    def __init__(self, url, html):
        self.url = url
        self.title = ""
        self.meta = {}          # name or property -> content (lower-cased keys)
        self.canonical = ""
        self.blocks = []        # (tag, text) in page order
        self.jsonld_raw = []
        self.links = []         # (href, text)
        self.images = []        # alt text, "" when missing
        self.has_time_tag = False
        self.lang = ""
        self.lists = 0
        self.tables = 0
        _Reader(self).feed(html)
        self.jsonld = []
        self.jsonld_errors = 0
        for raw in self.jsonld_raw:
            try:
                self.jsonld.append(json.loads(raw))
            except ValueError:
                self.jsonld_errors += 1

    @property
    def text(self):
        return " ".join(t for _, t in self.blocks)

    @property
    def words(self):
        return word_count(self.text)

    def headings(self):
        return [(int(t[1]), x) for t, x in self.blocks if re.fullmatch(r"h[1-6]", t)]

    def schema_types(self):
        types = set()

        def walk(node):
            if isinstance(node, dict):
                t = node.get("@type")
                if isinstance(t, str):
                    types.add(t)
                elif isinstance(t, list):
                    types.update(x for x in t if isinstance(x, str))
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
        walk(self.jsonld)
        return types

    def schema_nodes(self, type_name):
        found = []

        def walk(node):
            if isinstance(node, dict):
                t = node.get("@type")
                ts = [t] if isinstance(t, str) else (t or [])
                if type_name in ts:
                    found.append(node)
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
        walk(self.jsonld)
        return found


class _Reader(HTMLParser):
    def __init__(self, page):
        super().__init__(convert_charrefs=True)
        self.p = page
        self.skip = 0
        self.in_title = False
        self.in_ld = False
        self.ld = []
        self.cur = None
        self.buf = []
        self.href = None
        self.atext = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.p.lang = a.get("lang", "")
        if tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self.in_ld = True
            self.ld = []
            return
        if tag in SKIP:
            self.skip += 1
            return
        if tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.p.meta[key] = a.get("content", "")
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.p.canonical = a.get("href", "")
        elif tag == "img":
            self.p.images.append(a.get("alt", "").strip())
        elif tag == "time":
            self.p.has_time_tag = True
        elif tag == "a":
            self.href = a.get("href", "")
            self.atext = []
        elif tag in ("ul", "ol"):
            self.p.lists += 1
        if tag == "table":
            self.p.tables += 1
        if tag in BLOCKS and self.cur is None:
            self.cur = tag
            self.buf = []

    def handle_endtag(self, tag):
        if tag == "script" and self.in_ld:
            self.in_ld = False
            self.p.jsonld_raw.append("".join(self.ld))
            return
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
            return
        if tag == "title":
            self.in_title = False
        elif tag == "a" and self.href is not None:
            self.p.links.append((self.href, " ".join("".join(self.atext).split())))
            self.href = None
        if tag == self.cur:
            text = " ".join("".join(self.buf).split())
            if text:
                self.p.blocks.append((tag, text))
            self.cur = None

    def handle_data(self, data):
        if self.in_ld:
            self.ld.append(data)
            return
        if self.skip:
            return
        if self.in_title:
            self.p.title += data
        if self.cur is not None:
            self.buf.append(data)
        if self.href is not None:
            self.atext.append(data)
