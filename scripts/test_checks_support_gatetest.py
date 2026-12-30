# ruff: noqa: F401,F811
from test_checks_shared import ENDLESS, HERE, Solver, book, book_entry, check_pack, collections, contextlib
from test_checks_shared import io, mock, needs, os, quest, questbook, re, read_quests, rule, server_scripts
from test_checks_shared import shop, types


class GateTestFixture:
    def assembler_inputs(self, name, recipe):
        """The item inputs of one assembler recipe of a server script, as the script writes them."""
        found = re.search(rf"assembler\('{recipe}'\)\s*\.itemInputs\((.*?)\)\s*\.itemOutputs",
                          server_scripts()[name], re.S)
        self.assertIsNotNone(found, recipe)
        return " ".join(found.group(1).split())

    def scripts_with(self, words):
        """The names of the server scripts that hold the words."""
        return [name for name, text in server_scripts().items() if words in text]

    def book(self, *quests, shop=()):
        """Quest files as read_quests gives them. A quest is (id, title, [keys], [prerequisite IDs], extra fields)."""
        groups = [{"id": "G", "title": "Main"}, {"id": "S", "title": "Shop"}]
        one = {"filename": "one", "id": "C1", "title": "1. One", "group": "G", "order_index": 0}
        shop_chapter = {"filename": "shop", "id": "C2", "title": "Shop", "group": "S", "order_index": 1}
        return {"quests/chapter_groups.snbt": {"chapter_groups": groups},
                "quests/chapters/one.snbt": {**one, "quests": [book_entry(spec) for spec in quests]},
                "quests/chapters/shop.snbt": {**shop_chapter, "quests": [book_entry(spec) for spec in shop]}}

    def order_problems(self, files):
        rules = [rule("mesh", ["a:log"], "a:mesh"), rule("pieces", ["a:mesh"], "a:pieces"),
                 rule("ingot", ["a:pieces"], "a:ingot")]
        start = {"a:log": ENDLESS, "a:dust": ENDLESS}
        return list(needs.order_problems(files, Solver(rules, start), start))

    def run_check(self, files, forms=(), machine_gates=None):
        """Runs check_pack.check on a book of these quest files, and returns (exit code, printed text).
        forms are the problems that the stations and the forms of crafting would report."""
        rules = [rule("mesh", ["a:log"], "a:mesh"), rule("pieces", ["a:mesh"], "a:pieces")]
        pack = types.SimpleNamespace(
            items={"a:mesh": 1, "a:pieces": 1}, unwritten_recipes=[],
            recipes=[{
                "id": "gtceu:chemical_reactor/plastic_printed_circuit_board",
                "json": {
                    "inputs": {"item": [{"content": {"ingredient": {"item": "gtceu:plastic_circuit_board"}}}]},
                    "outputs": {"item": [{"content": {"ingredient": {"item": "gtceu:plastic_printed_circuit_board"}}}]}
                }
            }])
        reach = types.SimpleNamespace(problems=[], rules=rules, no_adapter=collections.Counter())
        references = mock.Mock(problems=[], unchecked=0, failed_removals=list)
        stubs = {"References": mock.Mock(return_value=references), "read_quests": mock.Mock(return_value=files),
                 "quest_problems": mock.Mock(return_value=[]), "coil_problems": mock.Mock(return_value=[]),
                 "field_core_problems": mock.Mock(return_value=[]),
                 "station_findings": mock.Mock(return_value=({}, list(forms))),
                 "machine_gate_items": mock.Mock(return_value=machine_gates or {}),
                 "read_allowlist": mock.Mock(return_value={})}
        printed = io.StringIO()
        with mock.patch.multiple(check_pack, **stubs), mock.patch.object(check_pack.world, "START", {"a:log": ENDLESS}):
            with contextlib.redirect_stdout(printed):
                return check_pack.check(pack, reach), printed.getvalue()

    def real_book(self):
        quests = read_quests(os.path.join(os.path.dirname(HERE), "config", "ftbquests"))
        book = questbook.read_book(quests)
        return book, {quest.where: quest for quest in book.values()}
