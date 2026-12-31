# ruff: noqa: F401,F811
from test_checks_shared import References, fake_exports, importlib, re


class ReferenceTestFixture:
    def problems(self, script):
        references = References(fake_exports())
        references.check_script("x.js", script)
        return references.problems

    @staticmethod
    def shaped_recipe(script, head, id_name):
        """Returns the ingredient table of the shaped recipe that opens with head and ends with .id(id_name)."""
        found = re.search(re.escape(head) + r" \{(.*?)\}\)\.id\(" + id_name + r"\)", script, re.S)
        if found is None:
            raise AssertionError(f"the recipe {id_name} moved")
        return found.group(1)

    def guide(self, name):
        """Returns the module of a mod guide chapter and its quests by key."""
        module = importlib.import_module(f"chapters.guide_{name}")
        return module, {entry["key"]: entry for entry in module.QUESTS}

    def asked(self, quests):
        return [task["item"] for entry in quests.values() for task in entry["tasks"] if task["type"] == "item"]
