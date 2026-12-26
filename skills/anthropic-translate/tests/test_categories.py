import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import anthropic_source as source
import translate

class Categories(unittest.TestCase):
    def test_category_url(self):
        self.assertEqual(source.page_url("https://www.anthropic.com/research/team/alignment"), source.SITE + "/research/team/alignment")
        self.assertEqual(source.page_url("https://www.anthropic.com/science"), source.SITE + "/science")
    def test_all_seven_official_research_teams(self):
        self.assertEqual(set(source.CATEGORIES), {"engineering", "alignment", "science", "economics",
                                                 "frontier-red-team", "interpretability", "societal-impacts"})
        for slug, title in (("frontier-red-team","Frontier Red Team"),("interpretability","Interpretability"),("societal-impacts","Societal Impacts")):
            url = source.SITE + "/research/team/" + slug
            self.assertEqual(source.page_url(url), url)
            self.assertEqual(source.team_category([{"title":title}]), slug)
    def test_body_footnote_style_preserves_text_and_emphasis(self):
        row = {"_type":"block", "style":"footnote", "children":[{"_type":"span", "text":"Example citation", "marks":["em"]}]}
        article = {"title":"Fixture","body":[row]}
        result = source.blocks(article, source.SITE + "/research/fixture")
        self.assertEqual(result[1]["kind"], "footnote")
        self.assertEqual(result[1]["en"], "*Example citation*")
        self.assertIn("id", result[1])
        doc = {"blocks":result,"slug":"fixture","category":"alignment","url":source.SITE+"/research/fixture","authors":[],"date":"2026-01-01"}
        translations = {result[0]["id"]:"测试", result[1]["id"]:"*引用示例*"}
        self.assertIn("*引用示例*", translate.markdown(doc,translations,False))
        self.assertIn("> *Example citation*", translate.markdown(doc,translations,True))
    def test_catalog_reads_selected_team(self):
        page = {"posts": [{"slug": {"current": "demo"}, "publishedOn": "2026-01-01", "title": "Demo"}], "hasNextPage": False}
        data = '"articleCount":1,"initialPage":' + json.dumps(page)
        with patch.object(source,"read_page",return_value="html") as read, patch.object(source,"payloads",return_value=data):
            articles = source.catalog("alignment")
        self.assertEqual(articles[0]["category"], "alignment")
        read.assert_called_once_with(source.SITE + "/research/team/alignment")
    def test_cross_category_casefold_dedup(self):
        with tempfile.TemporaryDirectory() as tmp:
            previous = Path.cwd()
            try:
                os.chdir(tmp)
                p = Path("engineering/Demo")
                p.mkdir(parents=True)
                for name in translate.NAMES:
                    (p / name).write_text("existing")
                self.assertEqual(translate.present("demo"), set(translate.NAMES))
            finally:
                os.chdir(previous)
    def test_full_translation_workflow_without_extra_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            prev = Path.cwd()
            try:
                os.chdir(tmp)
                doc = {"slug":"demo", "category":"science", "date":"2026-01-01", "url":source.SITE+"/research/demo", "authors":[], "blocks":[{"id":"p000", "kind":"title", "en":"Demo"}]}
                with patch.object(translate,"article_source",return_value=doc):
                    translate.prepare(doc["url"])
                work = next((translate.WORK/"demo").iterdir())
                translate.write_json(work/"zh-001.json", {"p000":"测试"})
                loaded, zh = translate.load_draft(work)
                translate.render(work, loaded, zh)
                self.assertTrue(Path("science/demo/zh.md").is_file())
                self.assertTrue(Path("science/demo/bilingual.md").is_file())
            finally:
                os.chdir(prev)
    def test_non_article_listing_link_is_counted_but_excluded(self):
        page = {"posts": [{"slug": None, "linkedUrl": "/constitution"}, {"slug": {"current": "demo"}, "publishedOn": "2026-01-01", "title": "Demo"}], "hasNextPage": False}
        data = '"articleCount":2,"initialPage":' + json.dumps(page)
        with patch.object(source,"read_page",return_value="html"), patch.object(source,"payloads",return_value=data):
            articles = source.catalog("alignment")
        self.assertEqual([a["slug"] for a in articles], ["demo"])
    def test_selected_category_is_verified_from_teams(self):
        self.assertEqual(source.team_category([{"title":"Science"}, {"title":"Alignment"}]), "alignment")
        with self.assertRaises(ValueError):
            source.team_category([{"title":"Unknown"}])
    def test_summary_is_not_a_completed_translation(self):
        with tempfile.TemporaryDirectory() as tmp:
            prev = Path.cwd()
            try:
                os.chdir(tmp)
                d = Path("science/demo")
                d.mkdir(parents=True)
                (d / "summary.md").write_text("fixture only")
                doc = {"slug":"demo", "category":"science", "date":"2026-01-01", "url":source.SITE+"/research/demo", "title":"Demo"}
                with patch.object(translate, "catalog", return_value=[doc]):
                    translate.list_untranslated("science")
                self.assertEqual(translate.read_json(translate.WORK/"catalog.json")[0]["mode"], "translation")
                self.assertEqual(translate.present("demo"), set())
            finally:
                os.chdir(prev)

    def test_private_draft_never_renders_to_public_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            prev = Path.cwd()
            try:
                os.chdir(tmp)
                doc = {"slug":"demo", "category":"science", "date":"2026-01-01", "url":source.SITE+"/research/demo", "authors":[], "blocks":[{"id":"p000", "kind":"title", "en":"Demo"}]}
                with patch.object(translate,"article_source",return_value=doc):
                    translate.prepare(doc["url"], private_draft=True)
                work = next((translate.WORK/"demo").iterdir())
                translate.write_json(work/"zh-001.json", {"p000":"测试"})
                loaded, zh = translate.load_draft(work)
                translate.render(work, loaded, zh, private_draft=True)
                self.assertTrue((work/"private-draft"/"zh.md").is_file())
                self.assertTrue((work/"private-draft"/"bilingual.md").is_file())
                self.assertFalse(Path("science/demo/zh.md").exists())
                translate.render(work, loaded, zh)
                self.assertTrue(Path("science/demo/zh.md").exists())
            finally:
                os.chdir(prev)

if __name__ == "__main__":
    unittest.main()
