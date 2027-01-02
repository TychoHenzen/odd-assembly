"""Per-quest assertions shared by issue 99 layout regression tests."""
import copy
import re
from types import SimpleNamespace

from quest_chapters import quest_snbt
from relax_layout import apply_compact_layouts, propose
from quest_ids import qid


def assert_generated_rewards(test, record, expected_value):
    actual_rewards = re.search(r"(?m)^\s*rewards: (\[.*\])$", record)
    test.assertIsNotNone(actual_rewards)
    for reward in re.findall(r"\{[^{}]*\}", expected_value):
        test.assertIn(reward, actual_rewards[1])


def assert_generated_quest_record(test, record, source_record):
    chapter, quest, position = source_record
    positioned_quest = dict(quest, x=position[0], y=position[1])
    expected_record = quest_snbt(chapter, positioned_quest)
    for expected_line in expected_record[1:-1]:
        field, value = expected_line.strip().split(": ", 1)
        if field == "rewards":
            assert_generated_rewards(test, record, value)
            continue
        test.assertIn(expected_line, record)


def assert_generated_coordinates(test, generated, chapter):
    key, source, result = chapter
    text = (generated / f"{key}.snbt").read_text(encoding="utf-8")
    blocks = re.split(r"(?=^\t\t\{\n)", text, flags=re.MULTILINE)
    for quest in source.QUESTS:
        quest_id = qid(key, quest["key"])
        matching = [block for block in blocks if f'id: "{quest_id}"' in block]
        test.assertEqual(len(matching), 1)
        position = result["positions"][quest["key"]]
        source_record = (key, quest, position)
        assert_generated_quest_record(test, matching[0], source_record)
        for axis, coordinate in zip(("x", "y"), position, strict=True):
            expected = f"{float(coordinate)}d"
            test.assertRegex(matching[0], rf"(?m)^\s*{axis}: {re.escape(expected)}$")


def create_modules(sources):
    return {
        key: SimpleNamespace(
            QUESTS=copy.deepcopy(source.QUESTS),
            COMPACT_LAYOUT=getattr(source, "COMPACT_LAYOUT", False),
            SOFT_DIRECTION=getattr(source, "SOFT_DIRECTION", False),
        )
        for key, source in sources
    }


def module_positions(key, module):
    if module.COMPACT_LAYOUT:
        return propose(key, module)["positions"]
    return {quest["key"]: [quest["x"], quest["y"]] for quest in module.QUESTS}


def quest_data(quest):
    return {field: value for field, value in quest.items() if field not in {"x", "y"}}


def assert_quest_data(test, state):
    for quest, original in zip(state.quests, state.originals, strict=True):
        test.assertEqual(quest_data(quest), quest_data(original))
        test.assertEqual([quest["x"], quest["y"]], state.positions[quest["key"]])


def assert_generator_preserves_quest_data(test, sources):
    modules = create_modules(sources)
    originals = {key: copy.deepcopy(module.QUESTS) for key, module in modules.items()}
    positions = {key: module_positions(key, module) for key, module in modules.items()}
    apply_compact_layouts(modules)
    states = {
        key: SimpleNamespace(quests=module.QUESTS, originals=originals[key], positions=positions[key])
        for key, module in modules.items()
    }
    for state in states.values():
        assert_quest_data(test, state)
