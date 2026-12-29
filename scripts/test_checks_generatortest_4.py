from glob import glob

# ruff: noqa: F401,F811
from test_checks_shared import HERE, book, check, gen_quests, importlib, layout, os, quest, snbt, unittest
from test_checks_support_generatortest import GeneratorTestFixture


class GeneratorTestPart4(GeneratorTestFixture, unittest.TestCase):
    def test_lines_that_meet_in_a_quest_do_not_cross(self):
        self.modules["one"].QUESTS += [
            quest("a", "A", 4, 2, check(), after=["start"], text="T"),
            quest("b", "B", 4, -2, check(), after=["start"], text="T"),
        ]
        self.assertEqual(self.run_generator()[0], 0)

    def test_the_real_chapters_keep_the_layout_rules(self):
        book = importlib.import_module("chapters")
        modules = {key: importlib.import_module(f"chapters.{key}") for key in book.CHAPTERS}
        self.assertEqual(list(layout.layout_problems(modules)), [])
        self.assertEqual(modules["electronics"].DIRECTION, "down")

    def test_chapter_parts_keep_quest_order_ids_and_dependencies(self):
        for index, key in enumerate(book.CHAPTERS):
            with self.subTest(chapter=key):
                module = importlib.import_module(f"chapters.{key}")
                self.assert_part_order(key, module)
                self.assert_generated_ids(index, key, module)

    def assert_part_order(self, key, module):
        parts = self.chapter_parts(key, module)
        if parts:
            self.assertEqual(self.keys(module.QUESTS), self.keys(entry for part in parts for entry in part.QUESTS))

    def chapter_parts(self, key, module):
        return [getattr(module, name) for name in dir(module) if name.startswith(f"{key}_part")]

    def keys(self, quests):
        return [entry["key"] for entry in quests]

    def assert_generated_ids(self, index, key, module):
        with open(os.path.join(HERE, "..", "config", "ftbquests", "quests", "chapters", f"{key}.snbt")) as file:
            current = snbt.parse(file.read())
        generated = snbt.parse(gen_quests.chapter_snbt(index, key, module))
        self.assertEqual(current["id"], generated["id"])
        self.assertEqual(current["order_index"], generated["order_index"])
        self.assertEqual(self.ids_and_dependencies(current), self.ids_and_dependencies(generated))

    def ids_and_dependencies(self, chapter):
        return [(entry["id"], entry.get("dependencies", [])) for entry in chapter["quests"]]

    def test_chapter_sources_stay_within_the_requested_limits(self):
        for path in self.source_paths():
            with self.subTest(path=os.path.basename(path)), open(path, encoding="utf-8") as file:
                self.assert_source_limits(path, file.read().splitlines())

    def assert_source_limits(self, path, lines):
        self.assertLessEqual(len(lines), 100)
        if os.path.basename(path).startswith("odd2"):
            self.assertLessEqual(max(map(len, lines), default=0), 120)

    def source_paths(self):
        folder = os.path.join(HERE, "quests", "chapters")
        return glob(os.path.join(folder, "*.py")) + glob(os.path.join(HERE, "test_*.py"))
