"""The scan for the stone insulator (docs/ROADMAP.md, section 7.9). Only a chisel
makes one. The scan reads the pack's scripts and data files for any other mention
of the insulator that is not a comment, an ingredient key or an input of a
GregTech recipe, because such a mention may be a recipe that makes it."""
import glob
import os
import re

from .rechiseled import ROOT

INSULATOR = "stone_insulator"
# The only calls whose arguments may hold the insulator: a GregTech recipe's inputs.
INPUT_CALLS = ("itemInputs",)
# A shaped recipe's ingredient key, such as "I: 'odd:stone_insulator'".
KEY_LINE = re.compile(r"\s*[A-Z]:\s*['\"`][\w:]*" + INSULATOR + r"['\"`],?\s*")


def call_around(text, end):
    """The name of the call whose argument list holds text[end], or "" outside one."""
    depth = 0
    for at in range(end - 1, -1, -1):
        depth += (text[at] == ")") - (text[at] == "(")
        if depth < 0:
            return re.split(r"\W+", text[:at].rstrip())[-1]
    return ""


def line_at(text, start):
    return text[text.rfind("\n", 0, start) + 1:].split("\n", 1)[0]


def is_input_use(text, start):
    """True for a comment, an ingredient key or an argument of itemInputs."""
    line = line_at(text, start)
    if line.lstrip().startswith("//") or KEY_LINE.fullmatch(line):
        return True
    return call_around(text, start) in INPUT_CALLS


def stray_insulator_uses(files):
    """Every place in the given files (name to text) where the stone insulator is
    more than a comment, an ingredient key or an input of a GregTech recipe. Any
    other mention may be a recipe that makes it without a chisel, whatever the
    call, the quote or the shape of its output."""
    return [f"{name}:{text.count(chr(10), 0, found.start()) + 1}: {line_at(text, found.start()).strip()}"
            for name, text in files.items() for found in re.finditer(INSULATOR, text)
            if not is_input_use(text, found.start())]


def read_text(path):
    with open(path, encoding="utf-8", newline="") as file:
        return file.read()


def insulator_files(root=ROOT):
    """The texts that can add a recipe: the KubeJS server scripts, and the data
    files except the pack's own chiseling groups, which are the chisel."""
    scripts = glob.glob(os.path.join(root, "kubejs", "server_scripts", "*.js"))
    data = glob.glob(os.path.join(root, "kubejs", "data", "**", "*.json"), recursive=True)
    paths = scripts + [path for path in data if os.path.basename(os.path.dirname(path)) != "chiseling_recipes"]
    return {os.path.relpath(path, root).replace(os.sep, "/"): read_text(path) for path in sorted(paths)}
