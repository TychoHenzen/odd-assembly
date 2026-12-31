# ruff: noqa: F401,F811
from test_checks_shared import HERE, book, check, gen_quests, importlib, layout, os, quest, snbt
from test_checks_shared import unittest
from test_checks_support_generatortest import GeneratorTestFixture


class GeneratorTestPart4(GeneratorTestFixture, unittest.TestCase):
    def test_lines_that_meet_in_a_quest_do_not_cross(self):
        self.modules["one"].QUESTS += [
            quest("a", "A", 4, 2, check(), after=["start"], text="T"),
            quest("b", "B", 4, -2, check(), after=["start"], text="T"),
        ]
        self.assertEqual(self.run_generator()[0], 0)

    def test_the_real_chapters_keep_the_layout_rules(self):
        modules = {key: importlib.import_module(f"chapters.{key}") for key in book.CHAPTERS}
        self.assertEqual(list(layout.layout_problems(modules)), [])
        self.assertEqual(modules["electronics"].DIRECTION, "down")

    def test_chapter_parts_keep_quest_order_ids_and_dependencies(self):
        book = importlib.import_module("chapters")
        for index, key in enumerate(book.CHAPTERS):
            with self.subTest(chapter=key):
                module = importlib.import_module(f"chapters.{key}")
                self.check_part_order(key, module)
                self.check_generated_ids(index, key, module)

    def check_part_order(self, key, module):
        parts = self.chapter_parts(key, module)
        if parts:
            self.assertEqual(self.quest_keys(module.QUESTS), self.quest_keys(self.part_quests(parts)))

    def chapter_parts(self, key, module):
        return [getattr(module, name) for name in dir(module) if name.startswith(f"{key}_part")]

    def part_quests(self, parts):
        return [entry for part in parts for entry in part.QUESTS]

    def quest_keys(self, quests):
        return [entry["key"] for entry in quests]

    def check_generated_ids(self, index, key, module):
        with open(os.path.join(HERE, "..", "config", "ftbquests", "quests", "chapters", f"{key}.snbt")) as file:
            current = snbt.parse(file.read())
        generated = snbt.parse(gen_quests.chapter_snbt(index, key, module))
        self.assertEqual(current["id"], generated["id"])
        self.assertEqual(current["order_index"], generated["order_index"])
        self.assertEqual(self.dependencies(current), self.dependencies(generated))

    def dependencies(self, book):
        return [(entry["id"], entry.get("dependencies", [])) for entry in book["quests"]]

    def test_chapter_sources_stay_within_the_requested_limits(self):
        folder = os.path.join(HERE, "quests", "chapters")
        from pathlib import Path

        chapter_paths = list(Path(folder).glob("*.py"))
        fragments = Path(folder).parent
        chapter_paths += [path for path in fragments.glob("*_quests*.py") if path.name != "gen_quests.py"]
        chapter_paths += [fragments / "hv_parts.py", fragments / "mv_create_gates.py"]
        test_paths = list(Path(HERE).glob("test_*.py"))
        for path in chapter_paths + test_paths:
            with self.subTest(path=os.path.basename(path)), open(path, encoding="utf-8") as file:
                lines = file.read().splitlines()
                self.assertLessEqual(len(lines), 100)
                if os.path.basename(path).startswith("odd2"):
                    self.assertLessEqual(max(map(len, lines), default=0), 120)
