"""Get pages: from a local folder (the sample site) or from URLs the user owns or has permission to audit."""
import os
import time
import urllib.error
import urllib.request
from urllib.parse import urljoin, urlparse

from . import robots as rb

UA = "geoaudit/0.1 (readiness audit; contact the site owner who ran it)"


def from_folder(folder, base="https://fernhill.example/"):
    """Return (pages, robots_text, has_sitemap, has_llms). pages = [(url, html)]."""
    pages = []
    for root, _, files in os.walk(folder):
        for name in sorted(files):
            if name.endswith(".html"):
                path = os.path.join(root, name)
                rel = os.path.relpath(path, folder).replace(os.sep, "/")
                with open(path, encoding="utf-8") as fh:
                    pages.append((base.rstrip("/") + "/" + rel, fh.read()))

    def read(n):
        p = os.path.join(folder, n)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                return fh.read()
        return None
    return pages, read("robots.txt"), os.path.exists(os.path.join(folder, "sitemap.xml")), os.path.exists(os.path.join(folder, "llms.txt"))


def _get(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "replace")
    except (urllib.error.URLError, ValueError, OSError):
        return None


def from_urls(urls, delay=2.0):
    """Fetch each URL slowly, and only if the site's robots.txt allows it for this tool."""
    origin = "{0.scheme}://{0.netloc}".format(urlparse(urls[0]))
    robots_text = _get(urljoin(origin, "/robots.txt"))
    groups = rb.parse(robots_text)[0] if robots_text else []
    pages = []
    for u in urls:
        if groups and rb.blocked(groups, "geoaudit"):
            raise SystemExit(f"robots.txt at {origin} disallows crawling. Not fetching {u}.")
        html = _get(u)
        if html is not None:
            pages.append((u, html))
        time.sleep(delay)
    return pages, robots_text, _get(urljoin(origin, "/sitemap.xml")) is not None, _get(urljoin(origin, "/llms.txt")) is not None
