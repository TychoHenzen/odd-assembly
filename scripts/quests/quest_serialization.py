"""Serialize quest data into the SNBT files read by FTB Quests."""
import json

from quest_ids import part_id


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
