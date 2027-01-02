# ruff: noqa: F401,F811
from test_checks_shared import ENDLESS, HERE, Solver, book, book_entry, check_pack, collections, contextlib
from test_checks_shared import io, mock, needs, os, quest, questbook, re, read_quests, rule, server_scripts
from test_checks_shared import shop, types
from checks import pack as pack_checks, pack_display
from test_checks_gate_fixtures import gate_test_pack, tetrahedrite_gate_test_rules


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
        rules.extend(tetrahedrite_gate_test_rules())
        pack = gate_test_pack()
        reach = types.SimpleNamespace(problems=[], rules=rules, no_adapter=collections.Counter())
        references = mock.Mock(problems=[], unchecked=0, failed_removals=list)
        stubs = {"References": mock.Mock(return_value=references), "read_quests": mock.Mock(return_value=files),
                 "quest_problems": mock.Mock(return_value=[]), "coil_problems": mock.Mock(return_value=[]),
                 "field_core_problems": mock.Mock(return_value=[])}
        printed = io.StringIO()
        with mock.patch.multiple(pack_checks, **stubs), \
                mock.patch.object(pack_display, "machine_gate_items", return_value=machine_gates or {}), \
                mock.patch.multiple(check_pack, station_findings=mock.Mock(return_value=({}, list(forms))),
                                    read_allowlist=mock.Mock(return_value={})), \
                mock.patch.object(check_pack.world, "START", {"a:log": ENDLESS}):
            with contextlib.redirect_stdout(printed):
                return check_pack.check(pack, reach), printed.getvalue()

    def real_book(self):
        quests = read_quests(os.path.join(os.path.dirname(HERE), "config", "ftbquests"))
        book = questbook.read_book(quests)
        return book, {quest.where: quest for quest in book.values()}
