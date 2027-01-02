"""Serialize complete quest chapters and their chapter-group index."""
from quest_ids import qid
from quest_serialization import quest_snbt, text_snbt

def chapter_snbt(index, key, module):
    lines = [
        "{",
        "\tdefault_hide_dependency_lines: false",
        '\tdefault_quest_shape: ""',
        f"\tfilename: {text_snbt(key)}",
        f'\tgroup: "{qid("group", module.GROUP)}"',
        f"\ticon: {text_snbt(module.ICON)}",
        f'\tid: "{qid("chapter", key)}"',
        f"\torder_index: {index}",
        *(['\tprogression_mode: "linear"'] if getattr(module, "LINEAR", False) else []),
        "\tquest_links: [ ]",
        "\tquests: [",
    ]
    for quest in module.QUESTS:
        lines += quest_snbt(key, quest)
    return "\n".join(lines + ["\t]", f"\ttitle: {text_snbt(module.TITLE)}", "}", ""])


def groups_snbt(groups):
    entries = [f'\t\t{{ id: "{qid("group", key)}", title: {text_snbt(title)} }}\n' for key, title in groups]
    return "{\n\tchapter_groups: [\n" + "".join(entries) + "\t]\n}\n"
