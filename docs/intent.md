# Intent: dogear-lex-mcp

## Story

A foreigner living in Japan keeps running into the law: extending a
period of stay, signing or ending a lease, finding the rules on what a
landlord may and may not ask. The rules are in Japanese statutes long
enough that few people read them end to end. Asking an AI assistant to
find the relevant text should help, but today the assistant usually
either receives a whole law at once and runs out of room, or receives a
truncated or summarized version and silently misses the article that
mattered.

Like folding the corner of a page, the reader wants to open the law at
the rule they need, read on from there, and come back to the same place
later.

## Problem

- One way AI assistants reach Japanese law is through servers that speak
  the Model Context Protocol (MCP). Each such server usually takes a
  share of the assistant's limited working memory before any law is
  read.
- Ten public servers were reviewed in December 2026
  (`docs/spec.md#comparison-set-v0.2.0-sha256-ca8d6abca55d51b5d9d7f825d81f8b09b8c5ccbd3a98664d0f7030b296aa2056`),
  and none yet lets every long reply, whether search results or a law,
  be read in pages.
- The result for the reader: wasted effort, replies built on a partial
  text, and no way to tell what was left out.

## Proposed outcome

An open-source server that lets an AI assistant read Japanese law the
way a careful person reads a long book:

- Take up little of the assistant's working memory before any law is
  read.
- Look at the table of contents first, then open only the chapter or
  article needed.
- Read any long reply, whether search results or a law, one page at a
  time with a page size the assistant chooses, and continue exactly where
  the last page ended, with nothing skipped of what the Japanese
  government's law data service gives for it and no article cut in half. The
  one exception is a single item, such as one article, longer than the
  page size: it arrives in parts that are marked as such and continue
  the same way, never silently shortened.
- Continue the same way for every kind of long reply, so the assistant
  learns one habit for all of them.
- Continue a long reply later, even in another conversation, from where
  its last page ended, without starting over.
- Say with every page of law text which version of the law it is and
  whether that version is in force on the day of reading. The server
  does not say which version governs a reader's own case: an older
  version can still apply in some cases, and judging that is legal
  advice, which is out of scope.
- Run behind the shared gateways that organizations put in front of such
  servers, without special handling.

## Users

- Foreigners and other non-specialists in Japan who ask an AI assistant
  about laws that affect their daily life, such as immigration and house
  leasing.
- AI assistants that read Japanese law on behalf of such readers. They
  are the ones that call the server, so every use case is written from
  their side.
- Developers who build assistants and agents on top of Japanese law.
- Operators who place such servers behind a shared gateway.

<a name="external-services-the-server-relies-on-v0.1.0-sha256-8ef45580ebd0f1566f6f3ef0a12285efb61e3f2bbf4842f967a8405f55f65631"></a>
## External services the server relies on

- The data service decides what is selected and what it
  holds: which laws and which passages match what the reader asks for,
  which versions of a law are recorded, and the text of each version.
  The data service may change any of these at any time, and the server
  cannot choose them. It can only ask the data service for what the
  reader chose and pass on what comes back. A reading in pages during
  such a change may miss or repeat items, as reading the data service
  directly would.

## Use cases

In every case the actor is the AI assistant, acting for a reader. What
is selected, and what it holds, is decided by the data service
(`docs/intent.md#external-services-the-server-relies-on-v0.1.0-sha256-8ef45580ebd0f1566f6f3ef0a12285efb61e3f2bbf4842f967a8405f55f65631`).
The server decides only how what comes back is cut into pages and how
reading continues. In every case the assistant may also give a page
size, or where to continue, and gets back the items in pages.

<a name="find-a-law-v0.1.0-sha256-6723f194b0bdddabde6fe745afd0447fb05047e00fe2a7b7dde4604259532b3b"></a>
### Find a law

- When: a reader asks about a law by name, by number or by kind, and
  the assistant does not yet know which law it is.
- Goal: know which laws fit, and pick one to open.
- Gives, to choose: a title or part of one, a law number, or other
  conditions such as the kind of law or when it was promulgated.
- Gets back: the laws that fit.
- The data service decides: which laws fit, and in what order.

<a name="find-where-laws-mention-something-v0.1.0-sha256-ff81e7c91f9d03e842889dca144e29878bf4952eae21f8e85647493cf8c5b2e9"></a>
### Find where laws mention something

- When: a reader asks where the law says something, and nobody knows
  which law or article holds it.
- Goal: reach every passage that mentions it.
- Gives, to choose: the words to look for, and optionally which laws to
  look in, such as a kind of law or the laws in force on a given day.
- Gets back: the passages found, each naming its law and the part of
  it that the data service names, with the version of the law it comes
  from and whether that version is in force.
- The data service decides: which passages match, and in what order.

<a name="see-the-versions-of-a-law-v0.1.0-sha256-bd19c37e228a89afd921f704a3b3a4d2a35dcc8aab75e7ba080d6431c9ddec3d"></a>
### See the versions of a law

- When: a reader needs to know whether a law has changed, or wants it
  as it stood on another day.
- Goal: see the recorded versions and pick one.
- Gives, to choose: the law.
- Gets back: its versions, each with the day it takes or took effect and
  whether it is in force on the day of reading.
- The data service decides: which versions are recorded, and their
  dates.

<a name="look-at-the-table-of-contents-v0.1.0-sha256-8802d846bb996176b05e0ef14798d095d482ee27123875fea3ac8944ed90d6d4"></a>
### Look at the table of contents

- When: the assistant has picked a law and needs to know where in it to
  look.
- Goal: see how the law is laid out, without its text.
- Gives, to choose: the law, and optionally a version or a day.
- Gets back: the entries of its table of contents, or that the data
  service gives none.
- The data service decides: what the law holds.

<a name="read-one-part-or-the-whole-law-v0.1.0-sha256-71a0d04bc25e89ab9fb9839bd4c70b70e33a982402c3c850bda2adca196829d6"></a>
### Read one part, or the whole law

- When: the assistant knows which chapter or article it needs, or needs
  the whole law.
- Goal: read that part, all of it and nothing outside it.
- Gives, to choose: the law, the part to read, named as the data
  service names it, or the whole law, and optionally a version or a
  day.
- Gets back: the text of that part, with which version it is and
  whether that version is in force.
- The data service decides: the text of each version.

## Success criteria

<a name="comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0"></a>
### Comparison set fixed first

A comparison set is chosen before testing begins and kept with the
project: the ten servers from the December 2026 review, a set of
immigration and house-leasing laws, and questions that ask where those
laws state something, worded about the text and not about any person's
situation (for example, where the immigration law lists the statuses
of residence), each recorded with the part or parts of the law that
state it.

<a name="small-footprint-before-reading-v0.1.0-sha256-4c1031d67013fc1234076df0ab5f37c3797763b20ef0a5d533ac20a529af380e"></a>
### Small footprint before reading

Before any law is read, the server takes up less of the assistant's
working memory than any server in the comparison set
(`docs/intent.md#comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0`).

<a name="contents-first-then-one-part-v1.0.0-sha256-0c46c03f57f91a3e30487bdbdfa7e3a6b525e521297a585acc2d61308739de40"></a>
### Contents first, then one part

For every law in the comparison set
(`docs/intent.md#comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0`), the assistant
can see its table of contents alone, when the data service gives one,
without the text of the law, then open any one part listed there, or any single article, without
receiving the rest of the law.

<a name="less-text-to-reach-the-answer-v0.1.0-sha256-1a3ae3a29229ce6b14f3095b9709f888f6d766ff71d9ffc62ee711336646a0ac"></a>
### Less text to reach the answer

For each question in the comparison set
(`docs/intent.md#comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0`), reaching the
part or parts of the law that state it costs the assistant less text
than with any server in the set.

<a name="every-item-once-in-order-v1.0.0-sha256-01d3da6e398662179aa95f86b04c2b520775d88761ec8deef019a6b8a490e391"></a>
### Every item once, in order

An item is one search result, one entry of a table of contents, or one
self-contained part of a law's text, such as an article. An item split
into marked parts still counts once. Every reply that returns items,
whether search results, a table of contents or a law, can be read one
page at a time with a page size the assistant chooses and continued,
returning every item that the data service gives for that reply
(`docs/intent.md#external-services-the-server-relies-on-v0.1.0-sha256-8ef45580ebd0f1566f6f3ef0a12285efb61e3f2bbf4842f967a8405f55f65631`)
exactly once, in order. No item is split across pages
unless it alone is longer than the page size, and then its parts are
marked and continue.

<a name="whole-law-with-nothing-left-out-v1.0.0-sha256-c0c7bb6c253012e8366b0dfcfd960b2c44aa5e26c46be177de44e95355c5407e"></a>
### Whole law with nothing left out

Reading a whole law page by page returns all of the text that the
data service gives for it
(`docs/intent.md#external-services-the-server-relies-on-v0.1.0-sha256-8ef45580ebd0f1566f6f3ef0a12285efb61e3f2bbf4842f967a8405f55f65631`),
with nothing left out, tables, forms and figures included.

<a name="no-reply-cut-off-v0.1.0-sha256-34a3533abf5dfe3e5bdb42d67925dc47ed21b8dd6191f67ff26a22f1f03f5f33"></a>
### No reply cut off

No reply of any kind is cut off without a way to read the rest.

<a name="continue-in-a-later-conversation-v1.0.0-sha256-86edffe38ad374b50b61a1e34b9cd6def852bba1896251206c4b606d173ea718"></a>
### Continue in a later conversation

A reading stopped in one conversation can be continued in a later
conversation from where its last page ended, with what the data
service gives from there
(`docs/intent.md#external-services-the-server-relies-on-v0.1.0-sha256-8ef45580ebd0f1566f6f3ef0a12285efb61e3f2bbf4842f967a8405f55f65631`).

<a name="version-and-force-stated-v0.1.0-sha256-32a1b270b8fc4a4d353880a5eaa06cfad193beed3eef4207ef68bc8e9618bcfb"></a>
### Version and force stated

Every reply that carries law text says, for each law whose text it
carries, which version of that law it is and whether that version is
in force on the day of reading.

<a name="one-way-to-continue-v0.1.1-sha256-35927ce16a24f347fea10b7b137ae360a4139777ad8bba32f1e6c6369985550f"></a>
### One way to continue

Every kind of reply that returns items
(`docs/intent.md#every-item-once-in-order-v1.0.0-sha256-01d3da6e398662179aa95f86b04c2b520775d88761ec8deef019a6b8a490e391`) is continued in
the same way: an assistant that has continued one kind can continue any
other kind without instructions specific to that kind.

<a name="works-behind-gateways-v0.1.0-sha256-628b27355f25c95a74eac613c5f270199e7eb355ca7f825e5e43ff3cbdc90dd6"></a>
### Works behind gateways

The server works unchanged behind at least two gateways, named and
kept with the project before testing begins, and, reached through each
of them, behaves exactly as it does over a direct connection.

## Constraints

- Public material only: in the first release, law text comes only from
  the data service, under its published terms. It is the government's own law database, its terms allow free
  reuse, and anyone can check what the server returns against it. Where
  it differs from the Official Gazette, the Gazette prevails, as the
  service itself states. Every other source, test case and example comes
  from public sources.
- Released under the MIT license, with the attribution the data's terms
  require.
- Examples and test cases use immigration and house-leasing laws, chosen
  from public sources.
- The project looks and works like a maintained open-source project:
  documentation site, continuous checks, a short demonstration.

## Scope of the first release

- The first release covers Japanese law, in its original Japanese, from
  the data service.
- Laws of other countries and translation of laws into other languages
  are left for later releases, so that the first release can show the
  reading habits above work on one country's official data before more
  are added. The story is about being a foreigner facing an unfamiliar
  country's law, and Japan is its first case, so the project does not
  rule them out.

## Out of scope

<a name="no-legal-advice-v0.1.0-sha256-187efa75f96bdbcefa00168d83ed91dcb1e694c064ca84d5c8d5395fab2894a7"></a>
### No legal advice

Legal advice or judgment of any kind, such as deciding whether a given
contract or situation complies with a law, or which version of a law
governs a case. The server finds and hands over the text of the law,
with facts recorded about it such as its version and whether that
version is in force, and never judges how the law applies to a reader's
situation. Judging a reader's own situation needs a qualified
professional, and a wrong judgment can cost a reader their right to
stay or their home.

## Open questions

- Does the data service's attribution duty also apply to the text of the
  statutes themselves, which carry no copyright in Japan?
- Does the data service hand over a single chapter on its own, or must
  the whole law be fetched and divided? Are articles with branch numbers
  (such as Article 9-2) reachable the same way as plain ones?
- Would an open-source server built on government data qualify for the
  public directory of connectors for AI assistants?
- Which version of a law does the server read by default: the one in
  force today, one from a past date, or one promulgated but not yet in
  force? May the assistant choose another?
- How heavily may the data service be queried? Its documentation states
  no limit.
- Does a current assistant reading Japanese law through this server make
  recurring errors that a reading guide shipped with the server, such as
  a skill, could prevent? This is decided by test: first run the
  comparison-set questions without any guide and look for errors that
  recur; a guide is built only for a gap found, and otherwise none ships.
