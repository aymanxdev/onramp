"""Link rules in validate.py: https only, allowed hosts, and surface.openUrl is checked too."""
import copy
import importlib.util
import unittest
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


def load_validator():
    spec = importlib.util.spec_from_file_location("validate_mod", HERE / "validate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V = load_validator()
CATALOGUE = yaml.safe_load((HERE / "catalogue.yaml").read_text(encoding="utf-8"))


def problems_for(mutate):
    cat = copy.deepcopy(CATALOGUE)
    mutate(cat)
    return V.validate(cat, []).items


def surface_with_open_url(cat):
    return next(s for s in cat["surfaces"] if s.get("openUrl"))


class CheckUrlTests(unittest.TestCase):
    def check(self, url, field="officialUrl"):
        problems = V.Problems()
        V.check_url(problems, "x", url, field)
        return problems.items

    def test_https_on_allowed_host_passes(self):
        self.assertEqual(self.check("https://support.claude.com/en/articles/1"), [])

    def test_http_is_rejected(self):
        self.assertTrue(any("https" in p for p in self.check("http://claude.com")))

    def test_other_schemes_are_rejected(self):
        for url in ("javascript:alert(1)", "data:text/html,x", "ftp://claude.com"):
            self.assertTrue(self.check(url), url)

    def test_other_host_is_rejected(self):
        self.assertTrue(any("host not allowed" in p for p in self.check("https://evil.example/x")))

    def test_message_names_the_field(self):
        self.assertTrue(any("openUrl" in p for p in self.check("", "openUrl")))


class CatalogueLinkTests(unittest.TestCase):
    def test_current_catalogue_has_no_problems_for_links(self):
        self.assertEqual([p for p in problems_for(lambda c: None) if "Url" in p or "href" in p], [])

    def test_open_url_on_another_host_fails(self):
        def mutate(cat):
            surface_with_open_url(cat)["openUrl"] = "https://evil.example/open"

        self.assertTrue(any("openUrl host not allowed" in p for p in problems_for(mutate)))

    def test_open_url_over_http_fails(self):
        def mutate(cat):
            surface_with_open_url(cat)["openUrl"] = "http://claude.ai"

        self.assertTrue(any("openUrl must be an https URL" in p for p in problems_for(mutate)))

    def test_open_url_javascript_fails(self):
        def mutate(cat):
            surface_with_open_url(cat)["openUrl"] = "javascript:alert(1)"

        self.assertTrue(any("openUrl" in p for p in problems_for(mutate)))

    def test_official_url_over_http_fails(self):
        def mutate(cat):
            cat["surfaces"][0]["officialUrl"] = "http://claude.com"

        self.assertTrue(any("officialUrl must be an https URL" in p for p in problems_for(mutate)))


if __name__ == "__main__":
    unittest.main()
