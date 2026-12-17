# Spec: dogear-lex-mcp

This spec is the contract that turns the accepted intent
(`docs/intent.md`) into requirements and design. Each requirement is
written in EARS (Easy Approach to Requirements Syntax) and has a
Given-When-Then (GWT) acceptance scenario. Each requirement names the
part of the intent it serves or answers and stands on its own: where it
relies on a definition, it cites that definition's anchor.

## Glossary

- MCP: Model Context Protocol, the protocol between an AI assistant's
  client and a server such as this one.
- EARS: Easy Approach to Requirements Syntax.
- GWT: Given-When-Then.
- Data service: the e-Gov law API Version 2 (法令API Version 2) of the
  Digital Agency of Japan, served at `https://laws.e-gov.go.jp/api/2`
  (the `servers` entry of its OpenAPI document).
- JST: Japan Standard Time.

## Sources

The grounds of this spec come from the public sources below. Each was
retrieved on 2026-12-13 unless its entry gives another date. A hash is the
SHA-256 of the bytes retrieved, so anyone can compare a fresh copy.

- MCP specification, pinned to commit
  `f440e1ea5997b8d47a736435652f99ccb7b5eeed` of
  https://github.com/modelcontextprotocol/modelcontextprotocol. Revision
  2026-07-28: pagination
  (`docs/specification/2026-07-28/server/utilities/pagination.mdx`),
  tools (`docs/specification/2026-07-28/server/tools.mdx`), Streamable
  HTTP (`docs/specification/2026-07-28/basic/transports/streamable-http.mdx`),
  `server/discover` (`docs/specification/2026-07-28/server/discover.mdx`),
  changelog (`docs/specification/2026-07-28/changelog.mdx`) and schema
  (`schema/2026-07-28/schema.ts`). Revision 2025-11-25: lifecycle
  (`docs/specification/2025-11-25/basic/lifecycle.mdx`, retrieved
  2026-12-17). The Skills extension
  (`docs/extensions/skills/overview.mdx`).
- Data service OpenAPI document, `info.version` 2.1.139:
  https://laws.e-gov.go.jp/api/2/swagger-ui/lawapi-v2.yaml
  (sha256 `342e2760ffcafc6b43f966e4a2b1e31dc148ea85e7f0290306237d48eabc6fdc`).
- Data service release notice, which states that point-in-time data
  starts on 1 April 2017 (「※平成29年4月1日以降のデータに対応」):
  https://laws.e-gov.go.jp/file/法令APIバージョン2リリースのお知らせ.pdf
  (sha256 `2348c5bc6f7e1859cd9f87f6e1e766e03b42aedd6bcbe61714f69de92e7778ea`).
- Data service responses read on 2026-12-17, for the observations in
  "Answers to the intent's open questions" and "Areas of concern":
  https://laws.e-gov.go.jp/api/2/law_data/129AC0000000089?elm=MainProvision-Article_622_2&response_format=json&json_format=light,
  https://laws.e-gov.go.jp/api/2/law_data/403AC0000000090?elm=MainProvision-Chapter_3&response_format=json&json_format=light,
  https://laws.e-gov.go.jp/api/2/law_data/129AC0000000089?elm=MainProvision-Chapter_2&response_format=json&json_format=light
  and
  https://laws.e-gov.go.jp/api/2/law_data/129AC0000000089?elm=MainProvision-Part_3-Chapter_2-Section_7&response_format=json&json_format=light,
  and the revision history of 消費税法
  https://laws.e-gov.go.jp/api/2/law_revisions/363AC0000000108?response_format=json
  (retrieved 2026-12-18), which lists revisions newest first, including
  revisions that share an enforcement date.
- Data service terms and help, read from the site's script files
  https://laws.e-gov.go.jp/assets/terms-a5a45db6.js
  (sha256 `72d3f23a32cce2f7dff62afd7d3669bad856ff23ff926b159907c2003f9b3277`)
  and https://laws.e-gov.go.jp/assets/help-20adf7cc.js
  (sha256 `9184be4af3afb781a1e86b2fb079d4cb0d1bbcf10e3561d3d0484a8432375596`).
- Public Data License version 1.0:
  https://www.digital.go.jp/resources/open_data/public_data_license_v1.0
  (sha256 `35591453722d709523038642cac076c19a2181eb723ce76026706ca14b690ff8`,
  retrieved 2026-12-17, after the page changed).
- Gateway documentation:
  - IBM ContextForge README
    https://github.com/IBM/mcp-context-forge/blob/0aeca074bf14323fe5740565c6e057471f150a5a/README.md
    (sha256 `e2db18d2789af838f3d8a1d702443999068ed32fc11c5edde2c9e5502d454b48`)
    and configuration page
    https://github.com/IBM/mcp-context-forge/blob/7e8c1a31afd32dc372573d57e5477f9742c8361d/docs/docs/manage/configuration.md
    (retrieved 2026-12-17).
  - Docker MCP Gateway README
    https://github.com/docker/mcp-gateway/blob/a6ee3db2486cc7a3b2ed4c5bf3abd17568ef0c0b/README.md
    (sha256 `f4da99dc742a72d221850989bd0bb112fc5f763f22f83a5ccd0120d1987899b6`).
  - Kong AI MCP Proxy https://developer.konghq.com/plugins/ai-mcp-proxy/
    and Azure API Management
    https://learn.microsoft.com/en-us/azure/api-management/expose-existing-mcp-server
    (both retrieved 2026-12-17).
- Connector directory submission and review criteria:
  https://claude.com/docs/connectors/building/submission.md
  (sha256 `beeabf9d859d06caed897fb84a7b2221e7afc91d9de1c2562301e1e7620363b9`)
  and https://claude.com/docs/connectors/building/review-criteria.md
  (sha256 `3149644204b06f763aa8a8925a3791a1e88d8fc995accbb01094bb9f069d2e01`,
  retrieved 2026-12-17, after the page changed).
- The ten servers of the comparison set, at the commits listed in
  `docs/spec.md#comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e`.

## Definitions

<a name="law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2"></a>
### Law structure terms

The parts of a law are named after the elements of the data service's
law XML, as its OpenAPI document lists them under `elm`:

| Term | Japanese | Element |
| --- | --- | --- |
| law title | 題名 | `LawTitle` |
| law number | 法令番号 | `LawNum` |
| enact statement | 制定文 | `EnactStatement` |
| table of contents | 目次 | `TOC` |
| preamble | 前文 | `Preamble` |
| main provision | 本則 | `MainProvision` |
| part | 編 | `Part` |
| chapter | 章 | `Chapter` |
| section | 節 | `Section` |
| subsection | 款 | `Subsection` |
| subdivision | 目 | `Division` |
| article, including one with a branch number such as 第九条の二 | 条 | `Article` |
| paragraph | 項 | `Paragraph` |
| numbered clause | 号 | `Item` |
| sub-clause | 号細分 | `Subitem1` and deeper levels |
| supplementary provision, of the original law or of an amending law | 附則 | `SupplProvision` |
| appendix: appended table, appended style, appended format, appended figure, other appendix | 別表, 別記様式, 別記書式, 別図, 付録 | `AppdxTable`, `AppdxStyle`, `AppdxFormat`, `AppdxFig`, `Appdx` |

A division is a part, chapter, section, subsection or subdivision. The
element `Division` holds only a subdivision, and the element `Item` holds
a numbered clause, not an item in the sense of the counting unit. The
OpenAPI document calls its element list an example. Any other appendix
element that the law XML carries is treated as an appendix.

<a name="version-and-force-terms-v0.1.0-sha256-b566fd12d4e9fa676f04bf6b233d67d291de39675821e494fbfd93f95da30d59"></a>
### Version and force terms

- A version is one revision of a law, identified by the data service's
  law revision ID (`law_revision_id`).
- The day of reading is the calendar date in JST on which a reply is
  made.
- The enforcement date of a version is the date the data service
  records as its `amendment_enforcement_date`. One version is later than
  another when its enforcement date is later, or, on the same date, when
  the data service lists it earlier in the law's revision history, which
  the data service lists newest first.
- An enforcement date is confirmed when the data service records no
  scheduled enforcement date (`amendment_scheduled_enforcement_date`)
  for that version. The data service describes a scheduled enforcement
  date as a pseudo date that is not necessarily the actual one
  (「擬似的な施行期日（実際の施行期日とは限らない）」).
- A version is in force on a given date when its enforcement date is
  confirmed and on or before that date, no later version of the same
  law has a confirmed enforcement date on or before that date, and the
  law is not recorded as repealed, expired, suspended or without effect
  on or before that date.
- A force statement is exactly one of the following, each with the date
  that decides it, derived by this section's rule for being in force
  from the dates and statuses the data service records. When a status
  of the law and a status of the version both hold, the status of the
  law is stated:
  - "in force"
  - "not yet in force"
  - "superseded by a later version"
  - "enforcement date not confirmed", for a version whose enforcement
    date is not confirmed
  - "repealed", "expired", "suspended" or "without effect", as the data
    service records it
  - "repealed, recorded as remaining in force", for a law the data
    service records as repealed and also as remaining in force after its
    repeal
- When the data service records an enforcement comment or a scheduled
  enforcement date, the force statement is followed by that record,
  repeated word for word without interpreting it.

<a name="items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373"></a>
### Items

An item is the unit that every reply returning items counts, with the
parts of a law as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`:

- In a search for laws, one law found is one item.
- In a keyword search, one matched passage is one item.
- In a table of contents, one entry, such as a chapter title with its
  article range, is one item.
- In an outline of a law that has no table of contents, one line is one
  item.
- In the text of a law, in document order, each of these is one item:
  - the law title, with the law number and enact statement
  - each table of contents entry
  - the preamble
  - the heading of each division
  - each article, with its caption, paragraphs, numbered clauses and
    sub-clauses
  - each paragraph standing outside any article and outside the
    preamble, as in some supplementary provisions
  - the heading of each supplementary provision, with the number of its
    amending law
  - each appendix, with its title and content
- In a list of versions, one version is one item.

An item split into marked parts still counts once. A figure is not an
item of its own: an appended figure is its appendix item, and a figure
inside an article or table belongs to that item. Either item carries the
figure's title, its file reference and how to obtain the file, which the
data service holds as an attached file.

<a name="text-cost-v0.1.0-sha256-578d90aa6181df0ad6b9cd8529b49ee8232b2b9672fd37555dadeb72dc92c036"></a>
### Text cost

Text cost is a count of Unicode code points of text that a server hands
to the assistant. JSON is counted as serialized with no whitespace
between tokens and with non-ASCII characters written as themselves, not
as `\u` escapes.

- Fixed overhead: every tool definition the server lists (name, title,
  description, input schema and output schema), the server's
  instructions, and the name and description of each skill it offers,
  all before any law is read.
- Cost of a question: the fixed overhead, plus the arguments of every
  call made, serialized as JSON, plus every reply, plus the text of
  every skill file the assistant opens. A reply counts its text content
  blocks, or its serialized structured content when it has no text
  block.

Code points are counted, not tokens, because a code point count is the
same for every model. Token counts may be reported beside it, and no
criterion is judged on them.

<a name="pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9"></a>
### Pieces, sizes and references

- A reply is the server's response to one call. A piece is a reply of
  a tool that returns items. A result is the sequence of pieces returned
  by a first call and the calls that continue it.
- The size of a piece is the count of Unicode code points of its text
  content blocks, or of its serialized structured content when it has no
  text block.
- The length of an item, or of a part of an item, is the count of
  Unicode code points of its own text. An item is long when its length
  exceeds the chosen size.
- The overhead of a piece is its size minus the lengths of the items
  and parts of items it holds:
  its statements, its place references and the structure that holds
  them.
- Law text is text taken from a law's full text: the items of the text
  of a law, table of contents entries, outline lines and matched
  passages.
- The statements of a piece are, for each law whose law text it
  carries, the version and force statements, the source line and the
  statement that the text was divided and reformatted, and, when items
  remain, its continuation. The law title and law number in a piece's
  statements are not an item.
- The chosen size is the size the assistant passes to a tool. The
  default size is the size a tool uses when none is passed. For a call
  that passes no size, the chosen size in this spec is the size the
  continuation or place reference it passes was made with, or the
  default size when it passes neither.
- The minimum size is one value shared by every tool and stated by every
  tool. It is no smaller than twice the largest overhead of a piece that
  holds one item of a law of
  `docs/spec.md#comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e`,
  so that the overhead of such a piece takes at most half of the
  minimum size.
- A chosen size is accepted when it is a whole number no smaller than
  the minimum size. The default size is one value shared by every tool,
  stated by every tool, and no smaller than the minimum size.
- A continuation is a string a piece returns when items remain, which
  the assistant passes back to read the next piece.
- A place reference is a string the server returns with each item,
  which the assistant passes back to open that item again and read on
  from it in the same result's sequence of items. A search result's place
  reference also names the law the result points to and the part of it
  that holds the match.
- The data a continuation or a place reference was made from is the
  version read and the time the data service records as that version's
  last update (`updated`), for a search, every result the search
  returns, in order, each given by its law, version, update time and,
  for a matched passage, its position in the law, and for a list of
  versions, every version the list holds, in order, each given by its
  version and update time.
- A reading notice is a statement the server makes about the reading
  itself and never about how a law applies: the mark of a part, the
  smallest accepted size, an error, that data changed, that no version
  is recorded for a date, or that a later version is in force.
- The recorded call sequence is a sequence of calls kept in this
  repository that uses every tool, a chosen size, a continuation and a
  place reference.

<a name="comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e"></a>
### Comparison set

Serves `docs/intent.md#comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0`.

The comparison set is fixed before testing begins, kept in this
repository, and changed only by a reviewed change to this section.

Servers, at the commits reviewed in December 2026:

| Server | Commit |
| --- | --- |
| https://github.com/groundcobra009/hourei-mcp-server | `59fded68a2e73edbc36cfaceac57f1d0b59f97f9` |
| https://github.com/kuro6061/e-gov-mcp | `2882c6c6bdf190166b21ecd505a87131f3e6aa47` |
| https://github.com/shuji-bonji/houki-egov-mcp | `1ccd01051b6a5f1113d39d69996b776a3ad7f317` |
| https://github.com/Laki-private/hourei-mcp | `8bb61abe6107773791db850c2b570b413068a219` |
| https://github.com/kandotrun/hourei | `3cd6c82bb8f588f88a2febd43d47e50bc86c8096` |
| https://github.com/michimani/jpn-laws-mcp-server | `050169fc0c5c75aabdcde080938942045a1b681c` |
| https://github.com/yabooung/jp-law-mcp | `2785f27b9feff16e00994e636d1fe2295b64499b` |
| https://github.com/ryoooo/e-gov-law-mcp | `955e7fd8f7f970395480c1c8fe7797683bcf7fcb` |
| https://github.com/kannkyo/e-gov-law-mcp | `79762a1602d347b92ec3b43e3ef0a888cc88beb0` |
| https://github.com/hrko9gis/e-gov-laws-mcp | `ad0ace66327c6a01e559a8ac7334852589e00ef9` |

Laws, by law number:

- 出入国管理及び難民認定法（昭和二十六年政令第三百十九号）
- 出入国管理及び難民認定法施行規則（昭和五十六年法務省令第五十四号）
- 借地借家法（平成三年法律第九十号）
- 民法（明治二十九年法律第八十九号）

Questions, each with the parts that state it:

| Question | Parts |
| --- | --- |
| Where does 出入国管理及び難民認定法 list the statuses of residence? | 別表第一, 別表第二 |
| Where does 出入国管理及び難民認定法 provide that a period of stay is fixed for each status of residence? | 第二条の二 |
| Where does 出入国管理及び難民認定法 state the extension of the period of stay? | 第二十一条 |
| Where does 出入国管理及び難民認定法施行規則 state how an extension of the period of stay is applied for? | 第二十一条 |
| Where does 借地借家法 state the requirements for a lessor's refusal to renew a building lease? | 第二十八条 |
| Where does 借地借家法 state the fixed-term building lease? | 第三十八条 |
| Where does 民法 state the lessor's duty to repair? | 第六百六条 |
| Where does 民法 state the lessee's duty to restore the property when a lease ends? | 第六百二十一条 |
| Where does 民法 state the security deposit? | 第六百二十二条の二 |

Before testing begins, each listed part is checked against the text the
data service returns for the version in force on the day of the check,
and that day is recorded with the set.

A server reaches a part when some sequence of its calls returns the
part's full text. For each server and question, the lowest cost found is
the cost of the cheapest call sequence recorded in this repository that
reaches every listed part with that server's own tools. A server that
cannot reach a part at all has, for that question, a cost higher than
any finite cost.

## Requirements

### §small-footprint

Serves `docs/intent.md#small-footprint-before-reading-v0.1.0-sha256-4c1031d67013fc1234076df0ab5f37c3797763b20ef0a5d533ac20a529af380e`.

**EARS**: The server shall have a fixed overhead, as defined in
`docs/spec.md#text-cost-v0.1.0-sha256-578d90aa6181df0ad6b9cd8529b49ee8232b2b9672fd37555dadeb72dc92c036`, smaller than the
fixed overhead of every server in
`docs/spec.md#comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e`.

**GWT**:
- Given every server of the comparison set started at its listed commit
- When the fixed overhead of each server and of this server is measured
- Then this server's fixed overhead is smaller than each of the others

### §table-of-contents-alone

Serves `docs/intent.md#contents-first-then-one-part-v0.1.0-sha256-0c1c512e1b3891606f2afa6cdf26e4de81c0035b6f01c2b950aa47fb8066b95f`.

**EARS**: When the assistant asks for the table of contents of a law
that has one, the server shall return the entries of that table of
contents and no text of any article, preamble, supplementary provision
or appendix, as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`.

**GWT**:
- Given each law of
  `docs/spec.md#comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e`
  that has a table of contents
- When the assistant asks for its table of contents
- Then the pieces, read to their end, hold every entry of that table of
  contents and no text of any article, preamble, supplementary provision
  or appendix

### §outline-without-table-of-contents

Serves `docs/intent.md#contents-first-then-one-part-v0.1.0-sha256-0c1c512e1b3891606f2afa6cdf26e4de81c0035b6f01c2b950aa47fb8066b95f`.

**EARS**: Where a law has no table of contents of its own, the server
shall return, when asked for one, an outline listing the law's division
headings, articles by number and caption, supplementary provisions and
appendices, as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`,
without their text.

**GWT**:
- Given a law whose text has no table of contents element
- When the assistant asks for its table of contents
- Then the reply lists the division headings, article numbers and
  captions, supplementary provisions and appendices, and no text of any
  of them

### §one-part-alone

Serves `docs/intent.md#contents-first-then-one-part-v0.1.0-sha256-0c1c512e1b3891606f2afa6cdf26e4de81c0035b6f01c2b950aa47fb8066b95f`.

**EARS**: When the assistant asks for one division, one article
(including an article with a branch number), one supplementary provision
or one appendix of a law, as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`,
the server shall return that part with every item it contains and no
item outside it, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, other than the headings of the divisions that contain it.

**GWT**:
- Given each law of
  `docs/spec.md#comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e`,
  and in it one part of each kind it has, including 民法 第六百二十二条の二
  and 民法 第三編 第二章 第七節
- When the assistant asks for each such part
- Then the pieces of each result, read to their end, hold the full text
  of that part, every item it contains and the headings of the
  divisions containing it, and no other item outside it

### §less-text-to-answer

Serves `docs/intent.md#less-text-to-reach-the-answer-v0.1.0-sha256-1a3ae3a29229ce6b14f3095b9709f888f6d766ff71d9ffc62ee711336646a0ac`.

**EARS**: For each question of
`docs/spec.md#comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e`,
the lowest cost found for this server, as defined there and counted as
in `docs/spec.md#text-cost-v0.1.0-sha256-578d90aa6181df0ad6b9cd8529b49ee8232b2b9672fd37555dadeb72dc92c036`,
shall be lower than the lowest cost found for every server of the set.

**GWT**:
- Given, for each server and question, the recorded call sequences and
  their measured costs
- When the lowest costs found are compared question by question
- Then this server's cost is lower than every other server's cost on
  every question, a server that cannot reach a part counting as higher
  than any finite cost

### §pieces-of-chosen-size

Serves `docs/intent.md#every-item-once-in-order-v0.1.0-sha256-d8db155c299b8e7c39e8ec2ada37bd5fc9f83999457b6965b780f5de7d8393d7`.

**EARS**: When a tool that returns items, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, is called with a
chosen size that is accepted, the server shall return a piece whose
size does not exceed the chosen size, except that a piece holding only
a single item that is not long, or only a single part of a long item,
may exceed the chosen size by no more than its overhead, all as defined
in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`.

**GWT**:
- Given a search, a table of contents and the text of 民法
- When each is read to its end with the minimum size, twice the minimum
  size and twenty times the minimum size
- Then no piece's size exceeds the chosen size, except a piece holding
  only a single item that is not long or only a single part of a long
  item, whose size exceeds the chosen size by no more than its overhead

### §size-below-minimum

Serves `docs/intent.md#every-item-once-in-order-v0.1.0-sha256-d8db155c299b8e7c39e8ec2ada37bd5fc9f83999457b6965b780f5de7d8393d7`.

**EARS**: If a tool that returns items, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, is called with a chosen size
that is not accepted, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
then the server shall reply with an error that states the smallest
accepted size and return no items.

**GWT**:
- Given every tool that returns items
- When each is called with a size of zero, a negative size, a size
  that is not a whole number, and a size one below the minimum size
- Then each reply is an error that states the smallest accepted size
  and holds no items

### §default-size

Serves `docs/intent.md#every-item-once-in-order-v0.1.0-sha256-d8db155c299b8e7c39e8ec2ada37bd5fc9f83999457b6965b780f5de7d8393d7`.

**EARS**: When a tool that returns items, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, is called without a size, a
continuation or a place reference, the server shall use the default
size, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
and every such tool's description shall state it in the same words.

**GWT**:
- Given every tool that returns items
- When each is called without a size for a result longer than the
  default size
- Then no piece's size exceeds the default size, except a piece holding
  only a single item that is not long or only a single part of a long
  item, whose size exceeds the default size by no more than its
  overhead, and every description states the same default size

### §continue-where-the-last-piece-ended

Serves `docs/intent.md#every-item-once-in-order-v0.1.0-sha256-d8db155c299b8e7c39e8ec2ada37bd5fc9f83999457b6965b780f5de7d8393d7`.

**EARS**: When a tool that returns items is called with the continuation
its previous piece returned, and the data that continuation was made
from has not changed, the server shall return the next items in order,
so that the pieces together return every item exactly once, and the last
piece shall carry no continuation, all as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373` and
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`.

**GWT**:
- Given a keyword search, the table of contents of 民法 and the text of
  民法, each read to its end with twice the minimum size
- When the items of all pieces of each are joined in order
- Then each joined list equals the full item list, with no item missing,
  repeated or out of order, and only the last piece lacks a continuation

### §marked-parts-of-a-long-item

Serves `docs/intent.md#every-item-once-in-order-v0.1.0-sha256-d8db155c299b8e7c39e8ec2ada37bd5fc9f83999457b6965b780f5de7d8393d7`.

**EARS**: If a single item, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, is long, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
then the server shall return it in parts, each one piece of its own
and no longer than the chosen size, each ending at the last boundary of
a paragraph, numbered clause, sub-clause or table row that keeps the
part within the chosen size, or at a code point boundary when no such
boundary does, each part marked with the
item it belongs to and its position among the parts, and shall continue
through the remaining parts with a continuation like any other piece. An
item that is not long shall not be split: when the space left in a piece
is too small for it, it starts the next piece, alone if need be.

**GWT**:
- Given 別表第一 of 出入国管理及び難民認定法 and a chosen size smaller
  than it
- When it is read to its end
- Then every part names 別表第一 and its position, no part is longer
  than the chosen size, no piece exceeds the chosen size by more than
  its overhead, and the parts joined in order equal the full appendix
  text
- Given 民法 read with a chosen size larger than any of its articles
  but smaller than the longest article plus the overhead of a piece
- When it is read to its end
- Then no article is split into parts

### §changed-data-said

Serves `docs/intent.md#every-item-once-in-order-v0.1.0-sha256-d8db155c299b8e7c39e8ec2ada37bd5fc9f83999457b6965b780f5de7d8393d7`.

**EARS**: If the data a continuation was made from, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
has changed, then the server shall say that the data changed and shall
return no items, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, in that reply.

**GWT**:
- Given a continuation in the text of one version of a law, and a
  continuation in a keyword search
- When the first is used after the data service records a new update
  time for that version, and the second after the search's results
  change at any position, before or after the continuation's
- Then each reply states that the data changed and returns no items

### §whole-law-nothing-left-out

Serves `docs/intent.md#whole-law-with-nothing-left-out-v0.1.0-sha256-28e0d6f1f43599960f9c2d5c5522d9193a7d0aee671e59e0c8357887d44dab61`.

**EARS**: When a whole law is read piece by piece to its end while the
data it draws on, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
does not change, the server shall return, among the items of its
pieces, every text node of the law's full text from the data service,
including the table of contents, preamble, supplementary provisions of
amending laws and every appendix, as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`,
each exactly once, and, for every figure, whether an appended figure or
one inside an article or table, its title, its file reference and how to
obtain the file.

**GWT**:
- Given each law of
  `docs/spec.md#comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e` and its
  full text from the data service with amending supplementary provisions
  included
- When the law is read to its end through this server
- Then every text node of the full text appears exactly once among the
  items of the pieces, and every figure, appended or inside an article
  or table, appears with its title, file reference and how to obtain
  the file

### §no-reply-cut-off

Serves `docs/intent.md#no-reply-cut-off-v0.1.0-sha256-34a3533abf5dfe3e5bdb42d67925dc47ed21b8dd6191f67ff26a22f1f03f5f33`.

**EARS**: The server shall not shorten, summarize or truncate any reply,
and shall return in pieces, with continuations, every result larger
than the chosen size, or than the default size when none is chosen,
other than a piece holding only a single item that is not long or only
a single part of a long item, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`.

**GWT**:
- Given every tool of the server and, for each, an input whose full
  result exceeds the default size
- When each tool is called
- Then its first reply either holds the complete result or carries a
  continuation, and reading on returns the complete result

### §failure-said

Serves `docs/intent.md#no-reply-cut-off-v0.1.0-sha256-34a3533abf5dfe3e5bdb42d67925dc47ed21b8dd6191f67ff26a22f1f03f5f33`.

**EARS**: If the data service fails or returns an error while the server
prepares a reply, then the server shall say that the request failed and
shall not present partial text as a complete reply.

**GWT**:
- Given a data service that returns an error for one request
- When the server needs that request for a reply
- Then the reply is marked as an error and holds no law text presented
  as complete

### §place-reference-for-every-item

Serves `docs/intent.md#return-to-the-same-place-later-v0.1.0-sha256-c6f3a9096eb2154c5691dcab2735de0e1b5dfe88a417ba2c3cc1b674875b28ef`.

**EARS**: The server shall return a place reference with every item of
every reply, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373` and
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`.

**GWT**:
- Given replies of every tool that returns items
- When their items are read
- Then each item carries a place reference

### §return-to-a-place

Serves `docs/intent.md#return-to-the-same-place-later-v0.1.0-sha256-c6f3a9096eb2154c5691dcab2735de0e1b5dfe88a417ba2c3cc1b674875b28ef`.

**EARS**: When the assistant opens a place reference or a continuation
that the server returned earlier, without a size or with the size it
was made with, even after the server has restarted
and in a new conversation, and the data it was made from, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
has not changed, the server shall return the same items, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, with the same law text as
before.

**GWT**:
- Given a place reference to 借地借家法 第三十八条 and a continuation in
  the middle of 民法, both returned by the server
- When the server is restarted and both are opened in a new connection
  without a size
- Then each returns the same items with the same law text as before

### §changed-place-said

Serves `docs/intent.md#return-to-the-same-place-later-v0.1.0-sha256-c6f3a9096eb2154c5691dcab2735de0e1b5dfe88a417ba2c3cc1b674875b28ef`.

**EARS**: When the assistant opens a place reference, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
the server shall, if the data it was made from has changed, say that the
data changed and return no items, as defined in
`docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, and shall, if that data is unchanged
but a version later than the referenced one is in force on the day of
reading, as defined in
`docs/spec.md#version-and-force-terms-v0.1.0-sha256-b566fd12d4e9fa676f04bf6b233d67d291de39675821e494fbfd93f95da30d59`,
return the referenced items and state that a later version is in force,
naming both versions.

**GWT**:
- Given two place references, one to a version whose update time the
  data service has since changed, and one to a version superseded
  by a later version now in force
- When each is opened
- Then the first reply states that the data changed and returns no
  items, and the second returns the referenced items and names both
  versions

### §version-and-force-in-every-reply

Serves `docs/intent.md#version-and-force-stated-v0.1.0-sha256-32a1b270b8fc4a4d353880a5eaa06cfad193beed3eef4207ef68bc8e9618bcfb`.

**EARS**: The server shall state, in every reply that carries law text,
as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
and for each law whose text it carries, the law title and law number, as
named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`,
the version and its enforcement date, the day of reading, and the force
statement for that day, as defined in
`docs/spec.md#version-and-force-terms-v0.1.0-sha256-b566fd12d4e9fa676f04bf6b233d67d291de39675821e494fbfd93f95da30d59`.

**GWT**:
- Given replies of every kind that carry law text, including every
  piece of a long result and replies carrying text of two laws
- When each reply is read
- Then each names, for each law whose text it carries, that law's title,
  number, version, enforcement date, day of reading and force statement

### §default-version

Answers the intent's open question on which version is read by default.

**EARS**: Where the assistant names neither a date nor a version, the
server shall read the latest version whose enforcement date is
confirmed and on or before the day of reading, where the assistant
names a date only, the latest version whose enforcement date is
confirmed and on or before that date, and
where the assistant names a version, that version, each with its force
statement for the day of reading, as defined in
`docs/spec.md#version-and-force-terms-v0.1.0-sha256-b566fd12d4e9fa676f04bf6b233d67d291de39675821e494fbfd93f95da30d59`.

**GWT**:
- Given 民法, a past date on or after 1 April 2017, a version not yet in
  force, and a law repealed before the day of reading
- When the assistant reads 民法 with no version, with the date and with
  that version, and reads the repealed law with no version
- Then the replies carry, in turn, the version in force on the day of
  reading, the version in force on that date, and the named version, and
  for the repealed law its last version with a force statement saying it
  is repealed and since when

### §no-version-for-the-date

Answers the intent's open question on which version is read by default,
for dates the data service does not cover.

**EARS**: If the data service records no version of a law whose
enforcement date is confirmed and, as defined in
`docs/spec.md#version-and-force-terms-v0.1.0-sha256-b566fd12d4e9fa676f04bf6b233d67d291de39675821e494fbfd93f95da30d59`,
is on or before the date the reading asks for, or, when the reading
names neither a date nor a version, on or before the day of reading,
then the server shall say that no version is recorded with a
confirmed enforcement date on or before that date, name the earliest
recorded version, and return no law text.

**GWT**:
- Given 民法 and a date earlier than the enforcement date of its
  earliest recorded version
- When the assistant reads 民法 for that date
- Then the reply says that no version is recorded with a confirmed
  enforcement date on or before that date, names the earliest recorded
  version, and holds no law text

### §one-way-to-continue

Serves `docs/intent.md#one-way-to-continue-v0.1.0-sha256-4b92f01a639c252640c402c136c2da73e0616316dfd8aedb882a7a82b8707dee`.

**EARS**: The server shall give every tool that returns items, as defined
in `docs/spec.md#items-v0.1.0-sha256-b216f967988e73241712fb5eb6654d3e56e08d0743f2e360aa5942ee75d10373`, the same size input and
the same continuation input under the same names, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
return the continuation
under the same field name, and describe them in the same words in every
tool description.

**GWT**:
- Given the tool list of the server
- When the input schemas, output schemas and descriptions of the tools
  that return items are compared
- Then the size and continuation inputs, the continuation field and
  their descriptions are identical across those tools

### §works-behind-gateways

Serves `docs/intent.md#works-behind-gateways-v0.1.0-sha256-628b27355f25c95a74eac613c5f270199e7eb355ca7f825e5e43ff3cbdc90dd6`.

**EARS**: When the same build and configuration of the server is reached
through IBM ContextForge or Docker MCP Gateway, each at a release
recorded in this repository before testing begins, the server shall
return, for every call of the recorded call sequence, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
the same result as over a direct connection.

**GWT**:
- Given one build and configuration of the server, and the recorded
  call sequence
- When the sequence is run directly and through each of the two gateways
- Then every result through a gateway equals the direct result, tool
  names compared after any renaming the gateway documents and applies on
  its own side

### §protocol-revisions

Serves `docs/intent.md#works-behind-gateways-v0.1.0-sha256-628b27355f25c95a74eac613c5f270199e7eb355ca7f825e5e43ff3cbdc90dd6`.

**EARS**: The server shall serve MCP revision 2026-07-28, which has no
protocol-level sessions and no `initialize` handshake, and MCP revision
2025-11-25, which starts with an `initialize` handshake, over Streamable
HTTP and over standard input and output.

**GWT**:
- Given a client of each revision on each transport
- When the client lists the tools and reads one article
- Then each succeeds with the same article text

### §reading-guide-offered

Serves `docs/intent.md#reading-guide-helps-v0.1.0-sha256-58954e0b5886aac23f79ab426bed0e18c4e9fad3c07c01ebc975cfe847f7c555`.

**EARS**: The server shall offer at least one reading guide as a skill
of the Skills over MCP extension (`io.modelcontextprotocol/skills`) and
summarize it in the server's instructions, which a client receives from
`server/discover`, or from `initialize` under revision 2025-11-25.

**GWT**:
- Given a client with the Skills extension, and a client without it that
  calls `server/discover`
- When each connects
- Then the first can list and open the reading guide, and the second
  receives its summary in the server's instructions

### §reading-guide-helps

Serves `docs/intent.md#reading-guide-helps-v0.1.0-sha256-58954e0b5886aac23f79ab426bed0e18c4e9fad3c07c01ebc975cfe847f7c555`.

**EARS**: For each question of
`docs/spec.md#comparison-set-v0.1.0-sha256-bff8baabc19dbe376694cfca907f96795d128b103cef0b7aa761d459b758c55e`, the
median cost of a question, as defined in
`docs/spec.md#text-cost-v0.1.0-sha256-578d90aa6181df0ad6b9cd8529b49ee8232b2b9672fd37555dadeb72dc92c036`, over runs of an
assistant that follows the reading guide shall be no higher than over
runs of the same assistant on the same server with the reading guide
and its summary in the instructions removed, and lower on at least one
question.

**GWT**:
- Given an assistant model, client and number of runs per question,
  recorded in this repository before testing begins
- When each question is run that many times with the guide and without
  it, a run that does not reach every listed part counting as higher
  than any finite cost
- Then the median cost with the guide is no higher on every question and
  lower on at least one

### §no-legal-advice

Serves `docs/intent.md#no-legal-advice-v0.1.0-sha256-187efa75f96bdbcefa00168d83ed91dcb1e694c064ca84d5c8d5395fab2894a7`.

**EARS**: The server shall return in its tool replies, whatever their
input, only law text from
the data service, facts the data service records about it, the day of
reading and force statements, as defined in
`docs/spec.md#version-and-force-terms-v0.1.0-sha256-b566fd12d4e9fa676f04bf6b233d67d291de39675821e494fbfd93f95da30d59`,
place references, continuations and reading notices, as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
the source line and the statement that the text was divided and
reformatted, shall offer no input whose stated purpose is a description
of a reader's situation, and shall state in its reading guides and
instructions that it hands over law text and does not judge how a law
applies.

**GWT**:
- Given the tool list, every reading guide, the instructions, the
  replies to the recorded call sequence, as defined in
  `docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
  and a keyword search whose
  words describe a reader's situation
- When a reviewer reads them against this requirement
- Then no input's description asks for a reader's situation, the
  situation search returns only search results, no reply holds text the
  server composed about how a law applies, and the reading guides and
  instructions state that the server hands over law text and does not
  judge how it applies

### §source-attribution

Serves the intent's constraint on public material and attribution, and
answers its open question on attribution by attributing in every case.

**EARS**: The server shall state, in every reply that carries law text,
as defined in
`docs/spec.md#pieces-and-references-v0.1.0-sha256-683eecaefe54f6093962fe37bfa2326efc12fff2399908a9c1ae3db86635c2c9`,
the source line 出典：e-Gov法令検索（https://laws.e-gov.go.jp/） and that
dogear-lex-mcp divided and reformatted the text.

**GWT**:
- Given replies of every kind that carry law text
- When each reply is read
- Then each holds that source line and the statement that the text was
  divided and reformatted by dogear-lex-mcp

### §gentle-on-the-data-service

Answers the intent's open question on how heavily the data service may be
queried, which its documentation leaves open.

**EARS**: The server shall send requests to the data service at no more
than a configurable number of requests per second, whose default the
project's README states.

**GWT**:
- Given a configured number of requests per second
- When the server prepares replies that need more requests than that
  number within one second
- Then no one-second window holds more requests than the configured
  number

### §read-only-tools

Answers, as far as the published criteria reach, the intent's open
question on the public connector directory.

**EARS**: The server shall give every tool a title and the annotation
`readOnlyHint: true`.

**GWT**:
- Given the tool list of the server
- When each tool definition is read
- Then each has a title and `readOnlyHint` set to true

## Design

These decisions serve the requirements of this spec and may change in
`docs/plan.md` as long as every requirement is still met.

- Stateless: a continuation or a place reference is an opaque string
  that encodes the tool and its inputs, the law, the version, the data
  service's last update time
  for that version (`updated`), the position and the chosen size. A continuation or a place reference in a search carries,
  besides these, the query and a digest of
  every result the search returns, in order, each given by its law,
  version, update time and, for a matched passage, its position in the
  law, so that the server can run the whole search again,
  compute the same digest, and compare before returning any item. This
  costs a full search per piece, which §gentle-on-the-data-service
  bounds. The server stores nothing between
  calls, so a restart loses no place. This follows the MCP 2026-07-28
  tool guidance that cross-call state is a server-minted handle passed as
  an ordinary tool argument, because MCP pagination covers list
  operations and not tool calls.
- Few tools, to keep the fixed overhead small: search laws, keyword
  search, table of contents, read (a whole law or one part, with size,
  continuation and version inputs), and list versions.
- Law text is parsed from the data service's XML, because the OpenAPI
  document marks its JSON output as a trial that may change.
- Amending supplementary provisions are always requested, so
  `omit_amendment_suppl_provision` is never set to true.
- A part that the data service cannot return alone is cut from the
  version's full text by the server.
- Results use structured content with an output schema, plus the same
  JSON as text, as the MCP tools page recommends.

## Checks the ontology leaves to this spec

`ontology/out-of-graph-checks.tsv` lists the checks that the project's
ontology graph cannot hold, one row per check, named in its `source`
column after the axioms of `ontology/decision-axioms.tsv`. They run as
follows:

- Row I02, whether a reply or reading guide gives legal advice:
  §no-legal-advice.
- The two rows I03-I04, that each reply states version and force for
  each law whose text it carries, and that the statement comes from the
  reply carrying the text and is about that same law:
  §version-and-force-in-every-reply.
- Row I05, no reply cut off: §no-reply-cut-off and
  §marked-parts-of-a-long-item.

## Answers to the intent's open questions

| Open question | Answer in this spec |
| --- | --- |
| Does attribution apply to statute text? | Not settled by the sources. The server attributes every reply carrying law text (§source-attribution). |
| Can a chapter be fetched alone? Are branch-numbered articles reachable the same way? | Required of the server either way (§one-part-alone). Read from the data service on 2026-12-17: `elm=MainProvision-Article_622_2` returns 民法 第六百二十二条の二, and `elm=MainProvision-Chapter_3` returns 借地借家法 第三章. |
| Would the server qualify for the public connector directory? | Not settled. The server meets the published annotation criterion (§read-only-tools). |
| Which version is read by default? May the assistant choose? | The latest version whose enforcement date is confirmed and on or before the day of reading, and yes (§default-version). |
| How heavily may the data service be queried? | Not documented. The server limits its own rate (§gentle-on-the-data-service). |

## Areas of concern

- A server of the comparison set that cannot be started at its listed
  commit cannot be measured. Counting it as beaten would weaken the
  intent's criteria, so such a case goes to the project owner instead.
- This spec judges by code points and does not show that code points
  and tokens rank the servers the same way. Token counts are reported
  beside the code point counts so that any difference is visible.
- The lowest cost found depends on how hard the cheapest call sequence
  of each server is searched for. Recording every sequence in this
  repository lets anyone propose a cheaper one.
- The data service's point-in-time data starts on 1 April 2017, so a
  reading for an earlier date may find no version
  (§no-version-for-the-date). How the data service records the
  enforcement date of a version in force on 1 April 2017 is not yet
  checked.
- The data service's OpenAPI document warns, in the context of its
  Swagger UI page, that a large full text may fail. Long laws such as
  民法 may need to be read part by part.
- In a law divided into parts (編), `elm=MainProvision-Chapter_2`
  returns the first matching chapter, 第一編 第二章 of 民法, so a chapter
  is addressed by its full path, such as `Part_3-Chapter_2-Section_7`
  for 第三編 第二章 第七節 (read from the data service on 2026-12-17).
- IBM ContextForge documents acceptance of MCP revision 2026-07-28 in
  its configuration page. Docker MCP Gateway's documentation names only
  revision 2025-11-25. Kong's AI MCP Proxy lists 2025-06-18 and
  2025-11-25 for upstream servers, and Azure API Management requires
  2025-06-18 or later. This is why §protocol-revisions keeps 2025-11-25.
- A keyword search result in the data service carries `total_count`,
  `sentence_count`, `next_offset` and `items`, and no snapshot
  identifier, so detecting that its results changed requires running the
  search again and comparing.
- The data service's documentation does not say whether the pages of a
  search come from one snapshot. If they do not, running a search again
  may join pages from before and after a change and reproduce the old
  digest. This is checked at plan time.
- A version-list continuation or place reference stores one version,
  its update time and a position, not the whole list. If a revision is
  added to the list during a read, later positions may shift while every
  stored update time stays the same, so the stored values alone cannot
  show that the list changed (§changed-data-said). How the server
  detects this, for example with the digest used for searches, is chosen
  at plan time.
- A client that does not use the server's instructions and has no
  Skills extension receives no reading guide. The summary is not copied
  into tool descriptions, to keep the fixed overhead small.
- Whether a personal server over a public government API counts as an
  API it may "legitimately proxy" under the connector directory's review
  criteria is not settled by the sources.
- Statements about outside systems are dated. A source whose hash no
  longer matches is read again before the statement that relies on it is
  used.
