"""Parser, fetch-error and sources.yaml tests. No network: fixtures only.
Run with: python -m unittest discover pipeline/weekly_update"""
import importlib.util
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from weekly_update import sources as S  # noqa: E402
from weekly_update.htmltree import parse_html  # noqa: E402

FIXTURES = HERE / "fixtures"
PIPELINE = HERE.parent


def fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


class ParseDateTests(unittest.TestCase):
    def test_formats_seen_on_the_sources(self):
        self.assertEqual(S.parse_date("October 7, 2026"), "2026-10-07")
        self.assertEqual(S.parse_date("Oct 06, 2026"), "2026-10-06")
        self.assertEqual(S.parse_date("Sep 1, 2026"), "2026-09-01")
        self.assertEqual(S.parse_date("2026-10-08"), "2026-10-08")

    def test_rejects_non_dates(self):
        self.assertIsNone(S.parse_date("Featured"))
        self.assertIsNone(S.parse_date("Smarch 40, 2026"))
        self.assertIsNone(S.parse_date("February 30, 2026"))


class LegacySupportReleaseNotesTests(unittest.TestCase):
    def setUp(self):
        self.items = S.parse_support_release_notes(
            fixture("release-notes.html"), "https://support.claude.com/en/articles/12138966-release-notes"
        )

    def test_splits_several_items_per_date(self):
        titles = [(i["date"], i["title"]) for i in self.items]
        self.assertIn(("2026-10-07", "Claude Haiku 5.5 launch"), titles)
        self.assertIn(("2026-10-07", "Monthly API credits for Max and Team plans"), titles)
        self.assertIn(("2026-09-25", "Build plugins for Claude"), titles)

    def test_key_is_date_and_normalised_title_and_url_is_an_anchor(self):
        first = self.items[0]
        self.assertEqual(first["key"], "2026-10-07|claude-haiku-5-5-launch")
        self.assertTrue(first["url"].startswith("https://support.claude.com/en/articles/12138966-release-notes#h_"))

    def test_text_is_the_body_not_the_heading(self):
        self.assertIn("Claude Haiku 5.5", self.items[0]["text"])
        self.assertNotEqual(self.items[0]["text"], self.items[0]["title"])

    def test_keys_are_unique(self):
        keys = [i["key"] for i in self.items]
        self.assertEqual(len(keys), len(set(keys)))

    def test_no_article_is_a_parse_error(self):
        with self.assertRaises(S.ParseError):
            S.parse_support_release_notes("<html><body><p>hi</p></body></html>", "https://x")


class ClaudeChangelogTests(unittest.TestCase):
    BASE = "https://claude.com/changelog"

    def setUp(self):
        self.items = S.parse_claude_changelog(fixture("claude-changelog.html"), self.BASE)

    def test_each_article_is_one_dated_item(self):
        self.assertEqual(len(self.items), 5)
        item = next(i for i in self.items if i["title"] == "Transfer files with connectors")
        self.assertEqual(item["date"], "2026-12-18")
        self.assertEqual(item["url"], "https://claude.com/changelog/files-now-work-with-connectors")
        self.assertEqual(item["key"], item["url"])

    def test_title_entities_are_decoded_and_text_has_the_summary(self):
        self.assertTrue(all("&#" not in i["title"] + i["text"] for i in self.items))
        for i in self.items:
            self.assertNotEqual(i["text"], i["title"])
            self.assertTrue(i["text"].startswith(i["title"]))

    def test_en_dashes_in_titles_become_hyphens(self):
        self.assertIn("Also shipped this week: December 14-18", [i["title"] for i in self.items])

    def test_keys_are_unique_and_urls_stay_on_the_host(self):
        self.assertEqual(len({i["key"] for i in self.items}), len(self.items))
        self.assertTrue(all(S.same_host(i["url"], self.BASE) for i in self.items))

    def test_no_entries_is_a_parse_error(self):
        with self.assertRaises(S.ParseError):
            S.parse_claude_changelog("<html></html>", self.BASE)


class ClaudeDevTests(unittest.TestCase):
    def setUp(self):
        self.items = S.parse_claude_dev(fixture("claude-dev.html"), "https://claude.dev")

    def test_key_and_url_are_the_post_link(self):
        first = self.items[0]
        self.assertEqual(first["url"], "https://claude.dev/blog/building-effective-agent-automations/")
        self.assertEqual(first["key"], first["url"])

    def test_featured_post_date_comes_from_the_page_data(self):
        self.assertEqual(self.items[0]["date"], "2026-10-08")

    def test_listed_posts_use_their_card_date(self):
        by_title = {i["title"]: i["date"] for i in self.items}
        self.assertEqual(by_title["Getting started with Claude Code mods"], "2026-10-01")

    def test_no_posts_is_a_parse_error(self):
        with self.assertRaises(S.ParseError):
            S.parse_claude_dev("<html><body></body></html>", "https://claude.dev")


class AnthropicNewsTests(unittest.TestCase):
    BASE = "https://www.anthropic.com/news"

    def setUp(self):
        self.items = S.parse_anthropic_news(fixture("anthropic-news.html"), self.BASE)

    def test_featured_tile_and_expander_items_are_found_once_each(self):
        titles = [i["title"] for i in self.items]
        self.assertEqual(len(titles), 4)
        self.assertIn("Introducing Claude Fable 5.2 and Claude Mythos 5.2", titles)
        self.assertIn("Investing in the public benefit", titles)
        self.assertIn("Anthropic announces closing of initial public offering", titles)

    def test_links_are_absolute_dated_and_keys_are_urls(self):
        item = next(i for i in self.items if "Investing" in i["title"])
        self.assertEqual(item["url"], "https://www.anthropic.com/news/public-benefit-fund")
        self.assertEqual(item["key"], item["url"])
        self.assertEqual(item["date"], "2026-10-18")
        self.assertIn("public benefit fund", item["text"])
        featured = next(i for i in self.items if "Fable" in i["title"])
        self.assertEqual(featured["url"], "https://www.anthropic.com/claude-fable-and-mythos-5-2")
        self.assertEqual(featured["date"], "2026-11-09")

    def test_off_site_links_are_ignored(self):
        self.assertFalse(any("example.com" in i["url"] for i in self.items))

    def test_legacy_layout_with_time_inside_the_link_still_parses(self):
        items = S.parse_anthropic_news(fixture("anthropic-news-legacy.html"), self.BASE)
        self.assertEqual(len(items), 7)
        haiku = next(i for i in items if "Haiku" in i["title"])
        self.assertEqual(haiku["url"], "https://www.anthropic.com/claude-haiku-5-5")
        self.assertEqual(haiku["date"], "2026-10-07")
        self.assertIn("small model", haiku["text"])

    def test_no_news_is_a_parse_error(self):
        with self.assertRaises(S.ParseError):
            S.parse_anthropic_news("<html></html>", self.BASE)


class ChangelogTests(unittest.TestCase):
    def setUp(self):
        self.items = S.parse_claude_code_changelog(
            fixture("claude-code-changelog.html"), "https://code.claude.com/docs/en/changelog"
        )

    def test_one_item_per_version_with_date(self):
        self.assertEqual([i["title"] for i in self.items], ["Claude Code 2.1.296", "Claude Code 2.1.295"])
        self.assertEqual([i["date"] for i in self.items], ["2026-10-09", "2026-10-08"])
        self.assertEqual(self.items[0]["key"], "https://code.claude.com/docs/en/changelog#2-1-296")

    def test_bullets_become_text_without_maths_markup(self):
        text = self.items[0]["text"]
        self.assertTrue(text.startswith("- Added a code key"))
        self.assertNotIn("annotation", text)
        self.assertNotIn("application/x-tex", text)


class FetchSourceTests(unittest.TestCase):
    src = S.Source(id="x", name="X", url="https://claude.dev", parser="claude-dev", kind="blog")

    def test_fetch_failure_is_reported_not_raised(self):
        def boom(url):
            raise S.FetchError("HTTP 503")

        items, error = S.fetch_source(self.src, boom)
        self.assertEqual(items, [])
        self.assertIn("HTTP 503", error)

    def test_unexpected_exception_is_reported_not_raised(self):
        def boom(url):
            raise RuntimeError("kaboom")

        items, error = S.fetch_source(self.src, boom)
        self.assertEqual(items, [])
        self.assertIn("kaboom", error)

    def test_changed_layout_is_reported_not_raised(self):
        items, error = S.fetch_source(self.src, lambda url: "<html><body>redesigned</body></html>")
        self.assertEqual(items, [])
        self.assertIn("parse failed", error)

    def test_links_off_the_source_host_are_dropped(self):
        html = (
            '<a href="//evil.example/x"><time>Oct 1, 2026</time><h3>Bad</h3></a>'
            '<a href="/news/good"><time>Oct 2, 2026</time><h3>Good</h3></a>'
        )
        src = S.Source(id="anthropic-news", name="News", url="https://www.anthropic.com/news",
                       parser="anthropic-news", kind="news")
        items, error = S.fetch_source(src, lambda url: html)
        self.assertIsNone(error)
        self.assertEqual([it["title"] for it in items], ["Good"])

    def test_titles_are_capped(self):
        item = S._item("k", "x" * 5000, None, "https://claude.dev/a", "")
        self.assertLessEqual(len(item["title"]), S.MAX_TITLE + 4)
        self.assertLessEqual(len(item["text"]), S.MAX_ITEM_TEXT + 4)

    def test_same_host(self):
        self.assertTrue(S.same_host("https://claude.dev/blog/a", "https://claude.dev/blog"))
        self.assertFalse(S.same_host("https://evil.example/a", "https://claude.dev/blog"))
        self.assertFalse(S.same_host("http://claude.dev/a", "https://claude.dev/blog"))

    def test_success_returns_items(self):
        items, error = S.fetch_source(self.src, lambda url: fixture("claude-dev.html"))
        self.assertIsNone(error)
        self.assertGreater(len(items), 1)


class PagingTests(unittest.TestCase):
    def src(self, pages):
        return S.Source(id="x", name="X", url="https://claude.com/changelog", parser="claude-changelog",
                        kind="release-notes", pages=pages)

    def test_page_url_merges_into_the_query(self):
        self.assertEqual(S.page_url("https://claude.com/changelog", 1), "https://claude.com/changelog")
        self.assertEqual(S.page_url("https://claude.com/changelog", 3), "https://claude.com/changelog?page=3")
        self.assertEqual(S.page_url("https://claude.com/changelog?a=1", 2), "https://claude.com/changelog?a=1&page=2")

    def test_default_is_one_page(self):
        urls = []
        src = S.Source(id="x", name="X", url="https://claude.com/changelog", parser="claude-changelog",
                       kind="release-notes")
        items, error = S.fetch_source(src, lambda url: urls.append(url) or fixture("claude-changelog.html"))
        self.assertIsNone(error)
        self.assertEqual(urls, ["https://claude.com/changelog"])
        self.assertGreater(len(items), 0)

    def test_pages_are_merged_and_deduplicated(self):
        urls = []
        one, _ = S.fetch_source(self.src(1), lambda url: fixture("claude-changelog.html"))
        items, error = S.fetch_source(self.src(3), lambda url: urls.append(url) or fixture("claude-changelog.html"))
        self.assertIsNone(error)
        self.assertEqual(urls, ["https://claude.com/changelog", "https://claude.com/changelog?page=2",
                                "https://claude.com/changelog?page=3"])
        self.assertEqual([i["key"] for i in items], [i["key"] for i in one])

    def test_distinct_pages_add_items(self):
        html = fixture("claude-changelog.html")
        pages = {"https://claude.com/changelog": html,
                 "https://claude.com/changelog?page=2": html.replace("/changelog/", "/changelog-two/")}
        one, _ = S.fetch_source(self.src(1), lambda url: pages[url])
        items, error = S.fetch_source(self.src(2), lambda url: pages[url])
        self.assertIsNone(error)
        self.assertGreater(len(items), len(one))

    def test_a_failing_page_fails_the_source(self):
        def flaky(url):
            if "page=3" in url:
                raise S.FetchError("HTTP 503")
            return fixture("claude-changelog.html")

        items, error = S.fetch_source(self.src(3), flaky)
        self.assertEqual(items, [])
        self.assertIn("HTTP 503", error)

    def test_an_unparseable_page_fails_the_source(self):
        html = fixture("claude-changelog.html")
        items, error = S.fetch_source(
            self.src(2), lambda url: "<html><body>x</body></html>" if "page=2" in url else html)
        self.assertEqual(items, [])
        self.assertIn("parse failed", error)

    def test_invalid_pages_are_rejected(self):
        for bad in (0, 11, -1, "3", 2.5, True):
            self.assertFalse(S.valid_pages(bad), bad)
        items, error = S.fetch_source(self.src(0), lambda url: "")
        self.assertEqual(items, [])
        self.assertIn("invalid pages", error)


class HtmlTreeTests(unittest.TestCase):
    def test_text_skips_script_aria_hidden_and_keeps_block_lines(self):
        root = parse_html('<div><p>One</p><script>x()</script><span aria-hidden="true">ghost</span><p>Two <b>bold</b></p></div>')
        self.assertEqual(root.text(), "One\nTwo bold")

    def test_unmatched_end_tags_and_void_elements_do_not_break_it(self):
        root = parse_html("<div><br><img src=x></span><p>ok</p></div>")
        self.assertEqual(root.inline_text(), "ok")


class SourcesYamlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("validate_mod", PIPELINE / "validate.py")
        cls.validate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.validate)

    def good(self):
        return {"sources": [{"id": "a", "url": "https://claude.dev", "parser": "claude-dev", "kind": "blog"}]}

    def test_the_committed_sources_file_is_valid(self):
        import yaml

        data = yaml.safe_load((PIPELINE / "sources.yaml").read_text(encoding="utf-8"))
        self.assertFalse(self.validate.validate_sources(data), self.validate.validate_sources(data).items)
        self.assertEqual(len(S.load_sources(PIPELINE / "sources.yaml")), 4)

    def test_pages_must_be_one_to_ten(self):
        for bad in (0, 11, "3", 1.5):
            data = self.good()
            data["sources"][0]["pages"] = bad
            self.assertIn("pages must be", "\n".join(self.validate.validate_sources(data).items), bad)
        data = self.good()
        data["sources"][0]["pages"] = 10
        self.assertFalse(self.validate.validate_sources(data))

    def test_release_notes_source_reads_eight_pages(self):
        srcs = {s.id: s for s in S.load_sources(PIPELINE / "sources.yaml")}
        self.assertEqual(srcs["support-release-notes"].pages, 8)

    def test_disallowed_host(self):
        data = self.good()
        data["sources"][0]["url"] = "https://example.com/feed"
        self.assertIn("host not allowed", "\n".join(self.validate.validate_sources(data).items))

    def test_look_alike_host_is_rejected(self):
        data = self.good()
        data["sources"][0]["url"] = "https://claude.dev.evil.example/x"
        self.assertTrue(self.validate.validate_sources(data))

    def test_unknown_parser(self):
        data = self.good()
        data["sources"][0]["parser"] = "nope"
        self.assertIn("unknown parser", "\n".join(self.validate.validate_sources(data).items))

    def test_duplicate_ids(self):
        data = self.good()
        data["sources"].append(dict(data["sources"][0]))
        self.assertIn("duplicate id", "\n".join(self.validate.validate_sources(data).items))

    def test_unknown_kind_and_empty_list(self):
        data = self.good()
        data["sources"][0]["kind"] = "podcast"
        self.assertTrue(self.validate.validate_sources(data))
        self.assertTrue(self.validate.validate_sources({"sources": []}))

    def test_claude_dev_is_an_allowed_catalogue_host(self):
        self.assertTrue(self.validate.is_allowed_host("https://claude.dev/blog/x/"))


if __name__ == "__main__":
    unittest.main()
