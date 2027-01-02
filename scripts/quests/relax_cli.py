"""Command-line reporting for compact quest layout proposals."""
import argparse
import importlib
import json

from relax_chapters import cross_chapter_dependencies
from relax_layout import propose


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", help="chapter module, for example blood")
    args = parser.parse_args()
    source = importlib.import_module(f"chapters.{args.chapter}")
    try:
        result = propose(args.chapter, source)
    except ValueError as error:
        parser.error(str(error))
    report = {
        "units": ["width", "height", "longest_edge", "total_edge_length"],
        "cross_chapter_dependencies": cross_chapter_dependencies(args.chapter, source),
        **result,
    }
    print(json.dumps(report, indent=2))
