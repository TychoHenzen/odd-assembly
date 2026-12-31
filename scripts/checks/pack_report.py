"""Prints the problems found by the pack checks."""


def report_problems(problems, allowed):
    open_problems, used = classify_problems(problems, allowed)
    if not open_problems:
        print(f"PASS: no problems, {len(used)} accepted exceptions")
        return 0
    print("Problems:")
    print("\n".join(f"  {text}" for text in open_problems))
    print(f"FAIL: {len(open_problems)} problems")
    return 1


def classify_problems(problems, allowed):
    used = set()
    open_problems = []
    for text, name in problems:
        words = {name} if name else {word.strip(",") for word in text.split()}
        matches = words & allowed.keys()
        used.update(matches)
        if not matches:
            open_problems.append(text)
    open_problems.extend(f"allowlist.txt line {allowed[name]}: {name} matches no problem, so delete it"
                         for name in allowed.keys() - used)
    return open_problems, used
