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
retrieved on 2026-12-13 unless its entry gives another date. A web page
is cited by its Wayback Machine capture,
`https://web.archive.org/web/«timestamp»id_/«URL»`, whose timestamp is
the time of capture and may differ from the retrieval date. A hash is
the SHA-256 of the bytes of the cited capture or file, after any
transfer compression is removed, so anyone can compare a fresh copy. The data service's
terms and help pages, whose text comes from script files renamed with
each release of the site, are cited otherwise: by their page URLs and
the captures of those script files.

- MCP specification, pinned to commit
  `f440e1ea5997b8d47a736435652f99ccb7b5eeed` of
  https://github.com/modelcontextprotocol/modelcontextprotocol. Revision
  2026-07-28: pagination
  (`docs/specification/2026-07-28/server/utilities/pagination.mdx`),
  tools (`docs/specification/2026-07-28/server/tools.mdx`), Streamable
  HTTP (`docs/specification/2026-07-28/basic/transports/streamable-http.mdx`),
  changelog (`docs/specification/2026-07-28/changelog.mdx`) and schema
  (`schema/2026-07-28/schema.ts`). Revision 2025-11-25: lifecycle
  (`docs/specification/2025-11-25/basic/lifecycle.mdx`, retrieved
  2026-12-17).
- Data service OpenAPI document, `info.version` 2.1.139:
  https://web.archive.org/web/20260511152902id_/https://laws.e-gov.go.jp/api/2/swagger-ui/lawapi-v2.yaml
  (sha256 `342e2760ffcafc6b43f966e4a2b1e31dc148ea85e7f0290306237d48eabc6fdc`).
- Data service release notice, which states that point-in-time data
  starts on 1 April 2017 (「※平成29年4月1日以降のデータに対応」):
  https://web.archive.org/web/20261221142841id_/https://laws.e-gov.go.jp/file/%E6%B3%95%E4%BB%A4API%E3%83%90%E3%83%BC%E3%82%B8%E3%83%A7%E3%83%B32%E3%83%AA%E3%83%AA%E3%83%BC%E3%82%B9%E3%81%AE%E3%81%8A%E7%9F%A5%E3%82%89%E3%81%9B.pdf
  (sha256 `2348c5bc6f7e1859cd9f87f6e1e766e03b42aedd6bcbe61714f69de92e7778ea`).
- Data service responses read on 2026-12-17, for the observations in
  "Data-service properties":
  https://web.archive.org/web/20261221142540id_/https://laws.e-gov.go.jp/api/2/law_data/129AC0000000089?elm=MainProvision-Article_622_2&response_format=json&json_format=light (sha256 `ffb0a18d29ca501011b4e2230348d8931a711d3a3cacfe134bcb670c754c9eab`),
  https://web.archive.org/web/20261221142721id_/https://laws.e-gov.go.jp/api/2/law_data/403AC0000000090?elm=MainProvision-Chapter_3&response_format=json&json_format=light (sha256 `e2bac8c6c76e76b91890b8e63b311154e9e614e49f3a7c1314ce710ce1c9d401`),
  https://web.archive.org/web/20261221142609id_/https://laws.e-gov.go.jp/api/2/law_data/129AC0000000089?elm=MainProvision-Chapter_2&response_format=json&json_format=light (sha256 `018ddcd89f7251eff9d7c9a8c047d68a9e343142fc9d4b74c0766fe519c6a7fc`)
  and
  https://web.archive.org/web/20261221142647id_/https://laws.e-gov.go.jp/api/2/law_data/129AC0000000089?elm=MainProvision-Part_3-Chapter_2-Section_7&response_format=json&json_format=light (sha256 `483b6d7df41d4172e74002de2532fe6175ab8b5e11206184b1a0d08377575bce`).
- Data service responses read on 2026-12-22, for the observations in
  "Data-service properties": the keyword search for 敷金 in acts,
  https://web.archive.org/web/20261222091926id_/https://laws.e-gov.go.jp/api/2/keyword?keyword=%E6%95%B7%E9%87%91&law_type=Act&limit=5&response_format=json
  (sha256 `da9e936535ab7ea7a7a92ce5d6dbf91c8a801909b709fe9c5db81c4fa969de7a`),
  the same with `sentence_text_size=100000`,
  https://web.archive.org/web/20261222092032id_/https://laws.e-gov.go.jp/api/2/keyword?keyword=%E6%95%B7%E9%87%91&law_type=Act&limit=5&sentence_text_size=100000&response_format=json
  (sha256 `1ed10d7483eed4783c9c6324a3972463e45c8ad03b557d7f3b540172cf49a2cb`),
  with `limit=10` and `sentence_text_size=100000`,
  https://web.archive.org/web/20261222092204id_/https://laws.e-gov.go.jp/api/2/keyword?keyword=%E6%95%B7%E9%87%91&law_type=Act&limit=10&sentence_text_size=100000&response_format=json
  (sha256 `8bf8cecf11b6256992fd8590007ed3ec68a15775a582b74876c139c8edfd80bf`),
  with `limit=5`, `offset=5` and `sentence_text_size=100000`,
  https://web.archive.org/web/20261222092242id_/https://laws.e-gov.go.jp/api/2/keyword?keyword=%E6%95%B7%E9%87%91&law_type=Act&limit=5&offset=5&sentence_text_size=100000&response_format=json
  (sha256 `8b9231e36101d90a5fd147b8312a80fa62945aa5dc30db248563bb66a50a0090`)
  and with `limit=1000` and `sentence_text_size=100000`,
  https://web.archive.org/web/20261222092318id_/https://laws.e-gov.go.jp/api/2/keyword?keyword=%E6%95%B7%E9%87%91&law_type=Act&limit=1000&sentence_text_size=100000&response_format=json
  (sha256 `b5ac0c80a5aa948302f722e25710709e07300b2dad6cfa2ce0841db8950b6eee`),
  and the revision history of 借地借家法,
  https://web.archive.org/web/20261222092427id_/https://laws.e-gov.go.jp/api/2/law_revisions/403AC0000000090?response_format=json
  (sha256 `66f95989cedf397c1d7fb694a39a12a47e59686c51e1b35c333f6e7a7ebba075`).
- Copyright Act (著作権法), Article 13, item 1, which states that laws
  are not subject to copyright (「憲法その他の法令」):
  https://web.archive.org/web/20261221142748id_/https://laws.e-gov.go.jp/api/2/law_data/345AC0000000048?elm=MainProvision-Article_13&response_format=json&json_format=light
  (retrieved 2026-12-21, sha256 `36ff1fb091e4c7c6f1c922dcf5a70cd110e719b2bf7653f8a297f14e38a65faf`).
- Data service terms, https://laws.e-gov.go.jp/terms/, which state that
  the Public Data License version 1.0 applies to the site
  (「公共データ利用規約（第1.0版）」（PDL1.0）が適用されています), and help,
  https://laws.e-gov.go.jp/help/, which states that the Official Gazette
  prevails where the site's law data differs from it
  (「官報が優先します」). The script files that hold their text are
  https://web.archive.org/web/20261218015708id_/https://laws.e-gov.go.jp/assets/terms-a5a45db6.js
  (sha256 `72d3f23a32cce2f7dff62afd7d3669bad856ff23ff926b159907c2003f9b3277`)
  and
  https://web.archive.org/web/20261218015705id_/https://laws.e-gov.go.jp/assets/help-20adf7cc.js
  (sha256 `9184be4af3afb781a1e86b2fb079d4cb0d1bbcf10e3561d3d0484a8432375596`).
- Public Data License version 1.0 (PDL1.0), which requires a source line
  (「本コンテンツを利用する際は出典を記載してください」) and, for edited
  content, a statement that it was edited and by whom
  (「編集・加工等を行ったこと及びその主体を記載してください」):
  https://web.archive.org/web/20261221143001id_/https://www.digital.go.jp/resources/open_data/public_data_license_v1.0
  (retrieved 2026-12-21, sha256 `cc4ef808d4fde8ca01928a501959bb6e115e1067387d79990e73cb20e7603adc`;
  the page's hash changes with each release of the site, which renames
  its style and script links, so the license text is what to compare).
- Gateway documentation:
  - IBM ContextForge README
    https://raw.githubusercontent.com/IBM/mcp-context-forge/0aeca074bf14323fe5740565c6e057471f150a5a/README.md
    (sha256 `e2db18d2789af838f3d8a1d702443999068ed32fc11c5edde2c9e5502d454b48`)
    and configuration page
    https://raw.githubusercontent.com/IBM/mcp-context-forge/7e8c1a31afd32dc372573d57e5477f9742c8361d/docs/docs/manage/configuration.md
    (retrieved 2026-12-17, sha256 `d880f5fecc54b532e8b04b2911278770acbb0f44dd8cd1b8ab011661a2399121`).
  - IBM ContextForge v1.1.4 test that it puts its own name in
    `io.modelcontextprotocol/serverInfo`
    https://raw.githubusercontent.com/IBM/mcp-context-forge/336b7f350acc61550cbad85779355df455d55fa8/tests/live_gateway/mcp/test_server_info_stamp.py
    (retrieved 2026-12-24, sha256 `bb503c88a95cae0fb31e5e5bd183c8db6ca333e7bbf7a29aa34ce408cba9d8a3`).
  - agentgateway page on MCP revisions
    https://raw.githubusercontent.com/agentgateway/website/dcb2fb840fb37a2e554bdd1cdacdf164a30d12ed/assets/agw-docs/pages/agentgateway/mcp/spec-compatibility.md
    (retrieved 2026-12-24, sha256 `0c669ce80af161676a6560ae970946dcb7dffe60fa3f7b5bb2321785382e906b`).
  - Kong AI MCP Proxy https://web.archive.org/web/20261221142413id_/https://developer.konghq.com/plugins/ai-mcp-proxy/
    (sha256 `9629bbafcdcb9d72553e7a5b274e302d0e786caf7f711a11a14b708e79f275af`)
    and Azure API Management
    https://web.archive.org/web/20261221142458id_/https://learn.microsoft.com/en-us/azure/api-management/expose-existing-mcp-server
    (sha256 `4b8c9970927528d9651a6861267b125e3a46be79a3fdc40000fd47af682d61fb`),
    both retrieved 2026-12-17.
- Connector directory submission and review criteria:
  https://web.archive.org/web/20261221142334id_/https://claude.com/docs/connectors/building/submission.md
  (sha256 `53ba2cae5c17c4a50c3c18626e4331a199ebab0b724abcaf7e4f4c91149ec1d2`;
  relied on at `#line=72,73`)
  and https://web.archive.org/web/20261221142304id_/https://claude.com/docs/connectors/building/review-criteria.md
  (sha256 `35be30bcb82cb12a9ba94e3d51d0852ef2b37417c28738d015114b809bd02953`;
  relied on at `#line=42,43` and `#line=76,77`), both retrieved
  2026-12-21.
- The ten servers of the comparison set, at the commits listed in
  `docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056`.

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

<a name="version-and-force-terms-v1.0.0-sha256-96d18faaf835589ca104310e63b2cfedbe4aa953d378efa23f521693b0adb93b"></a>
### Version and force terms

- A version is one revision of a law, identified by the data service's
  law revision ID (`law_revision_id`).
- The day of reading is the calendar date in JST on which a reply is
  made.
- The enforcement date of a version is the date the data service
  records as its `amendment_enforcement_date`.
- A force statement is the status the data service gives for a version
  in its reply, passed on as it gives it: its `current_revision_status`,
  one of `CurrentEnforced`, `UnEnforced`, `PreviousEnforced` and
  `Repeal` (OpenAPI document, version 2.1.139, captured 2026-05-11),
  with its repeal status and the enforcement date it records. The
  server derives no status of its own.
- When the data service records an enforcement comment or a scheduled
  enforcement date (`amendment_scheduled_enforcement_date`), the force
  statement is followed by that record, repeated word for word without
  interpreting it. The data service describes a scheduled enforcement
  date as a pseudo date that is not necessarily the actual one
  (「擬似的な施行期日（実際の施行期日とは限らない）」).

<a name="items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7"></a>
### Items

An item is the unit that every reply returning items counts, with the
parts of a law as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`:

- In a search for laws, one law found is one item.
- In a keyword search, one matched passage is one item.
- In a table of contents, one entry, such as a chapter title with its
  article range, is one item.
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

<a name="text-cost-v0.1.1-sha256-8f59657d9baa6d312489dc67198130b5a3bac58c05629144ef7fa9ea4804c2a4"></a>
### Text cost

Text cost is a count of Unicode code points of text that a server hands
to the assistant. JSON is counted as serialized with no whitespace
between tokens and with non-ASCII characters written as themselves, not
as `\u` escapes.

- Fixed overhead: every tool definition the server lists (name, title,
  description, input schema and output schema), the server's
  instructions, and the name and description of each skill it offers,
  all before any law is read. This is the share of the assistant's
  working memory that
  `docs/intent.md#small-footprint-before-reading-v0.1.0-sha256-4c1031d67013fc1234076df0ab5f37c3797763b20ef0a5d533ac20a529af380e`
  speaks of.
- Cost of a question: the fixed overhead, plus the arguments of every
  call made, serialized as JSON, plus every reply, plus the text of
  every skill file the assistant opens. A reply counts its text content
  blocks, or its serialized structured content when it has no text
  block.

Code points are counted, not tokens, because a code point count is the
same for every model. Token counts may be reported beside it, and no
criterion is judged on them.

<a name="pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960"></a>
### Pages, page sizes and cursors

- A reply is the server's response to one call. A page is a reply of
  a tool that returns items. A result set is the sequence of pages returned
  by a first call and the calls that continue it.
- The length of a page is the count of Unicode code points of its text
  content blocks, or of its serialized structured content when it has no
  text block.
- The length of an item, or of a part of an item, is the count of
  Unicode code points of its own text. The length of a result set is
  the sum of the lengths of its items. An item is long when its length
  exceeds the page size.
- The overhead of a page is its length minus the lengths of the items
  and parts of items it holds:
  its statements and the structure that holds them.
- Law text is text taken from a law's full text: the items of the text
  of a law, table of contents entries and matched passages.
- The statements of a page are the source line, its cursor when items
  remain, and, for each law whose law text it carries, the version and
  force statements and the statement that the text was divided and
  reformatted. The law title and law number in a page's
  statements are not an item.
- The default page size is the size a tool uses in a call that passes no
  page size. The page size of a call is the size it passes, or the default
  page size when it passes none. It applies to that call only.
- The minimum page size is one value shared by every tool and stated by every
  tool. It is no smaller than twice the largest overhead of a page that
  holds one item of a law of
  `docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056`,
  so that the overhead of such a page takes at most half of the
  minimum page size.
- A page size is accepted when it is a whole number no smaller than
  the minimum page size. The default page size is one value shared by every tool,
  stated by every tool, and no smaller than the minimum page size.
- A cursor is a string a page returns when items remain, which
  the assistant passes back to read the next page. It holds the
  position where the next page starts: the next item, or, after a part
  of a long item, the code point of that item where its next part
  starts. In the text or table of contents of a law, it also holds the
  version read.
  It is how the assistant gives where to continue, as
  `docs/intent.md#one-way-to-continue-v0.1.1-sha256-35927ce16a24f347fea10b7b137ae360a4139777ad8bba32f1e6c6369985550f`
  speaks of it.
- The data service's replies for a result set are the replies it
  returned to the calls the server made to it while serving the pages
  of that result set, as recorded between the server and the data
  service. In a search, each reply holds the results from one `offset`.
  For a law's text or table of contents, each reply holds the whole
  of what the call asked for: the text of the law or of one part of
  it, or the table of contents, of the version read.
- A reading notice is a statement the server makes about the reading
  itself and never about how a law applies: the mark of a part, the
  smallest accepted page size, that the data service gives no table of
  contents, or an error.
- The recorded call sequence is a sequence of calls kept in this
  repository that uses every tool, a page size and a cursor.

<a name="comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056"></a>
### Comparison set

Serves `docs/intent.md#comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0`.

The comparison set is fixed before testing begins, kept in this
repository, and changed only by a reviewed change to this section.

Servers, at the commits reviewed in December 2026. The last column
cites the code, at that commit, of a long reply that cannot be read in
pages. This was found by reading the code, not by running the server:

| Server | Commit | A long reply that cannot be read in pages |
| --- | --- | --- |
| https://github.com/groundcobra009/hourei-mcp-server | `59fded68a2e73edbc36cfaceac57f1d0b59f97f9` | https://raw.githubusercontent.com/groundcobra009/hourei-mcp-server/59fded68a2e73edbc36cfaceac57f1d0b59f97f9/index.js#line=130,184 |
| https://github.com/kuro6061/e-gov-mcp | `2882c6c6bdf190166b21ecd505a87131f3e6aa47` | https://raw.githubusercontent.com/kuro6061/e-gov-mcp/2882c6c6bdf190166b21ecd505a87131f3e6aa47/src/mcp_server.py#line=1529,1570 |
| https://github.com/shuji-bonji/houki-egov-mcp | `1ccd01051b6a5f1113d39d69996b776a3ad7f317` | https://raw.githubusercontent.com/shuji-bonji/houki-egov-mcp/1ccd01051b6a5f1113d39d69996b776a3ad7f317/src/tools/definitions.ts#line=34,65 |
| https://github.com/Laki-private/hourei-mcp | `8bb61abe6107773791db850c2b570b413068a219` | https://raw.githubusercontent.com/Laki-private/hourei-mcp/8bb61abe6107773791db850c2b570b413068a219/src/index.ts#line=150,189 |
| https://github.com/kandotrun/hourei | `3cd6c82bb8f588f88a2febd43d47e50bc86c8096` | https://raw.githubusercontent.com/kandotrun/hourei/3cd6c82bb8f588f88a2febd43d47e50bc86c8096/src/parser.ts#line=1268,1295 |
| https://github.com/michimani/jpn-laws-mcp-server | `050169fc0c5c75aabdcde080938942045a1b681c` | https://raw.githubusercontent.com/michimani/jpn-laws-mcp-server/050169fc0c5c75aabdcde080938942045a1b681c/src/mcp/tools/index.ts#line=81,100 |
| https://github.com/yabooung/jp-law-mcp | `2785f27b9feff16e00994e636d1fe2295b64499b` | https://raw.githubusercontent.com/yabooung/jp-law-mcp/2785f27b9feff16e00994e636d1fe2295b64499b/src/tools/search.ts#line=45,60 |
| https://github.com/ryoooo/e-gov-law-mcp | `955e7fd8f7f970395480c1c8fe7797683bcf7fcb` | https://raw.githubusercontent.com/ryoooo/e-gov-law-mcp/955e7fd8f7f970395480c1c8fe7797683bcf7fcb/src/mcp_server.py#line=956,997 |
| https://github.com/kannkyo/e-gov-law-mcp | `79762a1602d347b92ec3b43e3ef0a888cc88beb0` | https://raw.githubusercontent.com/kannkyo/e-gov-law-mcp/79762a1602d347b92ec3b43e3ef0a888cc88beb0/src/tools/getLawData.ts#line=5,26 |
| https://github.com/hrko9gis/e-gov-laws-mcp | `ad0ace66327c6a01e559a8ac7334852589e00ef9` | https://raw.githubusercontent.com/hrko9gis/e-gov-laws-mcp/ad0ace66327c6a01e559a8ac7334852589e00ef9/e-gov-laws-mcp.py#line=308,332 |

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

<a name="data-service-properties-v0.1.0-sha256-af44f6f324436e87ae1702e341d0330474ac46321e012ed75020e22a5a920efd"></a>
## Data-service properties

What the data service does, as read from its documents and responses.
The server relies on these and cannot change them. Each may change, so
each is dated, and a requirement that relies on one says so.

- Point-in-time data starts on 1 April 2017. The earliest version of
  借地借家法, in force on that day, is recorded with its own enforcement
  date, 2013-01-01, and the next with 2017-06-02 (read on 2026-12-22).
- The OpenAPI document, version 2.1.139, captured 2026-05-11, warns that a large full text
  may cause an error and, if one occurs, advises calling the API other
  than through its Swagger UI page, such as by its URL directly.
- `elm` fetches one part alone: `MainProvision-Article_622_2` returns
  民法 第六百二十二条の二, and `MainProvision-Chapter_3` returns
  借地借家法 第三章. In a law divided into parts (編), a chapter needs
  its full path, because `MainProvision-Chapter_2` returns only the
  first matching chapter, 第一編 第二章 of 民法, while
  `Part_3-Chapter_2-Section_7` returns 第三編 第二章 第七節 (read on
  2026-12-17).
- A keyword search result carries `total_count`, `sentence_count`,
  `next_offset` and `items`, and no snapshot identifier. The last page
  carries no `next_offset`: `limit=1000` returns all 38 passages without
  it (read on 2026-12-22). Its
  documentation, version 2.1.139, captured 2026-05-11, does not say whether the pages of a
  search come from one snapshot, so results that shift between two
  calls may make a continued search miss or repeat a passage.
- In a keyword search, `limit` caps the sum of matched passages in a
  response (default 100, at most 1000), `sentences_limit` caps the
  passages in the `sentences` of each element of `items`, and
  `sentence_text_size` caps each passage's text, highlight tags included
  (default 100) (OpenAPI document, version 2.1.139, captured 2026-05-11).
  Each element of `items` is one law (read on 2026-12-22). With the default size a
  passage of 民法 for 敷金 ends mid-sentence. With
  `sentence_text_size=100000` the same passage is the whole sentence,
  132 code points, of which 13 are its `<span>` highlight tags (read on
  2026-12-22).
- In a keyword search, `offset` and `total_count` count matched
  passages, so the passages of one law may be split across responses:
  for 敷金 in acts, `limit=10` returns ten passages whose last five
  equal those of `limit=5` with `offset=5`, the passages of 民法 spanning
  both responses, and `limit=1000` returns all 38 passages, in 17 laws,
  with `total_count` 38 (read on 2026-12-22).
- A matched passage's `position` names only the block that holds it,
  not the article: the search for 敷金 in acts gives `toc`,
  `mainprovisiontoc`, `mainprovision`, `caption`, `supplprovision` and
  `relatedarticlenum` (read on 2026-12-22).

## Requirements

<a name="small-footprint-v0.1.0-sha256-672a3864d936461d554d48971fea72bba5f8d3f6501f5d8fc1eb606390c627fc"></a>
### §small-footprint

Serves `docs/intent.md#small-footprint-before-reading-v0.1.0-sha256-4c1031d67013fc1234076df0ab5f37c3797763b20ef0a5d533ac20a529af380e`.

**EARS**: The server shall have a fixed overhead, as defined in
`docs/spec.md#text-cost-v0.1.1-sha256-8f59657d9baa6d312489dc67198130b5a3bac58c05629144ef7fa9ea4804c2a4`, smaller than the
fixed overhead of every server in
`docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056`.

**GWT**:
- Given every server of the comparison set started at its listed commit
- When the fixed overhead of each server and of this server is measured
- Then this server's fixed overhead is smaller than each of the others

<a name="search-for-laws-v0.1.0-sha256-478926b6e4307d4786fc3a0dff5169a5e2863d6047feb90811b61797d1dc3bfd"></a>
### §search-for-laws

Serves `docs/intent.md#find-a-law-v0.1.0-sha256-6723f194b0bdddabde6fe745afd0447fb05047e00fe2a7b7dde4604259532b3b`.

**EARS**: When the
assistant asks for a search for laws with a title or
part of one, a law number, a kind of law, a subject category, a
promulgation date range or a date for the laws in force, the server
shall pass these to the data service's search for laws and return, in
pages, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
and as items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`,
every law the data service gives for that search, in its order, with
none missing or repeated.

**GWT**:
- Given the title part 借地 and the kind of law Act
- When the search is read to its end with the minimum page size
- Then the laws returned are the laws the data service gives for that
  search, in its order, with none missing or repeated

<a name="keyword-search-v0.1.0-sha256-d151797b609a5a5518bbf23f9292c5052b6740594736e98397f3a5a7b07dd61a"></a>
### §keyword-search

Serves `docs/intent.md#find-where-laws-mention-something-v0.1.0-sha256-ff81e7c91f9d03e842889dca144e29878bf4952eae21f8e85647493cf8c5b2e9`.
Relies on `docs/spec.md#data-service-properties-v0.1.0-sha256-af44f6f324436e87ae1702e341d0330474ac46321e012ed75020e22a5a920efd`.

**EARS**: When the
assistant asks for a keyword search with words to
look for and, optionally, a kind of law, a law number, a subject
category, a promulgation date range or a date for the laws in force,
the server shall pass these to the data service's keyword search and
return, in pages, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
and as items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`,
every matched passage the data service gives for that search, in its
order, with none missing or repeated, each with its law, the block the
data service names for it, and the version and in-force statements of
that law, as defined in
`docs/spec.md#version-and-force-terms-v1.0.0-sha256-96d18faaf835589ca104310e63b2cfedbe4aa953d378efa23f521693b0adb93b`.

**GWT**:
- Given the words 敷金 and the kind of law Act
- When the search is read to its end with the minimum page size, and
  again with twenty times the minimum page size
- Then each reading returns every matched passage the data service
  gives for that search, in its order, with none missing or repeated,
  each with the block the data service names for it

<a name="list-versions-v0.1.0-sha256-ee87cf44ebf774a1c59df6c5eded817f1c8d69d8f41eea0bb4cfc7b87bcd51b1"></a>
### §list-versions

Serves `docs/intent.md#see-the-versions-of-a-law-v0.1.0-sha256-bd19c37e228a89afd921f704a3b3a4d2a35dcc8aab75e7ba080d6431c9ddec3d`.

**EARS**: When the
assistant asks for the versions of a law, the server
shall return, in pages, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
and as items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`,
every version the data service gives for that law, in its order, with
none missing or repeated, each with its enforcement date and its force
statement, as defined in
`docs/spec.md#version-and-force-terms-v1.0.0-sha256-96d18faaf835589ca104310e63b2cfedbe4aa953d378efa23f521693b0adb93b`.

**GWT**:
- Given 借地借家法
- When its versions are read to their end with the minimum page size
- Then every version the data service gives for that law is returned, in
  its order, with none missing or repeated, each with its enforcement
  date and its force statement

<a name="table-of-contents-alone-v0.1.0-sha256-ee286de23842a42bb810e35ee74a7b84727fb24149f1b73dbc0225bd8b3f71be"></a>
### §table-of-contents-alone

Serves `docs/intent.md#contents-first-then-one-part-v1.0.0-sha256-0c46c03f57f91a3e30487bdbdfa7e3a6b525e521297a585acc2d61308739de40`.
Also serves `docs/intent.md#look-at-the-table-of-contents-v0.1.0-sha256-8802d846bb996176b05e0ef14798d095d482ee27123875fea3ac8944ed90d6d4`.

**EARS**: When the
assistant asks for the table of contents of a law, the server shall
return the entries of the table of contents the data service gives for
it and no text of any article, preamble, supplementary provision
or appendix, as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`,
or, when the data service gives none, say so and return no law text.

**GWT**:
- Given each law of
  `docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056`
  that has a table of contents, with the data service's replies for each
  reading holding the same table of contents
- When the assistant asks for its table of contents
- Then the pages, read to their end, hold every entry of that table of
  contents and no text of any article, preamble, supplementary provision
  or appendix
- Given a law whose text from the data service has no table of
  contents element
- When the assistant asks for its table of contents
- Then the reply says that the data service gives none and holds no law
  text

<a name="one-part-alone-v0.1.0-sha256-0446c8a0b046cf37ab1c4538c0aec29e18751573d9849c12cfe5e0b68f7986d1"></a>
### §one-part-alone

Serves `docs/intent.md#contents-first-then-one-part-v1.0.0-sha256-0c46c03f57f91a3e30487bdbdfa7e3a6b525e521297a585acc2d61308739de40`.
Also serves `docs/intent.md#read-one-part-or-the-whole-law-v0.1.0-sha256-71a0d04bc25e89ab9fb9839bd4c70b70e33a982402c3c850bda2adca196829d6`.
Relies on `docs/spec.md#data-service-properties-v0.1.0-sha256-af44f6f324436e87ae1702e341d0330474ac46321e012ed75020e22a5a920efd`.

**EARS**: When the
assistant asks for one division, one article
(including an article with a branch number), one supplementary provision
or one appendix of a law, as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`,
the server shall ask the data service for that part alone with `elm`
and return, as items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`,
what the data service gives for it, and nothing else.

**GWT**:
- Given each law of
  `docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056`,
  and in it one part of each kind it has, including 民法 第六百二十二条の二
  and 民法 第三編 第二章 第七節, with the data service's replies for each
  reading holding the same text
- When the assistant asks for each such part
- Then the pages of each result set, read to their end, hold every item
  of the data service's reply for that part, in order, and nothing else

<a name="less-text-to-answer-v0.1.0-sha256-5f1f3943e5f6f39a096d3bf69be661d1bd1e58a68a2b3ef09e8efe5e46d6ba8e"></a>
### §less-text-to-answer

Serves `docs/intent.md#less-text-to-reach-the-answer-v0.1.0-sha256-1a3ae3a29229ce6b14f3095b9709f888f6d766ff71d9ffc62ee711336646a0ac`.

**EARS**: For each question of
`docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056`,
the lowest cost found for this server, as defined there and counted as
in `docs/spec.md#text-cost-v0.1.1-sha256-8f59657d9baa6d312489dc67198130b5a3bac58c05629144ef7fa9ea4804c2a4`,
shall be lower than the lowest cost found for every server of the set.

**GWT**:
- Given, for each server and question, the recorded call sequences and
  their measured costs
- When the lowest costs found are compared question by question
- Then this server's cost is lower than every other server's cost on
  every question, a server that cannot reach a part counting as higher
  than any finite cost

<a name="pages-within-page-size-v0.1.0-sha256-69c34a68d8100608518e5443d1a42b37de1746ec2f41ad3979441df4c7725d5a"></a>
### §pages-within-page-size

Serves `docs/intent.md#every-item-once-in-order-v1.0.0-sha256-01d3da6e398662179aa95f86b04c2b520775d88761ec8deef019a6b8a490e391`.

**EARS**: When a tool that returns items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`, is called with a
page size that is accepted, the server shall return a page whose
length does not exceed the page size, except that a page holding only
a single item that is not long, or only a single part of an item,
may exceed the page size by no more than its overhead, all as defined
in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`.

**GWT**:
- Given a search, a table of contents and the text of 民法
- When each is read to its end with the minimum page size, twice the minimum
  page size and twenty times the minimum page size
- Then no page's length exceeds the page size, except a page holding
  only a single item that is not long or only a single part of an
  item, whose length exceeds the page size by no more than its overhead

<a name="page-size-below-minimum-v0.1.0-sha256-fedf51f2d46ea6a10fec9780bfaecdc09c372db04e6fe00b302a9cddc4d53fa0"></a>
### §page-size-below-minimum

Serves `docs/intent.md#every-item-once-in-order-v1.0.0-sha256-01d3da6e398662179aa95f86b04c2b520775d88761ec8deef019a6b8a490e391`.

**EARS**: If a tool that returns items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`, is called with a page size
that is not accepted, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
then the server shall reply with an error that states the smallest
accepted page size and return no items.

**GWT**:
- Given every tool that returns items
- When each is called with a page size of zero, a negative page size, a page size
  that is not a whole number, and a size one below the minimum page size
- Then each reply is an error that states the smallest accepted page size
  and holds no items

<a name="default-page-size-v0.1.0-sha256-77bfa1a63db78b85bd767ae964cc7c992c732e9673b21830792de633421341f8"></a>
### §default-page-size

Serves `docs/intent.md#every-item-once-in-order-v1.0.0-sha256-01d3da6e398662179aa95f86b04c2b520775d88761ec8deef019a6b8a490e391`.

**EARS**: When a tool that returns items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`, is called without a page size,
the server shall use the default page size, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
and every such tool's description shall state it in the same words.

**GWT**:
- Given every tool that returns items
- When each is called without a page size for a result set longer than the
  default page size
- Then no page's length exceeds the default page size, except a page holding
  only a single item that is not long or only a single part of an
  item, whose length exceeds the default page size by no more than its
  overhead, and every description states the same default page size

<a name="continue-where-the-last-page-ended-v0.1.0-sha256-aab3ca3eae74f068a0bbcf4dab6c7b830757a627b478e64bd45fd1c6e940537b"></a>
### §continue-where-the-last-page-ended

Serves `docs/intent.md#every-item-once-in-order-v1.0.0-sha256-01d3da6e398662179aa95f86b04c2b520775d88761ec8deef019a6b8a490e391`.

**EARS**: When a tool
that returns items is called with the cursor its previous page
returned, the server shall return, in order and without a gap, items
taken from the data service's reply to the call made for that page,
starting at the cursor's position, and the last page shall carry no
cursor, all as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7` and
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`.

**GWT**:
- Given a keyword search, the table of contents of 民法 and the text of
  民法, each read to its end with twice the minimum page size
- When the items of all pages of each are joined in order
- Then the joined search list holds every passage the data service
  gives for that search, in its order, with none missing or repeated.
  Where the replies for the table of contents or the text all hold the
  same items, the joined list equals those items, with none missing,
  repeated or out of order. Only the last page of each lacks a cursor

<a name="marked-parts-of-a-long-item-v0.1.0-sha256-8db8a8022e3eb8fdf7200b0cc5d66db984e543ac1fef74e6a0e0bf81e2ff8f2f"></a>
### §marked-parts-of-a-long-item

Serves `docs/intent.md#every-item-once-in-order-v1.0.0-sha256-01d3da6e398662179aa95f86b04c2b520775d88761ec8deef019a6b8a490e391`.

**EARS**: If a single item, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`, is long, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
then the server shall return it in parts, each one page of its own
and no longer than the page size, each ending at the last boundary of
a paragraph, numbered clause, sub-clause or table row that keeps the
part within the page size, or at a code point boundary when no such
boundary does, each part marked with the
item it belongs to and the range of that item's code points it holds,
and shall continue through the remaining parts with a cursor like
any other page. A call whose cursor starts inside an item shall
return the rest of that item first, as a marked part on a page of its
own, split the same way only when the rest is longer than that call's
page size. An item read from its start that is not long shall not be
split: when the space left in a page
is too small for it, it starts the next page, alone if need be.

**GWT**:
- Given 別表第一 of 出入国管理及び難民認定法 and a page size smaller
  than it, with the data service's replies for that reading holding the
  same text
- When it is read to its end
- Then every part names 別表第一 and its code point range, no part is longer
  than the page size, no page exceeds the page size by more than
  its overhead, and the parts joined in order equal the full appendix
  text
- Given 別表第一 read with the minimum page size up to its first part, and
  its cursor opened with a page size larger than the whole appendix, with the data service's replies for that reading holding the same
  text
- When that cursor is read
- Then the reply holds the rest of 別表第一 as one marked part, and the
  two parts joined in order equal the full appendix text
- Given 民法 read with a page size larger than any of its articles
  but smaller than the longest article plus the overhead of a page
- When it is read to its end
- Then no article is split into parts

<a name="whole-law-nothing-left-out-v0.1.0-sha256-d714e9034ad6e658ec92bfc1d8318939b2dd054b596d543cd57c7cf99ea6b005"></a>
### §whole-law-nothing-left-out

Serves `docs/intent.md#whole-law-with-nothing-left-out-v1.0.0-sha256-c0c7bb6c253012e8366b0dfcfd960b2c44aa5e26c46be177de44e95355c5407e`.
Also serves `docs/intent.md#read-one-part-or-the-whole-law-v0.1.0-sha256-71a0d04bc25e89ab9fb9839bd4c70b70e33a982402c3c850bda2adca196829d6`.
Relies on `docs/spec.md#data-service-properties-v0.1.0-sha256-af44f6f324436e87ae1702e341d0330474ac46321e012ed75020e22a5a920efd`.

**EARS**: When the data service's replies for a result set, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
hold the same text and a whole law
is read page by page in it, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
to its end, the server shall return, among the items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`,
of its pages, every text node of the law's full text in those replies,
including the table of contents, preamble, supplementary provisions of
amending laws and every appendix, as named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`,
each exactly once, and, for every figure, whether an appended figure or
one inside an article or table, its title, its file reference and how to
obtain the file.

**GWT**:
- Given each law of
  `docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056` and its
  full text from the data service with amending supplementary provisions
  included, with the data service's replies for that reading holding the
  same text
- When the law is read to its end through this server
- Then every text node of the full text appears exactly once among the
  items of the pages, and every figure, appended or inside an article
  or table, appears with its title, file reference and how to obtain
  the file

<a name="no-reply-cut-off-v0.1.0-sha256-65ee402136bbbe241fcf6634af685d29a3bbaea72f98ffbc9e3a0eb2e76554e7"></a>
### §no-reply-cut-off

Serves `docs/intent.md#no-reply-cut-off-v0.1.0-sha256-34a3533abf5dfe3e5bdb42d67925dc47ed21b8dd6191f67ff26a22f1f03f5f33`.

**EARS**: The server shall not shorten, summarize or truncate any reply,
and shall return every result set longer than the page size of its
call in pages linked by cursors, each page as `docs/spec.md#pages-within-page-size-v0.1.0-sha256-69c34a68d8100608518e5443d1a42b37de1746ec2f41ad3979441df4c7725d5a`
requires, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`.

**GWT**:
- Given every tool of the server and, for each, an input whose full
  result set exceeds the default page size
- When each tool is called
- Then its first reply either holds the complete result set or carries a
  cursor, and reading on returns the complete result set

<a name="failure-said-v0.1.0-sha256-5f12d917afee511aef8d104af0fb66dee293cebd3da041bd20b56c4a8d9aa6af"></a>
### §failure-said

Serves `docs/intent.md#no-reply-cut-off-v0.1.0-sha256-34a3533abf5dfe3e5bdb42d67925dc47ed21b8dd6191f67ff26a22f1f03f5f33`.

**EARS**: If the data service fails or returns an error while the server
prepares a reply, then the server shall say that the request failed,
pass on the error code and message the data service gives, as it gives
them, and shall not present partial text as a complete reply.

**GWT**:
- Given a data service that returns an error for one request
- When the server needs that request for a reply
- Then the reply is marked as an error, carries the data service's error
  code and message, and holds no law text presented as complete

<a name="continue-in-a-later-conversation-v0.1.0-sha256-30e617cc9c3f6416b0c30984e40d3e6b49eeeed973985a6fd78285daeb4bd5c0"></a>
### §continue-in-a-later-conversation

Serves `docs/intent.md#continue-in-a-later-conversation-v1.0.0-sha256-86edffe38ad374b50b61a1e34b9cd6def852bba1896251206c4b606d173ea718`.

**EARS**: When the assistant opens a cursor, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
that the server returned earlier, even after the server has restarted
and in a new conversation, the server shall return items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`, starting at the position the cursor
holds, with what the data service gives from that position on, in a
page of that call's page size.

**GWT**:
- Given a cursor in the middle of 民法 returned by the server
- When the server is restarted and the cursor is opened in a new
  connection, once without a page size and once with twice the minimum
  page size
- Then each reply starts at the position the cursor holds, its law text
  equals the law text the data service gives from that position, and
  each page keeps to its own call's page size as
  `docs/spec.md#pages-within-page-size-v0.1.0-sha256-69c34a68d8100608518e5443d1a42b37de1746ec2f41ad3979441df4c7725d5a` requires

<a name="version-and-force-in-every-reply-v0.1.0-sha256-21572393a2198fd25d4ca17fb54e74c13b688c8c98fc357c0cb1b407de368104"></a>
### §version-and-force-in-every-reply

Serves `docs/intent.md#version-and-force-stated-v0.1.0-sha256-32a1b270b8fc4a4d353880a5eaa06cfad193beed3eef4207ef68bc8e9618bcfb`.

**EARS**: The server shall state, in every reply that carries law text,
as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
and for each law whose text it carries, the law title and law number, as
named in
`docs/spec.md#law-structure-terms-v0.1.0-sha256-8446931ff69e5e736ec1a30665a088add971263ba0c456e1d5970e6bf0a8f8f2`,
the version and its enforcement date, the day of reading, and its force
statement, as defined in
`docs/spec.md#version-and-force-terms-v1.0.0-sha256-96d18faaf835589ca104310e63b2cfedbe4aa953d378efa23f521693b0adb93b`.

**GWT**:
- Given replies of every kind that carry law text, including every
  page of a long result set and replies carrying text of two laws
- When each reply is read
- Then each names, for each law whose text it carries, that law's title,
  number, version, enforcement date, day of reading and force statement

<a name="default-version-v0.1.0-sha256-00aa92bf4885478ae00cca15dc99e60b5f661a872158eb52d9cea52be11bb770"></a>
### §default-version

Answers the intent's open question on which version is read by default.

**EARS**: Where the assistant names neither a date nor a version, the
server shall ask the data service for the law with no `asof` and no
version, where the assistant names a date only, it shall pass that date
to the data service as `asof`, and where the assistant names a version,
it shall ask for that version by its law revision ID. In each case the
server shall return the version the data service returns, with its
force statement, as defined in
`docs/spec.md#version-and-force-terms-v1.0.0-sha256-96d18faaf835589ca104310e63b2cfedbe4aa953d378efa23f521693b0adb93b`.

**GWT**:
- Given 民法, a past date on or after 1 April 2017, a version not yet in
  force, and a law repealed before the day of reading
- When the assistant reads 民法 with no version, with the date and with
  that version, and reads the repealed law with no version
- Then each reply carries the version the data service returns for the
  same request, with the force statement the data service gives for it

<a name="one-way-to-continue-v0.1.0-sha256-397681972826e0f90d5fe20ada5a997878dce895873e9a3e9d6413d324256797"></a>
### §one-way-to-continue

Serves `docs/intent.md#one-way-to-continue-v0.1.1-sha256-35927ce16a24f347fea10b7b137ae360a4139777ad8bba32f1e6c6369985550f`.

**EARS**: The server shall give every tool that returns items, as defined
in `docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`, the same page size input and
the same cursor input under the same names, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
return the cursor
under the same field name, and describe them in the same words in every
tool description.

**GWT**:
- Given the tool list of the server
- When the input schemas, output schemas and descriptions of the tools
  that return items are compared
- Then the page size and cursor inputs, the cursor field and
  their descriptions are identical across those tools

<a name="works-behind-gateways-v1.0.0-sha256-80608cc9a26a881b2d5907d254b0c449019a99167c9db1cf4867c0d3a1271ad9"></a>
### §works-behind-gateways

Serves `docs/intent.md#works-behind-gateways-v0.1.0-sha256-628b27355f25c95a74eac613c5f270199e7eb355ca7f825e5e43ff3cbdc90dd6`.

**EARS**: When the same build and configuration of the server is reached
through IBM ContextForge or agentgateway, each at a release
recorded in this repository before testing begins, the server shall
return, for every call of the recorded call sequence, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
the same result as over a direct connection, compared as the scenario
below says.

**GWT**:
- Given one build and configuration of the server, and the recorded
  call sequence
- When the sequence is run directly and through each of the two gateways
- Then every result through a gateway equals the direct result, tool
  names compared after any renaming the gateway documents and applies on
  its own side, and leaving out `io.modelcontextprotocol/serverInfo` in
  the result's `_meta`, where a gateway may name itself

<a name="protocol-revisions-v0.1.0-sha256-ac3bab7d422fdf3d57fc852a0a43553a81665de3de6bc0191e86ff13e961466e"></a>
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

<a name="no-legal-advice-v0.1.0-sha256-0ab3258400d8096b617e64d54d41bcb8963dce34289b35df58ce4ff6a8d814b6"></a>
### §no-legal-advice

Serves `docs/intent.md#no-legal-advice-v0.1.0-sha256-187efa75f96bdbcefa00168d83ed91dcb1e694c064ca84d5c8d5395fab2894a7`.

**EARS**: The server shall return in its tool replies, whatever their
input, only law text from
the data service, facts the data service records about it, the day of
reading and force statements, as defined in
`docs/spec.md#version-and-force-terms-v1.0.0-sha256-96d18faaf835589ca104310e63b2cfedbe4aa953d378efa23f521693b0adb93b`,
cursors and reading notices, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
the source line and the statement that the text was divided and
reformatted, shall offer no input whose stated purpose is a description
of a reader's situation, and shall state in its instructions that it
hands over law text and does not judge how a law applies.

**GWT**:
- Given the tool list, the instructions, the
  replies to the recorded call sequence, as defined in
  `docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
  and a keyword search whose
  words describe a reader's situation
- When a reviewer reads them against this requirement
- Then no input's description asks for a reader's situation, the
  situation search returns only search results, no reply holds text the
  server composed about how a law applies, and the instructions state
  that the server hands over law text and does not judge how it applies

<a name="source-attribution-v0.1.0-sha256-6e7a13ba383d8d579be3ec730f2c4d0c05e19e8b1e39b91961677d328fbefc21"></a>
### §source-attribution

Serves the intent's constraint on public material and attribution, and
answers its open question on attribution by attributing in every case.

**EARS**: The server shall state the source line
出典：e-Gov法令検索（https://laws.e-gov.go.jp/） in every reply that
returns items, as defined in
`docs/spec.md#items-v1.0.0-sha256-db06f89487a9fdd4c5df573ea9d2e459fde72b07b3ed0b9c25d5eedaced454f7`,
and, in every reply that carries law text, as defined in
`docs/spec.md#pages-and-cursors-v2.1.0-sha256-0afeda0e61d3e520289df5a8ffe83be0494669445aca4eae11a1875998d8d960`,
that dogear-lex-mcp divided and reformatted the text.

**GWT**:
- Given replies of every kind that return items, among them a search for
  laws and a list of versions
- When each reply is read
- Then each holds that source line, and each that carries law text also
  holds the statement that the text was divided and reformatted by
  dogear-lex-mcp

<a name="gentle-on-the-data-service-v0.1.0-sha256-b2b7b1e6ee58731e3fac4c2ac626302722a516d92fe2802489d6a785c2bfc118"></a>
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

<a name="read-only-tools-v0.1.0-sha256-5c2dac3767844808cb8a51d8f5426c221ddcfd5c22795011c91ab51798f220ea"></a>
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

- Stateless: a cursor is an opaque string
  that encodes the tool, the position and what the call asked for. In
  the text or table of contents of a law, that is the law, the part of
  it and the version. In a search, it is the query.
  The server continues a search with the data service's own `offset`,
  passing on what it gives. The server stores nothing between
  calls, so a restart loses no place. This follows the MCP 2026-07-28
  tool guidance that cross-call state is a server-minted handle passed as
  an ordinary tool argument, because MCP pagination covers list
  operations and not tool calls.
- Few tools, to keep the fixed overhead small: search laws, keyword
  search, table of contents, read (a whole law or one part, with page size,
  cursor and version inputs), and list versions.
- Law text is parsed from the data service's XML, because the OpenAPI
  document marks its JSON output as a trial that may change.
- Amending supplementary provisions are always requested, so
  `omit_amendment_suppl_provision` is never set to true.
- Results use structured content with an output schema, plus the same
  JSON as text, as the MCP tools page recommends.
- Every keyword search to the data service sets
  `sentence_text_size=100000` and leaves `sentences_limit` unset, so
  that no matched passage is cut at the default size and none is
  dropped.

## Checks the ontology leaves to this spec

`ontology/out-of-graph-checks.tsv` lists the checks that the project's
ontology graph cannot hold, one row per check, named in its `source`
column after the axioms of `ontology/decision-axioms.tsv`. They run as
follows:

- Row I02, whether a reply gives legal advice:
  `docs/spec.md#no-legal-advice-v0.1.0-sha256-0ab3258400d8096b617e64d54d41bcb8963dce34289b35df58ce4ff6a8d814b6`.
- The two rows I03-I04, that each reply states version and force for
  each law whose text it carries, and that the statement comes from the
  reply carrying the text and is about that same law:
  `docs/spec.md#version-and-force-in-every-reply-v0.1.0-sha256-21572393a2198fd25d4ca17fb54e74c13b688c8c98fc357c0cb1b407de368104`.
- Row I05, no reply cut off: `docs/spec.md#no-reply-cut-off-v0.1.0-sha256-65ee402136bbbe241fcf6634af685d29a3bbaea72f98ffbc9e3a0eb2e76554e7` and
  `docs/spec.md#marked-parts-of-a-long-item-v0.1.0-sha256-8db8a8022e3eb8fdf7200b0cc5d66db984e543ac1fef74e6a0e0bf81e2ff8f2f`.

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
- IBM ContextForge documents acceptance of MCP revision 2026-07-28 in
  its configuration page, and agentgateway documents that it supports that
  revision by default beside older ones. Kong's AI MCP Proxy lists 2025-06-18 and
  2025-11-25 for upstream servers, and Azure API Management requires
  2025-06-18 or later. This is why `docs/spec.md#protocol-revisions-v0.1.0-sha256-ac3bab7d422fdf3d57fc852a0a43553a81665de3de6bc0191e86ff13e961466e` keeps 2025-11-25.
- Whether a personal server over a public government API counts as an
  API it may "legitimately proxy" under the connector directory's review
  criteria is not settled by the sources.
- Statements about outside systems are dated.
