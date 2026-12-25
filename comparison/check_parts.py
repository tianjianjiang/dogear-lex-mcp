"""Print each part listed in "Comparison set" of docs/spec.md as the data service returns it.

Usage: python3 comparison/check_parts.py «YYYY-MM-DD» > comparison/parts-«YYYY-MM-DD».txt
Exits 1 when a part cannot be read or its law is not in force on that day.
"""
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

SERVICE = "https://laws.e-gov.go.jp/api/2/law_data/"
PARTS = [
    ("昭和二十六年政令第三百十九号", "AppdxTable[1]", "別表第一"),
    ("昭和二十六年政令第三百十九号", "AppdxTable[2]", "別表第二"),
    ("昭和二十六年政令第三百十九号", "MainProvision-Article_2_2", "第二条の二"),
    ("昭和二十六年政令第三百十九号", "MainProvision-Article_21", "第二十一条"),
    ("昭和五十六年法務省令第五十四号", "MainProvision-Article_21", "第二十一条"),
    ("平成三年法律第九十号", "MainProvision-Article_28", "第二十八条"),
    ("平成三年法律第九十号", "MainProvision-Article_38", "第三十八条"),
    ("明治二十九年法律第八十九号", "MainProvision-Article_606", "第六百六条"),
    ("明治二十九年法律第八十九号", "MainProvision-Article_621", "第六百二十一条"),
    ("明治二十九年法律第八十九号", "MainProvision-Article_622_2", "第六百二十二条の二"),
]


def fetch(url):
    for attempt in range(3):
        time.sleep(1)
        try:
            with urllib.request.urlopen(url, timeout=60) as reply:
                return ET.fromstring(reply.read())
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt == 2:
                raise
            print(f"retry after {error}: {url}", file=sys.stderr)


def text_of(element):
    lines = (" ".join(piece.split()) for piece in element.itertext())
    return "\n".join(line for line in lines if line)


def main(day):
    problems = 0
    print(f"Day of the check: {day}")
    for law_number, elm, title in PARTS:
        query = urllib.parse.urlencode(
            {"elm": elm, "asof": day, "response_format": "xml", "law_full_text_format": "xml"}
        )
        url = f"{SERVICE}{urllib.parse.quote(law_number)}?{query}"
        try:
            reply = fetch(url)
        except urllib.error.HTTPError as error:
            problems += 1
            print(f"\n== {law_number} {title}")
            print(f"found: False\nrequest: {url}")
            print(f"HTTP {error.code}: {error.read().decode()}")
            continue
        text = reply.find("law_full_text")
        revision = reply.find("revision_info")
        found_title = next(
            (e for e in text.iter() if e.tag in ("ArticleTitle", "AppdxTableTitle")), None
        )
        found = found_title is not None and "".join(found_title.itertext()).split()[0] == title
        in_force = (
            revision.findtext("repeal_status") == "None"
            and revision.findtext("current_revision_status") in ("CurrentEnforced", "PreviousEnforced")
        )
        problems += not (found and in_force)
        print(f"\n== {revision.findtext('law_title')} {title}")
        print(f"found: {found}, in force on the day: {in_force}")
        print(f"request: {url}")
        for name in ("law_revision_id", "amendment_enforcement_date", "current_revision_status", "repeal_status"):
            print(f"{name}: {revision.findtext(name)}")
        print(text_of(text))
    print(f"\nparts: {len(PARTS)}, problems: {problems}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
