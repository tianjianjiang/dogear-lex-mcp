import contextlib
import re
import sys
import tempfile
from pathlib import Path

import rdflib

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parent
DG = rdflib.Namespace("https://github.com/tianjianjiang/dogear-lex-mcp/ontology#")
OBO = rdflib.Namespace("http://purl.obolibrary.org/obo/")
CTL = "https://github.com/tianjianjiang/dogear-lex-mcp/shacl-control#"
SH = rdflib.Namespace("http://www.w3.org/ns/shacl#")
INTENT = "docs/intent.md"
SPEC = "docs/spec.md"
PLAN = "docs/plan.md"
DECISION_RECORDS = "docs/adr"
DECISION_RECORD_NAME = f"{DECISION_RECORDS}/«YYYY-MM-DD»-«name».md"
DECISION_RECORD_LOCATOR = f"{DECISION_RECORD_NAME}#«anchor id»"
DECIDING_HEADINGS = ("## Decision", "## Consequences")
PLAN_HEADINGS_THAT_STATE_NOTHING = ("## Design decisions", "## Requirements cited")
CRITERIA_HEADING = "## Success criteria"
DECLARED_CLASSES = (DG.IndicativeStatement, DG.UseCase, DG.UnmodelledStatement)
ANCHOR_ID = r"[a-z0-9]+(?:-[a-z0-9]+)*-v[0-9]+\.[0-9]+\.[0-9]+-sha256-[0-9a-f]{64}"
ANCHOR_LINE = re.compile(rf'^<a name="({ANCHOR_ID})"></a>$')
REFERENCE = re.compile(rf"^({re.escape(INTENT)})#({ANCHOR_ID})$")
DECISION_RECORD = rf"{re.escape(DECISION_RECORDS)}/[0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}-[a-z0-9]+(?:-[a-z0-9]+)*\.md"
UNMODELLED_REFERENCE = re.compile(rf"^({re.escape(INTENT)}|{re.escape(PLAN)}|{DECISION_RECORD})#({ANCHOR_ID})$")
TABLE_REFERENCE = re.compile(rf"^({re.escape(INTENT)}|{re.escape(SPEC)}|{re.escape(PLAN)}|{DECISION_RECORD})#({ANCHOR_ID})$")


TABLE_HEADERS = {
    "decision-axioms.tsv": "source\tlocator\tkind\tsubjects\tobject",
    "out-of-graph-checks.tsv": "source\tlocator\tcheck\twhy the graph cannot hold it\twhere it runs",
    "expected-violations.tsv": "node\tshape\tpath\tconstraint",
}


def table_body(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != TABLE_HEADERS[path.name]:
        sys.exit(f"{path}: the first line is not the header {TABLE_HEADERS[path.name]!r}")
    return [line for line in lines[1:] if line.strip()]


def merged_graph(paths):
    graph = rdflib.Graph()
    for path in paths:
        graph.parse(HERE / path, format="turtle")
    return graph


def undeclared_terms(path):
    graph = merged_graph([path])
    used = {term for triple in graph for term in triple
            if isinstance(term, rdflib.URIRef) and (term in DG or term in OBO)}
    return sorted(used - set(graph.subjects(rdflib.RDF.type)))


def run_declarations(paths):
    undeclared = [f"{path}: {term}" for path in paths for term in undeclared_terms(path)]
    print(f"Declarations: {len(paths)} files; undeclared terms: {undeclared}")
    return 1 if undeclared else 0


@contextlib.contextmanager
def temporary_directory_holding_only_hermit_input():
    shared = tempfile.tempdir
    with tempfile.TemporaryDirectory() as private:
        tempfile.tempdir = private
        try:
            yield
        finally:
            tempfile.tempdir = shared


@temporary_directory_holding_only_hermit_input()
def run_hermit(paths):
    import owlready2

    with tempfile.NamedTemporaryFile(suffix=".nt", delete=False) as handle:
        merged_graph(paths).serialize(handle.name, format="nt", encoding="utf-8")
        ntriples_path = handle.name
    world = owlready2.World()
    with open(ntriples_path, "rb") as source:
        ontology = world.get_ontology("https://github.com/tianjianjiang/dogear-lex-mcp/ontology").load(
            fileobj=source, format="ntriples")
    try:
        with ontology:
            owlready2.sync_reasoner_hermit(world, infer_property_values=False, debug=0)
    except owlready2.OwlReadyInconsistentOntologyError:
        print("HermiT: INCONSISTENT")
        return 2
    unsatisfiable = [cls.iri for cls in world.inconsistent_classes()]
    print(f"HermiT: consistent; unsatisfiable classes: {unsatisfiable}")
    return 1 if unsatisfiable else 0


def shacl_report(paths):
    import pyshacl

    shapes = merged_graph(["shapes.ttl"])
    conforms, report, _ = pyshacl.validate(merged_graph(paths), shacl_graph=shapes, inference="none")
    return conforms, report, shapes


def run_shacl(paths):
    conforms, _, _ = shacl_report(paths)
    print(f"SHACL: conforms {conforms}")
    return 0 if conforms else 1


def run_shacl_negative(paths):
    _, report, shapes = shacl_report(paths)
    found = set()
    for result in report.subjects(rdflib.RDF.type, SH.ValidationResult):
        node = str(report.value(result, SH.focusNode))
        source = report.value(result, SH.sourceShape)
        shape = str(shapes.value(predicate=SH.property, object=source) or source)
        path = str(report.value(result, SH.resultPath))
        component = str(report.value(result, SH.sourceConstraintComponent)).rsplit("#", 1)[1]
        found.add((node, shape, path, component.removesuffix("ConstraintComponent")))
    expected = {(CTL + node.split(":", 1)[1], DG + shape.split(":", 1)[1], DG + path.split(":", 1)[1], constraint)
                for node, shape, path, constraint in (row.split("\t") for row in table_body(HERE / "expected-violations.tsv"))}
    missing = sorted(expected - found)
    unexpected = sorted(found - expected)
    for item in missing:
        print(f"  FAIL not flagged: {item}")
    for item in unexpected:
        print(f"  FAIL flagged without an expected row: {item}")
    if not expected:
        print("  FAIL expected-violations.tsv lists no bad node")
    ok = bool(expected) and not missing and not unexpected
    print(f"SHACL negative: {len(expected)} expected, {len(found)} flagged, "
          f"{'every bad node flagged for the expected reason' if ok else 'mismatch'}")
    return 0 if ok else 1


def lines_outside_fences(lines):
    fenced = False
    for position, line in enumerate(lines):
        if line.startswith(("```", "~~~")):
            fenced = not fenced
        if not fenced:
            yield position, line


def anchor_sections(lines):
    section = None
    found = {}
    unanchored = []
    for position, line in lines_outside_fences(lines):
        if line.startswith("## "):
            section = line
        if line.startswith("### ") and not (position and ANCHOR_LINE.match(lines[position - 1])):
            unanchored.append(line)
        match = ANCHOR_LINE.match(line)
        if match:
            heading = lines[position + 1] if position + 1 < len(lines) else ""
            found[match.group(1)] = section if heading.startswith("### ") else None
    return found, unanchored


def decision_records(folder):
    return {f"{DECISION_RECORDS}/{path.relative_to(folder).as_posix().removesuffix('.fixture')}":
            path.read_text(encoding="utf-8").splitlines() for path in sorted(folder.glob("**/*.md*"))}


def coverage_problems(document, lines, headings, covered):
    problems = []
    for position, heading in headings:
        match = ANCHOR_LINE.match(lines[position - 1]) if position else None
        if not match:
            problems.append(f"heading in {document} without an anchor: {heading}")
        elif f"{document}#{match.group(1)}" not in covered:
            problems.append(f"section of {document} with no rule and not listed as an UnmodelledStatement: {match.group(1)}")
    return problems


def plan_problems(lines, covered):
    stating = [(position, line.rstrip()) for position, line in lines_outside_fences(lines)
               if line.startswith(("## ", "### ")) and line.rstrip() not in PLAN_HEADINGS_THAT_STATE_NOTHING]
    if not stating:
        return [f"no sections found in {PLAN}"]
    return coverage_problems(PLAN, lines, stating, covered)


def decision_record_problems(record, lines, covered):
    if not re.fullmatch(DECISION_RECORD, record):
        return [f"{record} is not named {DECISION_RECORD_NAME}"]
    deciding = [(position, line.rstrip()) for position, line in lines_outside_fences(lines)
                if line.rstrip() in DECIDING_HEADINGS]
    present = {heading for _, heading in deciding}
    problems = [f"heading missing from {record}: {heading}" for heading in DECIDING_HEADINGS if heading not in present]
    return problems + coverage_problems(record, lines, deciding, covered)


def table_rows(path):
    for row in table_body(path):
        source, locator = row.split("\t")[:2]
        yield source, [part.strip() for part in locator.split(";")]


def criterion_locators(graph):
    return sorted(str(locator) for criterion in graph.subjects(rdflib.RDF.type, DG.SuccessCriterion)
                  for locator in graph.objects(criterion, DG.locator))


def locators_of_no_kind(graph):
    kinds = (DG.SuccessCriterion,) + DECLARED_CLASSES
    return sorted(str(individual) for individual in set(graph.subjects(DG.locator, None))
                  if not any((individual, rdflib.RDF.type, kind) in graph for kind in kinds))


def declared_locators(graph):
    return sorted((cls.split("#")[-1], str(locator)) for cls in DECLARED_CLASSES
                  for individual in graph.subjects(rdflib.RDF.type, cls)
                  for locator in graph.objects(individual, DG.locator))


def locator_problems(document, plan, records_folder, graph_paths, table_folder):
    anchors, unanchored = anchor_sections(document.read_text(encoding="utf-8").splitlines())
    criteria = {anchor for anchor, section in anchors.items() if section == CRITERIA_HEADING}
    problems = [f"heading in {INTENT} without an anchor: {heading}" for heading in unanchored]
    if not criteria:
        problems.append(f"no success criteria found under {CRITERIA_HEADING!r} in {INTENT}")
    graph = merged_graph(graph_paths)
    stated = criterion_locators(graph)
    cited = []
    for locator in stated:
        match = REFERENCE.match(locator)
        if not match:
            problems.append(f"individual locator {locator!r} is a malformed anchor reference, "
                            f"expected {INTENT}#«anchor id»")
        elif match.group(2) not in anchors:
            problems.append(f"individual cites a missing anchor: {locator}")
        elif match.group(2) not in criteria:
            problems.append(f"individual without a criterion in {INTENT}: {locator}")
        else:
            cited.append(match.group(2))
    problems += [f"criterion heading in {INTENT} without an individual: {a}" for a in sorted(criteria - set(cited))]
    problems += [f"criterion with more than one individual: {a}" for a in sorted(set(cited)) if cited.count(a) > 1]
    records = decision_records(records_folder)
    spec_anchors, _ = anchor_sections((REPOSITORY / SPEC).read_text(encoding="utf-8").splitlines())
    plan_lines = plan.read_text(encoding="utf-8").splitlines()
    document_anchors = {INTENT: anchors, SPEC: spec_anchors, PLAN: anchor_sections(plan_lines)[0]}
    document_anchors |= {record: anchor_sections(lines)[0] for record, lines in records.items()}
    declared = declared_locators(graph)
    for name, locator in declared:
        unmodelled = name == "UnmodelledStatement"
        match = (UNMODELLED_REFERENCE if unmodelled else REFERENCE).match(locator)
        if not match:
            problems.append(f"{name} individual locator {locator!r} is a malformed anchor reference, "
                            f"expected {INTENT}#«anchor id»{f', {PLAN}#«anchor id» or {DECISION_RECORD_LOCATOR}' if unmodelled else ''}")
        elif match.group(2) not in document_anchors.get(match.group(1), {}):
            problems.append(f"{name} individual cites a missing anchor: {locator}")
    declared_names = {name for name, _ in declared}
    problems += [f"no {cls.split('#')[-1]} locators found" for cls in DECLARED_CLASSES
                 if cls.split("#")[-1] not in declared_names]
    problems += [f"individual with a locator but none of the declared kinds: {individual}"
                 for individual in locators_of_no_kind(graph)]
    covered = {part for _, parts in table_rows(table_folder / "decision-axioms.tsv") for part in parts}
    covered |= {locator for name, locator in declared if name == "UnmodelledStatement"}
    problems += [f"section of {INTENT} with no rule and not listed as an UnmodelledStatement: {anchor}"
                 for anchor in anchors if f"{INTENT}#{anchor}" not in covered]
    problems += plan_problems(plan_lines, covered)
    for record, lines in records.items():
        problems += decision_record_problems(record, lines, covered)
    checked = 0
    for table in ("decision-axioms.tsv", "out-of-graph-checks.tsv"):
        for source, parts in table_rows(table_folder / table):
            for part in parts:
                checked += 1
                if part.startswith(("http://", "https://")):
                    continue
                match = TABLE_REFERENCE.match(part)
                if not match:
                    problems.append(f"{table} {source}: {part!r} is a malformed anchor reference, "
                                    f"expected a URL, {INTENT}#«anchor id», {SPEC}#«anchor id», {PLAN}#«anchor id» or {DECISION_RECORD_LOCATOR}")
                elif match.group(2) not in document_anchors.get(match.group(1), {}):
                    problems.append(f"{table} {source}: row cites a missing anchor: {part}")
    if not checked:
        problems.append("no table locators found")
    print(f"Locators: {len(criteria)} criteria, {len(stated)} individuals, "
          f"{len(declared)} other declared locators, {checked} table locators, {len(records)} decision records; "
          f"{len(problems)} problems")
    return problems


def run_locators(paths):
    problems = locator_problems(REPOSITORY / INTENT, REPOSITORY / PLAN, REPOSITORY / DECISION_RECORDS, paths, HERE)
    for problem in problems:
        print(f"  FAIL {problem}")
    return 1 if problems else 0


def run_locators_negative(paths):
    control = HERE / paths[0]
    expected = sorted((control / "expected-problems.txt").read_text(encoding="utf-8").splitlines())
    found = sorted(locator_problems(control / "intent.md.fixture", control / "plan.md.fixture", control / "adr",
                                    [control / "graph.ttl"], control))
    for problem in sorted(set(expected) - set(found)):
        print(f"  FAIL not reported: {problem}")
    for problem in sorted(set(found) - set(expected)):
        print(f"  FAIL reported without an expected line: {problem}")
    ok = bool(expected) and expected == found
    print(f"Locators negative: {len(expected)} expected problems, {len(found)} reported, "
          f"{'every expected problem reported and no other' if ok else 'mismatch'}")
    return 0 if ok else 1


if __name__ == "__main__":
    runners = {"declarations": run_declarations, "hermit": run_hermit, "shacl": run_shacl,
               "shacl-negative": run_shacl_negative, "locators": run_locators, "locators-negative": run_locators_negative}
    sys.exit(runners[sys.argv[1]](sys.argv[2:]))
