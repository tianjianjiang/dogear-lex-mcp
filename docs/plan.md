# Plan: dogear-lex-mcp server

How the server that `docs/spec.md` requires is built, and in what order.
The server speaks the Model Context Protocol (MCP) and lets an AI
assistant read Japanese law from the data service, the e-Gov law API
Version 2. The glossary of `docs/spec.md` defines both.

A name such as §one-part-alone is a requirement of `docs/spec.md`, listed
with its anchor under "Requirements cited". `elm` is the data service's
name for one part of a law, such as `MainProvision-Article_28`, and `TOC`
is its name for the table of contents.

## Design decisions

These replace or complete the "Design" section of `docs/spec.md`. They
change no requirement.

<a name="one-tool-v0.1.0-sha256-73c51975a19a7d3f7d806f319bd2cf0730bf080fb92cff9eb5f14734c00d975c"></a>
### One tool

One tool, `law`, instead of five. §small-footprint asks for a smaller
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

<a name="what-a-call-does-v0.1.0-sha256-843eeca773ec50bb169dd4946430411d287a5dfcf5f798abbf589f3c5cd6597c"></a>
### What a call does

What a call does follows from the inputs it fills:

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

<a name="errors-passed-on-v0.1.0-sha256-b0bb9fd1dccf6ee828ba684fa567749a3c653a0724d043a4495dac2ae22400cb"></a>
### Errors passed on

When the data service returns an error, its code and message are passed
on. For a call with `kind`, `category` or an `elm` as `part`, the error
also quotes the data service's OpenAPI document, version 2.1.139: the
accepted values of `kind` or `category`, or example names for `elm`.

<a name="python-and-mcp-package-v0.1.0-sha256-9922314d5a50a927efc7ceeac983e246410d27ebe7870964bc49626ad67d16a8"></a>
### Python and the package `mcp`

Python 3.11 or later with the official package `mcp`, version 2.4.1.
Its low-level `Server` takes the definition as written. A test server
with this definition answered both revisions of §protocol-revisions
over both transports on 2026-12-24.

<a name="cursor-contents-v0.1.0-sha256-82a3b1aea3d44f6b7892e788e9978c6ec18a1643f23e9bd2c71f42d0780f5f6d"></a>
### What a cursor holds

A cursor is URL-safe Base64 of compact JSON: a format number, what the
call asked for, and the position, which inside a long item includes the
code point where the next part starts. For the text or table of
contents of a law it holds the law revision ID the first page received,
so later pages are of that version. A call with `cursor` accepts only
`size` beside it.

<a name="table-of-contents-v0.1.0-sha256-36add38601211e21205a54f92ae6fa59416e9cf63bb3af942e1cc6929fc70772"></a>
### Table of contents

A table of contents is asked for with `elm=TOC`, and the reply is passed
on. Beside each entry stands the `elm` that opens it, built from the
names, without a leading `TOC` or a final `Label`, and the numbers of
the XML elements that lead to the entry. An element without a number is
named by its place among those of its kind, such as
`SupplProvision[1]`. These `elm` values are reading notices, which
§no-legal-advice allows.

<a name="waiting-time-v0.1.0-sha256-e7affde908a025abbf85f4dc6833ec63fba1244b5d4f339ac9f5cd5212c18d2c"></a>
### Waiting time

A request to the data service waits up to 60 seconds, then the reply
says that it failed. On 2026-12-24 the first request for a law or part
took from 1 to 32 seconds or got no answer within 40. Of two rounds of
the same five requests sent right after each other, the second took
less than one second for each.

<a name="request-rate-v0.1.0-sha256-0524fe6af5c44ca2626472a2f1020f0edd622e16df13a8dded2452686e8a5259"></a>
### Request rate

The default rate is one request per second.

<a name="page-sizes-v0.1.0-sha256-c07b8aac1f1930aece2de16a684d2ee28f60da4c84f47768866ca415265b47fd"></a>
### Page sizes

The minimum page size starts at 1000 and the default at 4000 code
points. Tasks 4, 5 and 6 each measure the largest overhead of a page
that holds one item, for the kinds of reply they add, and raise the
minimum if it is less than twice that overhead, as
`docs/spec.md#pages-and-cursors-v3.0.0-sha256-9c1188e7f9e327423dc21a5137ce93578785d29ccb3e314d4f6bd04fe6fcb4ad`
requires.

<a name="files-that-change-v0.1.0-sha256-a1fa214762cdb67b5ab2240c884d45d5b74fac901e9252150fc80cb38a1935a5"></a>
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

<a name="order-of-work-v0.1.0-sha256-d3cd242bcb115acbdda74a3fefb7abfde42700d20030475db6da1f9497b5e47a"></a>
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
  status and source statements. A call that a later task builds is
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
  Needs task 2 and a decision record on how the pages after the first are
  obtained.
- [ ] **Task 5: table of contents and search for laws.**
  Done when: the scenarios of §table-of-contents-alone, §search-for-laws
  and §pages-within-page-size pass. Needs task 4.
- [ ] **Task 6: keyword search and list of versions.**
  Done when: the scenarios of §keyword-search, §list-versions,
  §continue-where-the-last-page-ended, §default-page-size,
  §page-size-below-minimum, §no-reply-cut-off, §one-way-to-continue,
  §version-and-status-on-every-page and §source-attribution pass, those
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
  `docs/spec.md#search-for-laws-v1.0.0-sha256-d4eacb271a466c14a9de20b8177d3c8a64eb6a1557e57c0c2677e056e82ec642`
- §keyword-search:
  `docs/spec.md#keyword-search-v1.0.0-sha256-528121a7309a4805bc50294092a796848a30a0f29d71248d102bb3a1ee627e35`
- §list-versions:
  `docs/spec.md#list-versions-v1.0.0-sha256-525b48dd19295d2d3aa25f75dfedc26a9ba670dfa22d3bdde76395281f032e3c`
- §table-of-contents-alone:
  `docs/spec.md#table-of-contents-alone-v1.0.0-sha256-bc964354e8211c8861785440fcd8ad0c45c5627511ae5f9dbb96805a30967037`
- §one-part-alone:
  `docs/spec.md#one-part-alone-v1.0.0-sha256-47aef35eaadb28ef0af9be338cbd48bfb180638048859e78f799ce645f236149`
- §less-text-to-answer:
  `docs/spec.md#less-text-to-answer-v0.1.0-sha256-5f1f3943e5f6f39a096d3bf69be661d1bd1e58a68a2b3ef09e8efe5e46d6ba8e`
- §pages-within-page-size:
  `docs/spec.md#pages-within-page-size-v0.1.2-sha256-4e334a4749d6a94d359ff333b74ccb371e478c5ab84a995908e67f5d6d055be2`
- §page-size-below-minimum:
  `docs/spec.md#page-size-below-minimum-v0.1.2-sha256-7cf3490510b7d66fdfd52011ba0aadc6a5ad1cdb1660f24ddbd21f5c2a37a068`
- §default-page-size:
  `docs/spec.md#default-page-size-v0.1.2-sha256-f3f521b65c57ffd89e48827d5ccf3440bf62a32bd47a8ea366da6f7bed1c74b6`
- §continue-where-the-last-page-ended:
  `docs/spec.md#continue-where-the-last-page-ended-v2.0.0-sha256-321a0db700d495721e2f3bcbff188ae7309afb08d5fc64827424dcebdf37c2b3`
- §marked-parts-of-a-long-item:
  `docs/spec.md#marked-parts-of-a-long-item-v1.0.0-sha256-be7697b6acb7f66a1c6ede1566fda5d442e3e94b6034109dc09a5e92ae4f2a8a`
- §whole-law-nothing-left-out:
  `docs/spec.md#whole-law-nothing-left-out-v1.0.0-sha256-932de72f0db083db41a2677123592314dcebe3b60024677196cdea70731c9ad6`
- §no-reply-cut-off:
  `docs/spec.md#no-reply-cut-off-v0.1.2-sha256-636c8d2e7f9c0043cefa3ea02305de1019c00c8897fc367d84055c90d52e65ed`
- §failure-said:
  `docs/spec.md#failure-said-v0.1.0-sha256-5f12d917afee511aef8d104af0fb66dee293cebd3da041bd20b56c4a8d9aa6af`
- §continue-in-a-later-conversation:
  `docs/spec.md#continue-in-a-later-conversation-v0.1.2-sha256-ea312473fa0243b47d44a62aea2e545380a870598ba4ede59a861b8da2917bc0`
- §version-and-status-on-every-page:
  `docs/spec.md#version-and-status-on-every-page-v1.0.0-sha256-654ccb652891bb2d5d9de44d2c0bfece2ea3ec0a5d6e711616dda6f88f4bff6e`
- §default-version:
  `docs/spec.md#default-version-v1.0.0-sha256-5a08046d6c51ffe64cd8378fe424d20439d493ccaf176cb2b836349c33c40cce`
- §one-way-to-continue:
  `docs/spec.md#one-way-to-continue-v0.2.2-sha256-9aec916e080e9209602b7342b8ef93b35b9edc8bf38684262ad28ca0cdfc9458`
- §protocol-revisions:
  `docs/spec.md#protocol-revisions-v1.0.0-sha256-759848fe26eb34077f589b2817354aee87a33c979e0bde6e62c33d7c8cb090fa`
- §no-legal-advice:
  `docs/spec.md#no-legal-advice-v1.0.0-sha256-69f47751116a979b5307107a9029ccc856c2c91629103ed19b3f65bedbbbda71`
- §source-attribution:
  `docs/spec.md#source-attribution-v0.1.2-sha256-50af6fb2ef33e50de3d220ae3865f8c11ea47d09d13424877d6aa9b8e9916f05`
- §gentle-on-the-data-service:
  `docs/spec.md#gentle-on-the-data-service-v0.1.0-sha256-b2b7b1e6ee58731e3fac4c2ac626302722a516d92fe2802489d6a785c2bfc118`
- §read-only-tools:
  `docs/spec.md#read-only-tools-v0.1.0-sha256-5c2dac3767844808cb8a51d8f5426c221ddcfd5c22795011c91ab51798f220ea`

<a name="risks-v0.1.0-sha256-4bd2acff32eca0111fef6fbfa45bc400b9bad97c3176b8af9d75fb32cd5f5693"></a>
## Risks

- One tool with 13 inputs and almost no explanation may be misused. Task
  7 tests this with the definition that would be released. If it fails
  and the project owner changes the tool, the definition and the choice
  between requests change, while the code for requests, items and pages
  stays. `docs/intent.md` leaves open whether a reading guide ships for
  errors that recur. Its name and description would count toward the
  fixed overhead.
- This server's fixed overhead is only 35 code points below that of the
  smallest server counted so far, 737 against 772, and nine servers are
  not counted yet.
  Task 3 comes early for this reason.
- An assistant's client may give up before a slow first request ends. If
  task 7 shows this, the project owner decides.
- A server of the comparison set may not start at its listed commit. As
  `docs/spec.md` says, that case goes to the project owner.
- The servers of the comparison set are other people's code, so they run
  only in containers without credentials.
- The package `mcp` may reject a page size that is not a whole number
  before the server can state the smallest accepted one. Task 4 tests this
  through a client.

<a name="proof-v0.1.0-sha256-1b0bd8649b9698fa57d97d6ae7810fb560fc59ef667c8030eeb70212d415cbba"></a>
## Proof

- Each Given-When-Then scenario of `docs/spec.md` has a test named after
  its requirement, except §no-legal-advice, which a reviewer reads.
- Most tests use the recorded replies. A small set asks the real data
  service and is run on demand, so that ordinary test runs send it
  nothing.
- The measurements of tasks 1, 3, 7, 8 and 9 are recorded in
  `comparison/` with the scripts that made them.

<a name="definition-of-done-v0.1.0-sha256-964d584223f1eddce2f29668011fc4bdff1fd282bbe9c01e28fedc59a65b4766"></a>
## Definition of done

Every pull request passes the tests and `ontology/validate.sh`, and has
been reviewed, with no finding left open that breaks what its task asks
for. When the
work departs from this plan, the same pull request updates it.
