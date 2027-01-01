#!/usr/bin/env bash
set -u
cd "$(dirname "$0")"

failures=0
checks=0

expect() {
  local label="$1" want_status="$2" must_contain="$3"
  shift 3
  local output status
  output=$("$@" 2>&1 < /dev/null)
  status=$?
  checks=$((checks + 1))
  printf '%s\n' "$output" | grep -E '^(SHACL|HermiT|Declarations|Locators|DL controls|Anchor control|verify-anchors: [^d]|  FAIL)' | sed 's/^/  /'
  if [ "$status" -eq "$want_status" ] && printf '%s\n' "$output" | grep -q -- "$must_contain"; then
    echo "PASS (exit $status as expected): $label"
  else
    echo "UNEXPECTED (exit $status, wanted $want_status and '$must_contain'): $label"
    printf '%s\n' "$output" | tail -n 25
    failures=$((failures + 1))
  fi
}

SMITH_COMMIT=505c1767c6b2f53acde1623b762cfe65208347d9
VERIFY_ANCHORS_SHA256=607a7d3e279a8fdaf7c8ddccb209cfab6411aec7fb3d509757847cecee5b993e
if ! work=$(mktemp -d); then
  echo "could not create a temporary folder" >&2
  exit 2
fi

if [ -n "${SMITH_VERIFY_ANCHORS:-}" ]; then
  verify_anchors="$SMITH_VERIFY_ANCHORS"
  verify_anchors_source="$SMITH_VERIFY_ANCHORS, not hash-checked"
  if [ ! -f "$verify_anchors" ]; then
    echo "SMITH_VERIFY_ANCHORS names no file: $verify_anchors" >&2
    exit 2
  fi
else
  if ! command -v shasum > /dev/null; then
    echo "shasum is not installed, so the download of verify-anchors.sh cannot be checked" >&2
    exit 2
  fi
  verify_anchors="$work/verify-anchors.sh"
  verify_anchors_source="smith commit $SMITH_COMMIT, SHA-256 checked"
  if ! curl -fsSL -o "$verify_anchors" \
      "https://raw.githubusercontent.com/tianjianjiang/smith/$SMITH_COMMIT/smith-axiom-identifier/scripts/verify-anchors.sh"; then
    echo "could not download verify-anchors.sh at smith commit $SMITH_COMMIT" >&2
    exit 2
  fi
  downloaded_sha256=$(shasum -a 256 "$verify_anchors" | cut -d ' ' -f 1)
  if [ "$downloaded_sha256" != "$VERIFY_ANCHORS_SHA256" ]; then
    echo "verify-anchors.sh at smith commit $SMITH_COMMIT has SHA-256 $downloaded_sha256, expected $VERIFY_ANCHORS_SHA256" >&2
    exit 2
  fi
fi

anchor_control() {
  local repository="$work/anchor-control"
  mkdir -p "$repository/docs"
  git -C "$repository" init -q
  cp fixtures/anchor-control/intent.md.fixture "$repository/docs/intent.md"
  git -C "$repository" add docs/intent.md
  local output status
  output=$(sh "$verify_anchors" "$repository" 2>&1)
  status=$?
  if [ "$status" -eq 1 ] && [ "$(printf '%s\n' "$output" | grep -v ' checked, ' | sort)" = "$(sort fixtures/anchor-control/expected-problems.txt)" ]; then
    echo "Anchor control: exit 1, every expected problem reported and no other"
    return 0
  fi
  printf '%s\n' "$output" | sed 's/^/  FAIL /'
  return 1
}

py_cmd=(uv run --quiet --no-project --with rdflib==7.6.0 --with pyshacl==0.40.1 --with owlready2==0.51 python -I check.py)
graph=(intent.ttl spec.ttl plan.ttl)

echo "== Anchors: verify-anchors.sh ($verify_anchors_source) on this checkout, and its negative control"
expect "Every anchor and document reference in the tracked Markdown matches" 0 " 0 problems" sh "$verify_anchors" ..
expect "verify-anchors.sh reports the problems planted in fixtures/anchor-control" 0 "every expected problem reported" anchor_control

echo "== Closed world: SHACL on the success criteria, indicative statements, use cases and statements listed as dg:UnmodelledStatement, and every success criterion of docs/intent.md has exactly one individual, every anchored section of docs/intent.md has a rule in decision-axioms.tsv or is listed in intent.ttl with the reason and the check that covers it, every section of docs/plan.md, other than the introduction to Design decisions and the list Requirements cited, is anchored and has a rule or is listed in plan.ttl in the same way, every decision record in docs/adr/ is named by its date and has an anchored Decision section and an anchored Consequences section that meet the same condition, every docs/intent.md reference in the graph and the tables names an anchor of docs/intent.md, every docs/spec.md reference in the tables names an anchor of docs/spec.md, every docs/plan.md reference in the graph and the tables names an anchor of docs/plan.md, every docs/adr/ reference in the graph and the tables names an anchor of that decision record"
expect "SHACL on the success criteria, indicative statements, use cases and statements listed as dg:UnmodelledStatement" 0 "conforms True" "${py_cmd[@]}" shacl "${graph[@]}"
expect "SHACL flags every bad node in fixtures/shacl-invalid.ttl for the node, shape, path and constraint listed in expected-violations.tsv" 0 "every bad node flagged" "${py_cmd[@]}" shacl-negative fixtures/shacl-invalid.ttl
expect "Locators match docs/intent.md, docs/spec.md, docs/plan.md and docs/adr/, and every anchored section of docs/intent.md, every section of docs/plan.md that states something, and every Decision and Consequences section of a decision record, has a rule or a listed reason" 0 "; 0 problems" "${py_cmd[@]}" locators "${graph[@]}"
expect "Locator check reports every problem planted in fixtures/locator-control" 0 "every expected problem reported" "${py_cmd[@]}" locators-negative fixtures/locator-control
expect "Locator check reports the empty inputs planted in fixtures/locator-control-empty" 0 "every expected problem reported" "${py_cmd[@]}" locators-negative fixtures/locator-control-empty
expect "Locator check reports the use case kind missing beside an indicative statement in fixtures/locator-control-indicative-only" 0 "every expected problem reported" "${py_cmd[@]}" locators-negative fixtures/locator-control-indicative-only
expect "Locator check reports the indicative statement kind missing beside a use case in fixtures/locator-control-usecase-only" 0 "every expected problem reported" "${py_cmd[@]}" locators-negative fixtures/locator-control-usecase-only

echo "== Open world: HermiT OWL 2 DL consistency with no unsatisfiable class, and one negative control per subject of each row of decision-axioms.tsv, run with the graph of its own document. Each never-relates and must-relate rule of the intent must also follow from the spec graph alone"
expect "Every file the reasoner reads declares the terms it uses, because the reasoner ignores some statements with an undeclared term and does not say so" 0 "undeclared terms: \[\]" "${py_cmd[@]}" declarations "${graph[@]}" fixtures/dl-*.ttl fixtures/removed-*.ttl fixtures/unsatisfiable-control.ttl
expect "The declaration check reports the undeclared class and property planted in fixtures/undeclared-control.ttl" 1 "ontology#Cursor'.*ontology#offers'\]" "${py_cmd[@]}" declarations fixtures/undeclared-control.ttl
expect "HermiT on the intent, spec and plan graphs: consistent, no unsatisfiable class" 0 "HermiT: consistent; unsatisfiable classes: \[\]" "${py_cmd[@]}" hermit "${graph[@]}"
expect "HermiT reports the unsatisfiable class planted in fixtures/unsatisfiable-control.ttl" 1 "unsatisfiable-control#Empty'" "${py_cmd[@]}" hermit "${graph[@]}" fixtures/unsatisfiable-control.ttl
expect "DL controls are exactly the ones generated from decision-axioms.tsv" 0 "0 problems" python3 -I make_dl_fixtures.py check
dl_controls=0
refinements=0
while IFS=$'\t' read -r fixture outcome source locator kind; do
  dl_controls=$((dl_controls + 1))
  case "$source" in
    I*) own_graph=intent.ttl ;;
    *) own_graph=spec.ttl ;;
  esac
  expect "HermiT control $source $(basename "$fixture" .ttl) alone: consistent, so the inconsistency below does not come from the control alone" 0 "HermiT: consistent; unsatisfiable classes: \[\]" "${py_cmd[@]}" hermit "$fixture"
  expect "HermiT control $source ($locator) $(basename "$fixture" .ttl) with $own_graph alone: $outcome" 2 "HermiT: INCONSISTENT" "${py_cmd[@]}" hermit "$own_graph" "$fixture"
  case "$own_graph $kind" in
    "intent.ttl never-relates" | "intent.ttl must-relate")
      refinements=$((refinements + 1))
      expect "The spec graph alone also rules out what $source ($locator) rules out, so spec.ttl is no weaker than intent.ttl on this rule" 2 "HermiT: INCONSISTENT" "${py_cmd[@]}" hermit spec.ttl "$fixture"
      ;;
  esac
done < <(python3 -I make_dl_fixtures.py list)
if [ "$dl_controls" -eq 0 ]; then
  echo "UNEXPECTED: no DL controls listed"
  failures=$((failures + 1))
fi
if [ "$refinements" -eq 0 ]; then
  echo "UNEXPECTED: no intent rule checked against the spec graph alone"
  failures=$((failures + 1))
fi

echo "== Requirements removed from docs/spec.md: what each said a reply does not carry, put back for a reply that a present requirement also covers"
for fixture in fixtures/removed-*.ttl; do
  name=$(basename "$fixture" .ttl)
  expect "HermiT $name without the spec graph: consistent, so the inconsistency below needs the spec graph" 0 "HermiT: consistent; unsatisfiable classes: \[\]" "${py_cmd[@]}" hermit intent.ttl "$fixture"
  expect "HermiT $name with the spec graph: inconsistent" 2 "HermiT: INCONSISTENT" "${py_cmd[@]}" hermit "${graph[@]}" "$fixture"
done

echo "== Checks the graph cannot hold for the rows from docs/intent.md (listed, not run; out-of-graph-checks.tsv)"
tail -n +2 out-of-graph-checks.tsv | while IFS=$'\t' read -r source locator check _ where; do
  echo "  NOT RUN $source ($locator): $check -- $where"
done

echo "checks: $checks (DL controls: $dl_controls, intent rules checked against the spec alone: $refinements); unexpected outcomes: $failures"
[ "$failures" -eq 0 ]
