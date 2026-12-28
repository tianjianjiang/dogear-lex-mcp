# Plan: dogear-lex-mcp server

How the server that `docs/spec.md` requires is built, and in what order.
The server speaks the Model Context Protocol (MCP) and lets an AI
assistant read Japanese law from the data service, the e-Gov law API
Version 2. The glossary of `docs/spec.md` defines both.

A name such as §one-part-alone is a requirement of `docs/spec.md`, listed
with its anchor under "Requirements cited". Law XML is the data service's
XML form of a law, `elm` is the data service's name for one part of it,
such as `MainProvision-Article_28`, and `TOC` is its name for the table
of contents.

## Design decisions

These replace or complete the "Design" section of `docs/spec.md`. They
change no requirement.

- One tool, `law`, instead of five. §small-footprint asks for a smaller
  fixed overhead than every server of
  `docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056`.
  The tool definitions of `groundcobra009/hourei-mcp-server`, copied from
  its code at the listed commit, count 772 code points. Hand-written
  definitions of this server, instructions included, count 2187 with
  five tools, 1040 with two and 737 with one (counted on 2026-12-24, with
  scripts that task 3 adds to `comparison/`).
  The 737 are this definition, without its annotation `readOnlyHint`,
  and the instructions "Hands over law text. Does not judge how it
  applies.":

  ```json
  {"name":"law","title":"Japanese law","description":"Find laws by title or number, or passages by words. Or read law: whole, or part: elm, TOC or versions. Page size in characters: default 4000, minimum 1000. cursor: next page.","inputSchema":{"type":"object","properties":{"title":{"type":"string"},"number":{"type":"string"},"words":{"type":"string"},"kind":{"type":"string"},"category":{"type":"string"},"from":{"type":"string"},"to":{"type":"string"},"date":{"type":"string"},"law":{"type":"string"},"part":{"type":"string"},"version":{"type":"string"},"size":{"type":"integer"},"cursor":{"type":"string"}}},"outputSchema":{"type":"object","properties":{"cursor":{"type":"string"}}}}
  ```

- What a call does follows from the inputs it fills:

  | Filled | Result |
  | --- | --- |
  | any of `title`, `number`, `kind`, `category`, `from`, `to`, `date`, without `words` or `law` | search for laws |
  | `words`, optionally with any of the same inputs except `title` | keyword search |
  | `law`, optionally with `date` or `version` | the whole law |
  | `law` and an `elm` as `part`, optionally with `date` or `version` | that part |
  | `law` and `TOC` as `part`, optionally with `date` or `version` | table of contents |
  | `law` and `versions` as `part` | list of versions |
  | `cursor` | the next page of whatever returned it |

  `number` narrows a search to a law number, while `law` names the law to
  read by its law ID or law number. `kind` is the kind of law, `category`
  its subject category, and `from` and `to` bound its promulgation date.
  `date` asks for the laws, or the version of a law, in force on that
  day, and `version` is a law revision ID. `size` goes with any row.
  Any other combination is an error that names the accepted ones.
- An error costs no text until it occurs, so the explanations that do not
  fit in the definition stand there. An error about `part` also shows how
  a division, an article, a supplementary provision and an appendix are
  named, such as `AppdxTable[1]`, and one about `kind` or `category`
  lists the values of the data service's OpenAPI document. The data
  service's own code and message are always passed on.
- Python 3.11 or later with the official package `mcp`, version 2.4.1.
  Its low-level `Server` takes the definition as written. A test server
  with this definition answered both revisions of §protocol-revisions
  over both transports on 2026-12-24.
- A cursor is URL-safe Base64 of compact JSON: a format number, what the
  call asked for, and the position, which inside a long item includes the
  code point where the next part starts. For the text or table of
  contents of a law it holds the law revision ID the first page received,
  so later pages ask for that version. A call with `cursor` accepts only
  `size` beside it.
- Nothing is cached. Each page of a law asks the data service for the
  whole law or part again, compressed.
- A table of contents is taken from the whole law's XML. Asked for the
  table of contents alone, the data service answered with the general
  error 500001 for 出入国管理及び難民認定法施行規則, which has none
  (2026-12-24), so that request cannot tell "none" from a failure.
- Each entry of a table of contents shows the `elm` that opens it, built
  from the element names and numbers in the law XML. These are facts the
  data service records about the law, as §no-legal-advice allows. In 民法,
  出入国管理及び難民認定法 and 借地借家法, every part, chapter, section,
  subsection and subdivision named this way was found in the law's text
  (checked on 2026-12-24). The entry for the supplementary provision has
  no number, so it shows `SupplProvision[1]`. On the same day that
  returned the original supplementary provision of
  出入国管理及び難民認定法 and of 借地借家法. The table of contents of 民法
  lists none.
- A request to the data service waits up to 60 seconds, then the reply
  says that it failed. On 2026-12-24 the first request for a law or part
  took from 1 to 32 seconds or got no answer within 40. Of two rounds of
  the same five requests sent right after each other, the second took
  less than one second for each.
- The default rate is one request per second.
- The minimum page size starts at 1000 and the default at 4000 code
  points. Tasks 4, 5 and 6 each measure the largest overhead of a page
  that holds one item, for the kinds of reply they add, and raise the
  minimum if it is less than twice that overhead, as
  `docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`
  requires.

## Files that change

All are new. A requirement in `docs/spec.md` changes in a pull request of
its own, and this plan changes where the work departs from it.

- `pyproject.toml`, `uv.lock`: package, pinned dependencies, the command
  `dogear-lex-mcp`
- `src/dogear_lex_mcp/server.py`: the tool definition, which request a
  call means, both transports
- `src/dogear_lex_mcp/egov.py`: requests to the data service, their rate
  and their errors
- `src/dogear_lex_mcp/items.py`: the data service's replies turned into
  items
- `src/dogear_lex_mcp/pages.py`: pages, marked parts and cursors
- `tests/`: one test file per module, with recorded data-service replies
  under `tests/replies/`
- `comparison/`: the scripts, call sequences, gateway releases, dates and
  results that the requirements and the tasks below ask to be recorded
- `README.md`, `.github/workflows/`, `docs/site/`: use of the server and
  its default request rate, continuous checks, documentation site and
  demonstration

## Order of work

Each task is one pull request, or more when it grows large. A
requirement is listed in the task after which its whole Given-When-Then
scenario can run, and earlier tasks may already build part of it.

- [x] **Task 1: fix what is compared.** Each part listed for a question
  is checked against the data service, and the releases of IBM
  ContextForge and agentgateway are chosen.
  Done when: every listed part is found in the version in force on the
  day of the check, and that day and both releases are recorded in
  `comparison/`, which holds the records of the comparison set. A part
  that is not found is first corrected in `docs/spec.md`.
- [ ] **Task 2: read one part.** The package, the complete tool
  definition, both transports, the request rate, errors, and the version,
  force and source statements. A call that a later task builds is
  answered with an error that says so.
  Done when: 民法 第六百二十二条の二 is read by a client of each revision
  on each transport, and the scenarios of §protocol-revisions,
  §read-only-tools, §failure-said and §gentle-on-the-data-service pass.
  Needs task 1.
- [ ] **Task 3: measure the fixed overhead.** Every server of the
  comparison set is started at its listed commit in a container without
  credentials, and its tool list and instructions are counted. A test
  then compares this server's count with the smallest one recorded, so
  every later change of the definition is counted again.
  Done when: §small-footprint passes. Otherwise work stops and the
  project owner decides. Needs task 2.
- [ ] **Task 4: pages of a part and of a whole law.** Page sizes, cursors
  and marked parts.
  Done when: the scenarios of §one-part-alone, §default-version,
  §marked-parts-of-a-long-item, §whole-law-nothing-left-out and
  §continue-in-a-later-conversation pass.
  Needs task 2.
- [ ] **Task 5: table of contents and search for laws.**
  Done when: the scenarios of §table-of-contents-alone, §search-for-laws
  and §pages-within-page-size pass. Needs task 4.
- [ ] **Task 6: keyword search and list of versions.**
  Done when: the scenarios of §keyword-search, §list-versions,
  §continue-where-the-last-page-ended, §default-page-size,
  §page-size-below-minimum, §no-reply-cut-off, §one-way-to-continue,
  §version-and-force-in-every-reply and §source-attribution pass, those
  that speak of every tool being run for every row of the table of
  inputs, and the minimum page size meets its definition for every kind
  of reply. Needs task 5.
- [ ] **Task 7: trial with an assistant.** An assistant that has only
  this server answers the nine questions of the comparison set, each in a
  new conversation, and every call is recorded.
  Done when: every part listed for the questions is reached, and no input
  is misused in the same way, meaning the same input with the same error,
  in two or more questions. Otherwise the single tool goes back to the
  project owner. Needs tasks 1, 3 and 6.
- [ ] **Task 8: trial behind gateways.** A recorded call sequence that
  covers every row of the table of inputs and passes a page size is run
  directly, through IBM ContextForge and through agentgateway, at the
  releases listed in `comparison/README.md`. How a gateway works is outside
  the server's control.
  Done when: the reply or error of every call in all three runs is
  recorded in `comparison/`. Needs tasks 1 and 6.
- [ ] **Task 9: cost of the questions.** The cheapest call sequence of
  each server is recorded for each question and compared.
  Done when: §less-text-to-answer passes. Otherwise the project owner
  decides. Needs task 7.
- [ ] **Task 10: first release.** README, continuous checks,
  documentation site and a short demonstration.
  Done when: these exist, the checks run on every pull request, and a
  reviewer has read the replies as §no-legal-advice asks. Needs tasks 8
  and 9.

Tasks 3 and 4 can run at the same time, and so can tasks 7 and 8. The
folder `ontology/` holds checks for contradictions between requirements.
The checks that exist must pass, and no task waits for new ones.

## Requirements cited

- §small-footprint:
  `docs/spec.md#small-footprint-v0.1.0-sha256-672a3864d936461d554d48971fea72bba5f8d3f6501f5d8fc1eb606390c627fc`
- §search-for-laws:
  `docs/spec.md#search-for-laws-v0.1.0-sha256-478926b6e4307d4786fc3a0dff5169a5e2863d6047feb90811b61797d1dc3bfd`
- §keyword-search:
  `docs/spec.md#keyword-search-v0.1.0-sha256-d151797b609a5a5518bbf23f9292c5052b6740594736e98397f3a5a7b07dd61a`
- §list-versions:
  `docs/spec.md#list-versions-v0.1.0-sha256-ee87cf44ebf774a1c59df6c5eded817f1c8d69d8f41eea0bb4cfc7b87bcd51b1`
- §table-of-contents-alone:
  `docs/spec.md#table-of-contents-alone-v0.1.0-sha256-ee286de23842a42bb810e35ee74a7b84727fb24149f1b73dbc0225bd8b3f71be`
- §one-part-alone:
  `docs/spec.md#one-part-alone-v0.1.0-sha256-0446c8a0b046cf37ab1c4538c0aec29e18751573d9849c12cfe5e0b68f7986d1`
- §less-text-to-answer:
  `docs/spec.md#less-text-to-answer-v0.1.0-sha256-5f1f3943e5f6f39a096d3bf69be661d1bd1e58a68a2b3ef09e8efe5e46d6ba8e`
- §pages-within-page-size:
  `docs/spec.md#pages-within-page-size-v0.1.0-sha256-69c34a68d8100608518e5443d1a42b37de1746ec2f41ad3979441df4c7725d5a`
- §page-size-below-minimum:
  `docs/spec.md#page-size-below-minimum-v0.1.0-sha256-fedf51f2d46ea6a10fec9780bfaecdc09c372db04e6fe00b302a9cddc4d53fa0`
- §default-page-size:
  `docs/spec.md#default-page-size-v0.1.0-sha256-77bfa1a63db78b85bd767ae964cc7c992c732e9673b21830792de633421341f8`
- §continue-where-the-last-page-ended:
  `docs/spec.md#continue-where-the-last-page-ended-v0.1.0-sha256-aab3ca3eae74f068a0bbcf4dab6c7b830757a627b478e64bd45fd1c6e940537b`
- §marked-parts-of-a-long-item:
  `docs/spec.md#marked-parts-of-a-long-item-v0.1.0-sha256-8db8a8022e3eb8fdf7200b0cc5d66db984e543ac1fef74e6a0e0bf81e2ff8f2f`
- §whole-law-nothing-left-out:
  `docs/spec.md#whole-law-nothing-left-out-v0.1.0-sha256-d714e9034ad6e658ec92bfc1d8318939b2dd054b596d543cd57c7cf99ea6b005`
- §no-reply-cut-off:
  `docs/spec.md#no-reply-cut-off-v0.1.0-sha256-65ee402136bbbe241fcf6634af685d29a3bbaea72f98ffbc9e3a0eb2e76554e7`
- §failure-said:
  `docs/spec.md#failure-said-v0.1.0-sha256-5f12d917afee511aef8d104af0fb66dee293cebd3da041bd20b56c4a8d9aa6af`
- §continue-in-a-later-conversation:
  `docs/spec.md#continue-in-a-later-conversation-v0.1.0-sha256-30e617cc9c3f6416b0c30984e40d3e6b49eeeed973985a6fd78285daeb4bd5c0`
- §version-and-force-in-every-reply:
  `docs/spec.md#version-and-force-in-every-reply-v0.1.0-sha256-21572393a2198fd25d4ca17fb54e74c13b688c8c98fc357c0cb1b407de368104`
- §default-version:
  `docs/spec.md#default-version-v0.1.0-sha256-00aa92bf4885478ae00cca15dc99e60b5f661a872158eb52d9cea52be11bb770`
- §one-way-to-continue:
  `docs/spec.md#one-way-to-continue-v0.2.0-sha256-acc11a650da4a64b2cfdd68b789053e379daacadff2eb8030625ff3dc3d1d6a2`
- §protocol-revisions:
  `docs/spec.md#protocol-revisions-v0.1.1-sha256-bec25b2bf46f15f66dd15cf77b1c83165a184b2d664fbc769e79aba2ccc555f5`
- §no-legal-advice:
  `docs/spec.md#no-legal-advice-v0.1.0-sha256-0ab3258400d8096b617e64d54d41bcb8963dce34289b35df58ce4ff6a8d814b6`
- §source-attribution:
  `docs/spec.md#source-attribution-v0.1.0-sha256-6e7a13ba383d8d579be3ec730f2c4d0c05e19e8b1e39b91961677d328fbefc21`
- §gentle-on-the-data-service:
  `docs/spec.md#gentle-on-the-data-service-v0.1.0-sha256-b2b7b1e6ee58731e3fac4c2ac626302722a516d92fe2802489d6a785c2bfc118`
- §read-only-tools:
  `docs/spec.md#read-only-tools-v0.1.0-sha256-5c2dac3767844808cb8a51d8f5426c221ddcfd5c22795011c91ab51798f220ea`

## Risks

- One tool with 13 inputs and almost no explanation may be misused. Task
  7 tests this with the definition that would be released. If it fails
  and the project owner changes the tool, the definition and the choice
  between requests change, while the code for requests, items and pages
  stays. `docs/intent.md` leaves open whether a reading guide ships for
  errors that recur. Its name and description would count toward the
  fixed overhead.
- The table of contents of 出入国管理及び難民認定法 lists no appendix, so
  an assistant may not learn how to open its 別表第一, which one question
  needs. The error about
  `part` shows the form, and task 7 tests whether that is enough.
- This server's fixed overhead is only 35 code points below that of the
  smallest server counted so far, 737 against 772, and nine servers are
  not counted yet.
  Task 3 comes early for this reason.
- A whole law is fetched again for every page, and an assistant's client
  may give up before a slow first request ends. If task 7 shows this, the
  question goes to the project owner, because the spec takes each page's
  items from the reply to the call made for that page, which a cache
  would not do.
- A server of the comparison set may not start at its listed commit. As
  `docs/spec.md` says, that case goes to the project owner.
- The servers of the comparison set are other people's code, so they run
  only in containers without credentials.
- The package `mcp` may reject a page size that is not a whole number
  before the server can state the smallest accepted one. Task 4 tests this
  through a client.

## Proof

- Each Given-When-Then scenario of `docs/spec.md` has a test named after
  its requirement, except §no-legal-advice, which a reviewer reads.
- Most tests use the recorded replies. A small set asks the real data
  service and is run on demand, so that ordinary test runs send it
  nothing.
- The measurements of tasks 1, 3, 7, 8 and 9 are recorded in
  `comparison/` with the scripts that made them.

## Definition of done

Every pull request passes the tests and `ontology/validate.sh`, and has
been reviewed, with no finding left open that breaks what its task asks
for. When the
work departs from this plan, the same pull request updates it.
