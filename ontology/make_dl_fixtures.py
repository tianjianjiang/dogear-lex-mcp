import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "decision-axioms.tsv"
HEADER = "source\tlocator\tkind\tsubjects\tobject"
FIXTURES = HERE / "fixtures"
PREFIXES = """@prefix dg: <https://github.com/tianjianjiang/dogear-lex-mcp/ontology#> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix ctl: <https://github.com/tianjianjiang/dogear-lex-mcp/dl-control#> .

"""
INCONSISTENT = "inconsistent"


def local(term):
    return term.split(":", 1)[1]


def outside(cls, superclass):
    return f"ctl:x a {cls} , [ a owl:Class ; owl:complementOf {superclass} ] .\n"


def related(cls, prop, target):
    return f"ctl:x a {cls} ; {prop} ctl:y .\nctl:y a {target} .\n"


def never_related(cls, prop, target):
    return (f"ctl:x a {cls} , [ a owl:Restriction ; owl:onProperty {prop} ; "
            f"owl:maxQualifiedCardinality \"0\"^^<http://www.w3.org/2001/XMLSchema#nonNegativeInteger> ; owl:onClass {target} ] .\n")


def member_of_both(cls, other):
    return f"ctl:x a {cls} , {other} .\n"


def declarations(subjects, obj):
    *properties, target = obj.split()
    classes = sorted({*subjects, target})
    return "".join([f"{c} a owl:Class .\n" for c in classes] +
                   [f"{p} a owl:ObjectProperty .\n" for p in properties]) + "\n"


def controls_for(kind, subjects, obj):
    if kind == "subclass-of":
        return [(f"subclass-{local(s)}-{local(obj)}", outside(s, obj)) for s in subjects]
    if kind == "disjoint-with":
        return [(f"disjoint-{local(s)}-{local(obj)}", member_of_both(s, obj)) for s in subjects]
    prop, target = obj.split()
    if kind == "never-relates":
        return [(f"never-{local(s)}-{local(prop)}-{local(target)}", related(s, prop, target)) for s in subjects]
    if kind == "must-relate":
        return [(f"must-{local(s)}-{local(prop)}-{local(target)}", never_related(s, prop, target)) for s in subjects]
    sys.exit(f"{TABLE.name}: unknown kind {kind}")


def controls():
    lines = TABLE.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != HEADER:
        sys.exit(f"{TABLE.name}: the first line is not the header {HEADER!r}")
    rows = lines[1:]
    found = {}
    for number, line in enumerate(rows, start=2):
        if not line.strip():
            continue
        source, locator, kind, subjects, obj = line.split("\t")
        if not subjects.split():
            sys.exit(f"{TABLE.name}:{number}: row {source} names no subject, so it would get no control")
        for name, body in controls_for(kind, subjects.split(), obj):
            path = FIXTURES / f"dl-{source}-{name}.ttl"
            if path.name in found:
                sys.exit(f"{TABLE.name}:{number}: duplicate control {path.name}")
            found[path.name] = (path, PREFIXES + declarations(subjects.split(), obj) + body, source, locator, kind)
    return found


def write():
    wanted = controls()
    stale = sorted(p.name for p in FIXTURES.glob("dl-*.ttl") if p.name not in wanted)
    if stale:
        sys.exit(f"not generated from {TABLE.name}, move aside first: {', '.join(stale)}")
    differing = sorted(p.name for p, text, *_ in wanted.values()
                       if p.exists() and p.read_text(encoding="utf-8") != text)
    if differing:
        sys.exit(f"differs from {TABLE.name}, move aside first: {', '.join(differing)}")
    for path, text, *_ in wanted.values():
        path.write_text(text, encoding="utf-8")
    print(f"wrote {len(wanted)} DL controls from {TABLE.name}")
    return 0


def check():
    wanted = controls()
    present = {p.name for p in FIXTURES.glob("dl-*.ttl")}
    problems = [f"missing {n}" for n in sorted(set(wanted) - present)]
    problems += [f"not generated from {TABLE.name}: {n}" for n in sorted(present - set(wanted))]
    problems += [f"differs from {TABLE.name}: {n}" for n, (p, text, *_) in sorted(wanted.items())
                 if n in present and p.read_text(encoding="utf-8") != text]
    for problem in problems:
        print(f"  FAIL {problem}")
    print(f"DL controls: {len(wanted)} generated from {TABLE.name}, {len(present)} present, {len(problems)} problems")
    return 1 if problems else 0


def listing():
    for path, _, source, locator, kind in controls().values():
        print(f"fixtures/{path.name}\t{INCONSISTENT}\t{source}\t{locator}\t{kind}")
    return 0


if __name__ == "__main__":
    modes = {"write": write, "check": check, "list": listing}
    sys.exit(modes[sys.argv[1]]())
