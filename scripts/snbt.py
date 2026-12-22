"""Reads SNBT, the text form of Minecraft data that FTB Quests stores quests in."""
import re

_TOKEN = re.compile(r'''\s*(?:([{}\[\]:,])|"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)'|([^\s{}\[\]:,"']+))''')
_NUMBER = re.compile(r"[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?[bslfdBSLFD]?")


def parse(text):
    """Returns dicts, lists, strings, numbers and booleans. FTB Quests separates
    entries with line breaks or spaces, so commas are optional."""
    tokens = []
    pos, end = 0, len(text.rstrip())
    while pos < end:
        match = _TOKEN.match(text, pos)
        if not match:
            raise ValueError(f"bad SNBT at character {pos}: {text[pos:pos + 30]!r}")
        pos = match.end()
        mark, double, single, bare = match.groups()
        if mark:
            tokens.append(("mark", mark))
        elif bare:
            tokens.append(("bare", bare))
        else:
            tokens.append(("text", re.sub(r"\\(.)", r"\1", double if double is not None else single)))
    value, index = _value(tokens, 0)
    if index != len(tokens):
        raise ValueError("SNBT continues after its end")
    return value


def _value(tokens, i):
    kind, token = tokens[i]
    if kind == "text":
        return token, i + 1
    if kind == "bare":
        return _bare(token), i + 1
    if token == "{":
        result, i = {}, i + 1
        while tokens[i] != ("mark", "}"):
            if tokens[i + 1] != ("mark", ":"):
                raise ValueError(f"SNBT key {tokens[i][1]!r} has no colon")
            result[tokens[i][1]], i = _value(tokens, i + 2)
            i += tokens[i] == ("mark", ",")
        return result, i + 1
    if token == "[":
        result, i = [], i + 1
        while tokens[i] != ("mark", "]"):
            value, i = _value(tokens, i)
            result.append(value)
            i += tokens[i] == ("mark", ",")
        return result, i + 1
    raise ValueError(f"unexpected {token!r} in SNBT")


def _bare(token):
    if token in ("true", "false"):
        return token == "true"
    if _NUMBER.fullmatch(token):
        digits = token.rstrip("bslfdBSLFD")
        return float(digits) if token[-1] in "fdFD" or "." in digits else int(digits)
    return token
