"""Serialize quest data into the SNBT files read by FTB Quests."""
import json

from quest_ids import dependency, part_id, qid


def text_snbt(value):
    return json.dumps(value, ensure_ascii=False)


def fields_snbt(fields):
    return "{ " + ", ".join(f"{name}: {value}" for name, value in sorted(fields.items())) + " }"


def task_snbt(chapter, quest, index):
    task = quest["tasks"][index]
    fields = {"id": text_snbt(part_id(chapter, quest, "task", index)), "type": text_snbt(task["type"])}
    if task["type"] == "item":
        fields["item"] = text_snbt(task["item"])
        if task["count"] > 1:
            fields["count"] = f"{task['count']}L"
        if task["consume"]:
            fields["consume_items"] = "true"
    elif task["type"] == "fluid":
        fields.update(fluid=text_snbt(task["fluid"]), amount=f"{task['amount']}L")
    return fields_snbt(fields)


def reward_snbt(chapter, quest, index):
    given = quest["rewards"][index]
    fields = {"id": text_snbt(part_id(chapter, quest, "reward", index)), "type": text_snbt(given["type"])}
    if given["type"] == "item":
        fields["item"] = text_snbt(given["item"])
        if given["count"] > 1:
            fields["count"] = str(given["count"])
        if given["team"]:
            fields["team_reward"] = "true"
    else:
        fields.update(command=text_snbt(given["command"]), elevate_perms="true")
    return fields_snbt(fields)


def choice_snbt(chapter, quest):
    entries = " ".join(fields_snbt({
        "item": text_snbt(given["item"]),
        "count": str(given["count"]),
        "type": '"item"',
    }) for given in quest["choice"])
    table = fields_snbt({"loot_size": "1", "rewards": f"[{entries}]", "title": text_snbt("Pick one")})
    return fields_snbt({
        "id": text_snbt(part_id(chapter, quest, "choice", 0)),
        "type": '"choice"',
        "table_id": "-1L",
        "table_data": table,
    })


def quest_snbt(chapter, quest):
    fields = {
        "id": text_snbt(qid(chapter, quest["key"])),
        "tasks": "[" + " ".join(task_snbt(chapter, quest, i) for i in range(len(quest["tasks"]))) + "]",
        "title": text_snbt(quest["title"]),
        "x": f"{float(quest['x'])}d",
        "y": f"{float(quest['y'])}d",
    }
    if quest["after"]:
        ids = [text_snbt(qid(*dependency(chapter, name))) for name in quest["after"]]
        fields["dependencies"] = "[" + " ".join(ids) + "]"
    if quest["text"]:
        fields["description"] = "[" + ' "" '.join(text_snbt(line) for line in quest["text"]) + "]"
    rewards = [reward_snbt(chapter, quest, i) for i in range(len(quest["rewards"]))]
    if quest["choice"]:
        rewards.append(choice_snbt(chapter, quest))
    if rewards:
        fields["rewards"] = "[" + " ".join(rewards) + "]"
    if quest["icon"]:
        fields["icon"] = text_snbt(quest["icon"])
    if quest["repeat"]:
        fields["can_repeat"] = "true"
    if quest["cooldown"]:
        fields["repeat_cooldown"] = str(quest["cooldown"])
    if quest["any_of"]:
        fields["dependency_requirement"] = text_snbt("one_completed")
    if quest["subtitle"]:
        fields["subtitle"] = text_snbt(quest["subtitle"])
    if quest["shape"]:
        fields["shape"] = text_snbt(quest["shape"])
    if quest["size"]:
        fields["size"] = f"{float(quest['size'])}d"
    if quest["hide_lines"]:
        fields["hide_dependency_lines"] = "true"
    if quest["optional"]:
        fields["optional"] = "true"
    if quest["hidden"]:
        fields["hide_until_deps_complete"] = "true"
    return ["\t\t{"] + [f"\t\t\t{name}: {value}" for name, value in sorted(fields.items())] + ["\t\t}"]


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
