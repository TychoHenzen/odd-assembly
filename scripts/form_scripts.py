"""Finds the recipes in a KubeJS script that make an item, for the tests of the forms.

A recipe is often written over several lines, so the script is first cut into statements, and a
part counts as made only where it sits in an output of a statement and not in an input.
"""
import re

# Methods whose whole argument list is an output.
OUTPUT_CALLS = re.compile(r"\b(?:itemOutputs|outputFluids|lycheeDrop)\(")
# Methods whose first argument is the output, as in event.shaped('odd:part', ...).
FIRST_ARGUMENT_CALLS = re.compile(
    r"\b(?:shaped|shapeless|smelting|blasting|smoking|campfireCooking|stonecutting|smithing)\(\s*")
# Keys of a recipe written as a JSON object that hold the output.
OUTPUT_KEYS = re.compile(r"\b(?:result|results|output|outputs|fluidResult)\s*:\s*")
OPENING = "([{"
CLOSING = ")]}"


def balance(code):
    """How many more brackets the line opens than it closes."""
    return sum(map(code.count, OPENING)) - sum(map(code.count, CLOSING))


def code_lines(text):
    """The lines of a script without their comments or their indent."""
    return (line.split("//")[0].strip() for line in text.splitlines())


def continues(code, depth):
    """Whether the line belongs to the statement before it: a bracket is open, or it carries on a chain."""
    return depth > 0 or code.startswith(".")


def statements(text):
    """The statements of a script. Lines join while a bracket is open or the next line continues a chain."""
    current, depth = [], 0
    for code in code_lines(text):
        if current and not continues(code, depth):
            yield " ".join(current)
            current, depth = [], 0
        current.append(code)
        depth += balance(code)
    if current:
        yield " ".join(current)


def group(text, start):
    """The text from start up to the bracket that closes the one that is open there, or up to a comma."""
    depth = 0
    for index in range(start, len(text)):
        char = text[index]
        depth += (char in OPENING) - (char in CLOSING)
        if depth < 0 or (depth == 0 and char == ","):
            return text[start:index]
    return text[start:]


def outputs(statement):
    """The pieces of the statement that name what a recipe puts out."""
    for match in OUTPUT_CALLS.finditer(statement):
        yield group(statement, match.end())
    for match in OUTPUT_KEYS.finditer(statement):
        yield group(statement, match.end())
    for match in FIRST_ARGUMENT_CALLS.finditer(statement):
        yield group(statement, match.end())


def makes_item(statement, item):
    """Whether a recipe in the statement puts out the item, written as mod:name."""
    return any(re.search(rf"{re.escape(item)}\b", piece) for piece in outputs(statement))


def makes(statement, part):
    """Whether a recipe in the statement puts out odd:<part>."""
    return makes_item(statement, f"odd:{part}")
