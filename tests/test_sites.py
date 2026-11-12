"""Static checks over sites/. Run with: python3 -m unittest discover -s tests
Stdlib only; the inline-script syntax check also needs `node` on PATH.
"""
import glob
import hashlib
import html.parser
import os
import re
import subprocess
import tempfile
import unittest
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = os.path.join(ROOT, "sites")
PAGES = sorted(glob.glob(os.path.join(SITES, "**", "*.html"), recursive=True))
FIVE_MACHINES = sorted(glob.glob(os.path.join(SITES, "*", "index.html")))
FIGURE_START = "(function (document) {\n"


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def url_path(page):
    return "/" + os.path.relpath(page, SITES).replace(os.sep, "/")


class Collect(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs, self.scripts, self._script = [], [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.refs += [a[k] for k in ("href", "src") if a.get(k)]
        if tag == "script":
            self._script = [a.get("type") == "module", ""]

    def handle_data(self, data):
        if self._script is not None:
            self._script[1] += data

    def handle_endtag(self, tag):
        if tag == "script" and self._script is not None:
            self.scripts.append(tuple(self._script))
            self._script = None


def parse(page):
    c = Collect()
    c.feed(read(page))
    return c


def local_target(base, ref):
    """Map a reference to a file under sites/, or None when it is not a local file link."""
    u = urllib.parse.urlsplit(urllib.parse.urljoin("https://site.test" + base, ref))
    if u.netloc != "site.test":
        return None
    p = urllib.parse.unquote(u.path)
    parts = [x for x in p.split("/") if x] + (["index.html"] if p.endswith("/") else [])
    return os.path.join(SITES, *parts)


class Links(unittest.TestCase):
    def check(self, page, base):
        for ref in parse(page).refs:
            if ref.startswith(("#", "mailto:", "data:", "javascript:")):
                continue
            target = local_target(base, ref)
            if target is not None:
                self.assertTrue(os.path.isfile(target), f"{url_path(page)} at {base}: {ref} -> {target}")

    def test_every_local_link_resolves(self):
        for page in PAGES:
            self.check(page, url_path(page))

    def test_404_links_resolve_at_a_nested_missing_url(self):
        # GitHub Pages serves 404.html at whatever URL was missing, e.g. /brd/typo/x
        self.check(os.path.join(SITES, "404.html"), "/brd/typo/x")


class Scripts(unittest.TestCase):
    def test_inline_scripts_parse(self):
        with tempfile.TemporaryDirectory() as tmp:
            n = 0
            for page in PAGES:
                for i, (module, code) in enumerate(parse(page).scripts):
                    f = os.path.join(tmp, f"{n}.{'mjs' if module else 'js'}")
                    with open(f, "w", encoding="utf-8") as fh:
                        fh.write(code)
                    r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
                    self.assertEqual(r.returncode, 0, f"{url_path(page)} script {i}: {r.stderr}")
                    n += 1
            self.assertGreaterEqual(n, 10)

    def test_getElementById_targets_exist(self):
        for page in PAGES:
            s = read(page)
            ids = set(re.findall(r'\bid="([^"]+)"', s))
            for target in set(re.findall(r'getElementById\(["\']([^"\']+)["\']\)', s)):
                self.assertIn(target, ids, f"{url_path(page)}: getElementById({target!r})")


class FiveMachines(unittest.TestCase):
    """The six Five Machines pages each inline the same engine (their generator is not in this repo)."""

    def test_engine_copies_identical(self):
        digests = {}
        for page in FIVE_MACHINES:
            s = read(page)
            start = s.index('<script type="module">')
            end = s.rindex("\n// ", start, s.index(FIGURE_START, start))  # stop before the first figure's title comment
            digests[url_path(page)] = hashlib.sha256(s[start:end].encode()).hexdigest()
        self.assertEqual(len(FIVE_MACHINES), 6)
        self.assertEqual(len(set(digests.values())), 1, digests)

    def test_each_figure_skips_a_missing_section(self):
        # One figure throwing on a null root would stop every later figure in the shared script.
        for page in FIVE_MACHINES:
            s = read(page)
            self.assertEqual(s.count(FIGURE_START), 5, url_path(page))
            self.assertEqual(s.count(FIGURE_START + "if (!document) return;"), 5, url_path(page))


if __name__ == "__main__":
    unittest.main()
