"""Offline tests for the names shared by both desktop interfaces."""
import tempfile
import unittest

from community_models import Manager
from language_labels import tr_name, turkish_languages


class LanguageLabelTests(unittest.TestCase):
    def setUp(self):
        with tempfile.TemporaryDirectory() as directory:
            self.items = Manager(config_home=directory, data_home=directory).languages()

    def test_bundled_catalog_has_distinct_labels(self):
        labels = dict(turkish_languages(self.items))
        self.assertEqual(len(labels), len(self.items))
        self.assertEqual(len(set(labels.values())), len(self.items))
        self.assertTrue(all(name != code.upper() for code, name in labels.items()))
        self.assertEqual(tr_name("EN"), "İngilizce")
        self.assertEqual(tr_name("tr"), "Türkçe")
        self.assertEqual(tr_name("xx"), "XX")

    def test_search_accepts_turkish_english_and_codes(self):
        for query in ("İNGİLİZCE", "ingilizce", "English", "en"):
            self.assertIn(("en", "İngilizce"), turkish_languages(self.items, query))
        self.assertIn(("tr", "Türkçe"), turkish_languages(self.items, "TÜRKÇE"))
        self.assertIn(("zt", "Çince (Geleneksel)"), turkish_languages(self.items, "zt"))
