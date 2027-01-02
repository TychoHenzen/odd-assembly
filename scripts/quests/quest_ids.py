"""Create stable identifiers for FTB Quests data."""
import hashlib


def qid(*parts):
    """Build an ID that remains stable and fits FTB Quests' signed integer reader."""
    number = int(hashlib.md5("/".join(parts).encode()).hexdigest()[:16], 16)
    return f"{number & 0x7FFF_FFFF_FFFF_FFFF:016X}"


def part_id(chapter, quest, kind, index):
    number = [str(index)] if index or kind != "task" else []
    return qid(chapter, quest["key"], kind, *number)


def dependency(chapter, name):
    """Turns "key" or "chapter/key" into (chapter, key)."""
    return tuple(name.split("/", 1)) if "/" in name else (chapter, name)
