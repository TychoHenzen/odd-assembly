"""What the tests of the five gate forms share: reading a KubeJS script, and a search that must find."""
import os
import re

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kubejs", "server_scripts")


def read_script(name):
    with open(os.path.join(SCRIPTS, name), encoding="utf-8") as handle:
        return handle.read()


def found_in(pattern, text):
    """The match of a pattern, which a test cannot go on without."""
    found = re.search(pattern, text, re.DOTALL)
    if found is None:
        raise AssertionError(f"no match for {pattern}")
    return found
