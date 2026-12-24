"""The quests of the book as the order check reads them, outside the shops."""

# The chapter group whose chapters are the shops, by its title in chapter_groups.snbt.
SHOP_GROUP = "Shop"


def asked(task):
    """Returns the key that a task asks for, and None for a task that asks for nothing."""
    if task.get("type") == "fluid":
        return "fluid:" + task["fluid"]
    if task.get("type") != "item":
        return None
    item = task["item"]
    if isinstance(item, dict):
        return item["id"]
    return item


class Quest:
    """What the check needs to know about one quest of the book."""

    def __init__(self, data, quest, chapter):
        self.id = quest["id"]
        self.where = f"{data.get('title', data['filename'])} / {quest.get('title', quest['id'])}"
        self.chapter = chapter
        self.optional = bool(quest.get("optional"))
        self.after = list(quest.get("dependencies", ()))
        self.any_of = quest.get("dependency_requirement") == "one_completed"
        self.keys = [key for key in map(asked, quest.get("tasks", ())) if key]

    def wants(self, tracked):
        """The tracked keys that a required quest asks for. An optional quest is never the one to wait for."""
        if self.optional:
            return []
        return [key for key in self.keys if key in tracked]


def shop_groups(quests):
    return {group["id"] for data in quests.values() for group in data.get("chapter_groups", ())
            if group["title"] == SHOP_GROUP}


def read_book(quests):
    """Returns {quest ID: Quest} for every quest outside the shops, in the order of the book."""
    shops = shop_groups(quests)
    chapters = sorted(quests.values(), key=lambda data: data.get("order_index", 0))
    return {quest["id"]: Quest(data, quest, data["id"])
            for data in chapters if data.get("group") not in shops for quest in data.get("quests", ())}


def askers_of(book, tracked):
    """Maps each tracked key to the IDs of the required quests that ask for it."""
    found = {}
    for quest in book.values():
        for key in quest.wants(tracked):
            found.setdefault(key, []).append(quest.id)
    return found
