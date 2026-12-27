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
        book = importlib.import_module("chapters")
        for index, key in enumerate(book.CHAPTERS):
            with self.subTest(chapter=key):
                module = importlib.import_module(f"chapters.{key}")
                parts = [getattr(module, name) for name in dir(module) if name.startswith(f"{key}_part")]
                if parts:
                    quests = [entry for part in parts for entry in part.QUESTS]
                    self.assertEqual([entry["key"] for entry in module.QUESTS], [entry["key"] for entry in quests])
                with open(os.path.join(HERE, "..", "config", "ftbquests", "quests", "chapters", f"{key}.snbt")) as file:
                    current = snbt.parse(file.read())
                generated = snbt.parse(gen_quests.chapter_snbt(index, key, module))
                self.assertEqual(current["id"], generated["id"])
                self.assertEqual(current["order_index"], generated["order_index"])
                self.assertEqual(
                    [(entry["id"], entry.get("dependencies", [])) for entry in current["quests"]],
                    [(entry["id"], entry.get("dependencies", [])) for entry in generated["quests"]],
                )

    def test_chapter_sources_stay_within_the_requested_limits(self):
        folder = os.path.join(HERE, "quests", "chapters")
        chapter_paths = [os.path.join(folder, name) for name in os.listdir(folder) if name.endswith(".py")]
        test_paths = [
            os.path.join(HERE, name) for name in os.listdir(HERE) if name.startswith("test_") and name.endswith(".py")
        ]
        for path in chapter_paths + test_paths:
            with self.subTest(path=os.path.basename(path)), open(path, encoding="utf-8") as file:
                lines = file.read().splitlines()
                self.assertLessEqual(len(lines), 100)
                if os.path.basename(path).startswith("odd2"):
                    self.assertLessEqual(max(map(len, lines), default=0), 120)
