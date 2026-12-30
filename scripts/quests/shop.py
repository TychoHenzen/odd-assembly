"""What the shop sells, and the generator of its chapters.

What each page sells is in the modules of stock/, as (item, amount, title) entries that SHOP lists
in page order. Their price comes from prices.py. A buy quest opens after the first quest that asks
for the item, so the shop only sells what the player has made before. To sell something new, some
quest must ask for it. An item that a page sold once keeps its page, and a new item goes to the page
of the earliest tier at which a player can make it.

What an unusual craft makes is not for sale: machine casings and hulls, frames,
mechanisms, runes, slates, blank runes, manasteel, livingrock, livingwood, latex, Lychee's
diamonds, clad steel, charged certus, coils, machine cores, wafers and junctions. Their materials are
cheap, so the shop would be easier than
automating them (docs/ROADMAP.md, section 3, rule 2). An item that only contains one of
them, such as a circuit, may be sold. goods.py says which items a quest asks for count as a raw material
or a part, and so have to be sold unless a reason there keeps them out. Tools, storage and other handy
blocks need no entry: the list of them in stock/ stays as it is.
"""
import math
from types import SimpleNamespace

import goods
import layout
from quest_data import check, item, quest, reward
from stock import ev, hv, lv, mv, steam

GROUP = "shop"
COLUMNS = 8
# The highest coin that a price or a reward may use. A player holds no coin of a tier that they
# have not reached, so only the HV shop and the HV chapter go above aluminium.
MV_COIN = "odd:aluminium_coin"
TOP_COIN = {"hv": "odd:stainless_steel_coin", "ev": "odd:titanium_coin"}
# The icon of each section heading. A heading must not look like goods, so no page sells its icon and none
# looks like a thing that a page sells. The Steam page sells drawers and vaults, which look like a chest, so
# a lantern heads Quality of Life (judged on the frames of test-client.ps1 -QuestFrames).
HEADING_ICONS = {"Raw Materials": "minecraft:iron_pickaxe", "Components": "minecraft:comparator",
                 "Quality of Life": "minecraft:lantern"}


SHOP = [steam.PAGE, lv.PAGE, mv.PAGE, hv.PAGE, ev.PAGE]

HELP = ("Click a coin task to pay, then take your goods. A quest here opens when you have made the item "
        "yourself, and you can buy it again and again. Coins must be in your inventory, not in your wallet, "
        "and an ATM gives change.")


def first_quests(modules):
    """Returns {item: (chapter, key)} of the first quest that asks for each item. Chapters and
    their quests are in the order a player meets them, but a quest that another one depends
    on always comes first."""
    quests = {(chapter, entry["key"]): entry for chapter, module in modules.items() for entry in module.QUESTS}
    first, seen = {}, set()

    def visit(where):
        if where in seen or where not in quests:
            return
        seen.add(where)
        for name in quests[where]["after"]:
            visit(layout.chapter_and_name(where[0], name))
        for task in quests[where]["tasks"]:
            if task["type"] == "item":
                first.setdefault(task["item"], where)

    for where in quests:
        visit(where)
    return first


def sold_items():
    """Returns the set of items that some shop page sells."""
    return {name for _, _, _, groups in SHOP for entries in groups.values() for name, _, _ in entries}


def asked_items(modules):
    """Returns one (chapter, quest, item) row for each item that a quest asks for, so callers need no nested loop."""
    return [(chapter, entry, task["item"]) for chapter, module in modules.items() for entry in module.QUESTS
            for task in entry["tasks"] if task["type"] == "item"]


def asked_goods(modules):
    """Returns (chapter, quest, item) for each raw material or part that a quest asks for."""
    return [found for found in asked_items(modules) if goods.is_good(found[2])]


def unsold_problems(modules):
    """Returns one problem for each quest that asks for a raw material or a part that no shop page sells
    and no reason in goods.py keeps out."""
    sold = sold_items()
    return [f'{chapter}/{entry["key"]} ("{entry["title"]}"): asks for {name}, which no shop sells and no '
            "reason in goods.py keeps out of the shop"
            for chapter, entry, name in asked_goods(modules) if name not in sold and not goods.reason_to_keep_out(name)]


def heading_problems(key, groups):
    """Returns one problem for each heading of a page that shows the icon of something that the page sells."""
    sold_here = {entry[0] for entries in groups.values() for entry in entries}
    return [f"shop {key}: the heading {group} shows {HEADING_ICONS[group]}, which the page sells"
            for group in groups if HEADING_ICONS[group] in sold_here]


def label(count, name):
    if count == 1:
        return name
    return f"{count} {name}"


class Page:
    """Builds the quests of one shop page, section by section from the top."""

    def __init__(self, key, first, prices):
        self.key, self.first, self.prices = key, first, prices
        self.y, self.problems = 0, []

    def cannot_sell(self, sold):
        """Returns why the page cannot sell the item, or None."""
        known = (("no quest asks for it", self.first), ("it has no cost", self.prices.cost))
        missing = [what for what, items in known if sold not in items]
        if not missing:
            return None
        return f"shop {self.key}: cannot sell {sold}, because {' and '.join(missing)}"

    def heading(self, group):
        key = group.lower().replace(" ", "_")
        return quest(key, group, 0, self.y, check(), text=HELP, icon=HEADING_ICONS[group])

    def buy(self, entry, index):
        """Returns the buy quest of an entry, the `index`th of its section."""
        sold, count, name = entry
        prices = self.prices.price(sold, count, TOP_COIN.get(self.key, MV_COIN))
        if self.key == "ev":
            coin_worth = dict(self.prices.coins)
            amount = sum(coin_worth[coin] * amount for coin, amount in prices)
            titanium = "odd:titanium_coin"
            prices = [(titanium, max(1, math.ceil(amount / coin_worth[titanium])))]
        cost = [item(coin, amount, consume=True) for coin, amount in prices]
        return quest("buy_" + sold.replace(":", "_"), label(count, name),
                     1.5 + index % COLUMNS, self.y + index // COLUMNS, cost,
                     after=["/".join(self.first[sold])], rewards=reward(sold, count, team=True), icon=sold, repeat=True)

    def sellable(self, entries):
        """Returns the (index, entry) pairs that the page can sell, and notes why it cannot sell the others."""
        rows = []
        for index, entry in enumerate(entries):
            why = self.cannot_sell(entry[0])
            if why:
                self.problems.append(why)
                continue
            rows.append((index, entry))
        return rows

    def section(self, group, entries):
        """Returns the quests of one section, and moves down below it."""
        quests = [self.heading(group)] + [self.buy(entry, index) for index, entry in self.sellable(entries)]
        self.y += (len(entries) - 1) // COLUMNS + 2
        return quests

    def build(self, groups):
        """Returns (quests, problems). The heading problems come last, after the ones of the entries."""
        quests = [found for group, entries in groups.items() for found in self.section(group, entries)]
        return quests, self.problems + heading_problems(self.key, groups)


def build(modules, prices):
    """Returns ({chapter key: chapter}, problems). An item that no quest asks for or that has no cost is left out."""
    first = first_quests(modules)
    chapters, problems = {}, []
    for key, title, icon, groups in SHOP:
        quests, found = Page(key, first, prices).build(groups)
        problems += found
        # Linear, so that the book never offers a buy quest that is still locked.
        chapters[f"shop_{key}"] = SimpleNamespace(TITLE=title, ICON=icon, GROUP=GROUP, QUESTS=quests, LINEAR=True)
    return chapters, problems


def add_rewards(modules, prices):
    """Adds a coin reward to every quest that asks for items. They go last, because the order
    of rewards decides their IDs."""
    problems = []
    for chapter, module in modules.items():
        for entry in module.QUESTS:
            stacks = [(task["item"], task["count"]) for task in entry["tasks"] if task["type"] == "item"]
            unknown = [name for name, _ in stacks if name not in prices.cost]
            problems += [f"{chapter}/{entry['key']}: {name} has no cost, so give its raw materials a value in values.py"
                         for name in unknown]
            if stacks and not unknown and not entry["repeat"]:
                top = getattr(module, "COIN", MV_COIN)
                entry["rewards"] += [reward(coin, count, team=True) for coin, count in prices.reward(stacks, top)]
    return problems
