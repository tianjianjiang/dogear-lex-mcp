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
- Of ten public servers reviewed in December 2026, eight cannot hand
  over a long law in pieces, and none lets every large reply be read in
  pieces. Most either send the whole law, cut it off at a fixed length,
  or replace it with a summary.
- The two servers that do read in pieces still leave gaps: one cannot
  page through search results, and one may silently drop the articles
  that did not fit when a page is cut short and cannot continue some of
  its other long replies.
- The result for the reader: wasted effort, replies built on a partial
  text, and no way to tell what was left out.

## Proposed outcome

An open-source server that lets an AI assistant read Japanese law the
way a careful person reads a long book:

- Take up little of the assistant's working memory before any law is
  read.
- Look at the table of contents first, then open only the chapter or
  article needed.
- Read any long reply, whether search results or the text of a law, in
  pieces of a size the assistant chooses, and continue exactly where the
  last piece ended, with nothing skipped and no article cut in half. The
  one exception is a single item, such as one article, longer than the
  chosen size: it arrives in parts that are marked as such and continue
  the same way, never silently shortened.
- Continue the same way for every kind of long reply, so the assistant
  learns one habit for all of them.
- Return later, even in another conversation, to the same article or the
  same place in a long reply, without starting over.
- Say with every piece of law text which version of the law it is and
  whether that version is in force on the day of reading. The server
  does not say which version governs a reader's own case: an older
  version can still apply in some cases, and judging that is legal
  advice, which is out of scope.
- Come with short reading guides the assistant can follow, such as "read
  the table of contents before the articles".
- Run behind the shared gateways that organizations put in front of such
  servers, without special handling.

## Users

- Foreigners and other non-specialists in Japan who ask an AI assistant
  about laws that affect their daily life, such as immigration and house
  leasing.
- Developers who build assistants and agents on top of Japanese law.
- Operators who place such servers behind a shared gateway.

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

<a name="contents-first-then-one-part-v0.1.0-sha256-0c1c512e1b3891606f2afa6cdf26e4de81c0035b6f01c2b950aa47fb8066b95f"></a>
### Contents first, then one part

For every law in the comparison set
(`docs/intent.md#comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0`), the assistant
can see its table of contents alone, without the text of the law, then
open any one part listed there, or any single article, without
receiving the rest of the law.

<a name="less-text-to-reach-the-answer-v0.1.0-sha256-1a3ae3a29229ce6b14f3095b9709f888f6d766ff71d9ffc62ee711336646a0ac"></a>
### Less text to reach the answer

For each question in the comparison set
(`docs/intent.md#comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0`), reaching the
part or parts of the law that state it costs the assistant less text
than with any server in the set.

<a name="every-item-once-in-order-v0.1.0-sha256-d8db155c299b8e7c39e8ec2ada37bd5fc9f83999457b6965b780f5de7d8393d7"></a>
### Every item once, in order

An item is one search result, one entry of a table of contents, or one
self-contained part of a law's text, such as an article. An item split
into marked parts still counts once. Every reply that returns items,
whether search results, a table of contents or the text of a law, can
be read in pieces of a size the assistant chooses and continued,
returning every item exactly once, in order, as long as the law data it
draws on, including which version of each law is read and which laws a
search covers, does not change while it is being read. When it does,
the next piece says so instead of silently continuing with changed
text. No item is split across pieces unless it alone is longer than the
chosen size, and then its parts are marked and continue.

<a name="whole-law-with-nothing-left-out-v0.1.0-sha256-28e0d6f1f43599960f9c2d5c5522d9193a7d0aee671e59e0c8357887d44dab61"></a>
### Whole law with nothing left out

As long as the law data it draws on, including which version of each
law is read, does not change while it is being read, reading a whole
law piece by piece returns all of its text with nothing left out,
tables, forms and figures included.

<a name="no-reply-cut-off-v0.1.0-sha256-34a3533abf5dfe3e5bdb42d67925dc47ed21b8dd6191f67ff26a22f1f03f5f33"></a>
### No reply cut off

No reply of any kind is cut off without a way to read the rest.

<a name="return-to-the-same-place-later-v0.1.0-sha256-c6f3a9096eb2154c5691dcab2735de0e1b5dfe88a417ba2c3cc1b674875b28ef"></a>
### Return to the same place later

A place reached in one conversation can be opened again directly in a
later conversation, and gives the same text as long as the law data it
draws on, including which version of each law is read and which laws a
search covers, has not changed. When it has changed, the reply says so
instead of silently returning different text.

<a name="version-and-force-stated-v0.1.0-sha256-32a1b270b8fc4a4d353880a5eaa06cfad193beed3eef4207ef68bc8e9618bcfb"></a>
### Version and force stated

Every reply that carries law text says, for each law whose text it
carries, which version of that law it is and whether that version is
in force on the day of reading.

<a name="one-way-to-continue-v0.1.0-sha256-4b92f01a639c252640c402c136c2da73e0616316dfd8aedb882a7a82b8707dee"></a>
### One way to continue

Every kind of reply that returns items
(`docs/intent.md#every-item-once-in-order-v0.1.0-sha256-d8db155c299b8e7c39e8ec2ada37bd5fc9f83999457b6965b780f5de7d8393d7`) is continued in
the same way: an assistant that has continued one kind can continue any
other kind without instructions specific to that kind.

<a name="works-behind-gateways-v0.1.0-sha256-628b27355f25c95a74eac613c5f270199e7eb355ca7f825e5e43ff3cbdc90dd6"></a>
### Works behind gateways

The server works unchanged behind at least two gateways, named and
kept with the project before testing begins, and, reached through each
of them, behaves exactly as it does over a direct connection.

<a name="reading-guide-helps-v0.1.0-sha256-58954e0b5886aac23f79ab426bed0e18c4e9fad3c07c01ebc975cfe847f7c555"></a>
### Reading guide helps

The server offers at least one reading guide, and on each question in
the comparison set (`docs/intent.md#comparison-set-fixed-first-v0.1.0-sha256-a2acb5b7af8a0070296bf2aaac8e1aa6dade0fcce7acce5fca6be1bc2f6157c0`),
an assistant that follows it reaches the part or parts of the law that
state it with no more text than the same assistant without it, and with
less text on at least one question.

## Constraints

- Public material only: in the first release, law text comes only from
  the official Japanese government law data service, under its published
  terms. It is the government's own law database, its terms allow free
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
  the Japanese government's public law data service.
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
