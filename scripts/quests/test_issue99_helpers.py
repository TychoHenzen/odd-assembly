"""Per-quest assertions shared by issue 99 layout regression tests."""
import re
import copy
from types import SimpleNamespace

from relax_layout import apply_compact_layouts, propose
from gen_quests import qid


def assert_generated_coordinates(test, generated, key, source, result):
    text = (generated / f"{key}.snbt").read_text(encoding="utf-8")
    blocks = re.split(r"(?=^\t\t\{\n)", text, flags=re.MULTILINE)
    for quest in source.QUESTS:
        quest_id = qid(key, quest["key"])
        matching = [block for block in blocks if f'id: "{quest_id}"' in block]
        test.assertEqual(len(matching), 1)
        position = result["positions"][quest["key"]]
        for axis, coordinate in zip(("x", "y"), position, strict=True):
            expected = f"{float(coordinate)}d"
            test.assertRegex(matching[0], rf"(?m)^\s*{axis}: {re.escape(expected)}$")


def assert_quest_data(test, key, quests, originals, expected, compact_chapters):
    for quest, original in zip(quests, originals, strict=True):
        test.assertEqual(
            {field: value for field, value in quest.items() if field not in {"x", "y"}},
            {field: value for field, value in original.items() if field not in {"x", "y"}},
        )
        if key in compact_chapters:
            test.assertEqual([quest["x"], quest["y"]], expected[key][quest["key"]])
        else:
            test.assertEqual((quest["x"], quest["y"]), (original["x"], original["y"]))


def assert_generator_preserves_quest_data(test, chapters, steam, mv):
    modules = {
        key: SimpleNamespace(
            QUESTS=copy.deepcopy(source.QUESTS),
            COMPACT_LAYOUT=getattr(source, "COMPACT_LAYOUT", False),
            SOFT_DIRECTION=getattr(source, "SOFT_DIRECTION", False),
        )
        for key, source in (*chapters, ("steam", steam), ("mv", mv))
    }
    before = {key: copy.deepcopy(module.QUESTS) for key, module in modules.items()}
    expected = {key: propose(key, module)["positions"]
                for key, module in modules.items() if module.COMPACT_LAYOUT}

    apply_compact_layouts(modules)

    compact_chapters = {key for key, _ in chapters}
    for key, module in modules.items():
        assert_quest_data(test, key, module.QUESTS, before[key], expected, compact_chapters)
