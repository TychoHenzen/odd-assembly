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
    classified = [(text, matches_for_problem(text, name, allowed)) for text, name in problems]
    return open_problems(classified) + unused_allowlist_entries(classified, allowed), used_allowlist_names(classified)


def open_problems(classified):
    return [text for text, matches in classified if not matches]


def used_allowlist_names(classified):
    return set().union(*(matches for _, matches in classified))


def unused_allowlist_entries(classified, allowed):
    used = used_allowlist_names(classified)
    return [f"allowlist.txt line {allowed[name]}: {name} matches no problem, so delete it"
            for name in allowed.keys() - used]


def matches_for_problem(text, name, allowed):
    words = problem_words(text, name)
    return words & allowed.keys()


def problem_words(text, name):
    if name:
        return {name}
    return {word.strip(",") for word in text.split()}
