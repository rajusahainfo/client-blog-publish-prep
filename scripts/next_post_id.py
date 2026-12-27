#!/usr/bin/env python3
"""Read a complete master-document tab snapshot; fail on ambiguous or damaged IDs."""
import argparse
import json
import re
import sys
from pathlib import Path

ID_RE = re.compile(r"BLOG-([0-9]{3,})$")
LINE = re.compile(r"^(START POST|Post ID|END POST):\s*(.*)$")
TITLE_ID = re.compile(r"\bBLOG-[0-9]{3,}\b")


def is_template_slot(pid, text):
    # Exact public template with blank metadata and article body.
    lines = [line.strip() for line in text.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    allowed_seo = {"SEO title:"}
    expected = [
        f"START POST: {pid}", "Post and publishing details", f"Post ID: {pid}",
        "Client and website:", "WordPress post title:", "URL slug:", "Category:",
        "Status:", "Publish date and time:", "Rank Math SEO", "Focus keyword:",
    ]
    if lines[:len(expected)] != expected or len(lines) < 19 or lines[11] not in allowed_seo:
        return False
    if lines[12:18] != ["Meta description:", "Featured image and Facebook", "Featured image:",
                       "Image alt text:", "Facebook caption:", "Article Body"]:
        return False
    return lines[-1] == f"END POST: {pid}" and all(x == "" for x in lines[18:-1])


def next_id(snapshot, template_slots=()):
    if not isinstance(snapshot, dict) or set(snapshot) != {"tabs"} or not isinstance(snapshot["tabs"], list):
        raise ValueError("Snapshot must contain a tabs array")
    used = {}
    reserved = {}
    width = 3
    slots = set(template_slots)
    if any(not ID_RE.fullmatch(pid) for pid in slots) or len(slots) != len(template_slots):
        raise ValueError("Malformed or duplicate authorized template slot")
    available = {}
    found_slots = set()
    for i, tab in enumerate(snapshot["tabs"], 1):
        if not isinstance(tab, dict) or set(tab) != {"title", "text"} or not all(isinstance(v, str) for v in tab.values()):
            raise ValueError(f"Invalid tab record {i}")
        title, body = tab["title"], tab["text"]
        title_ids = TITLE_ID.findall(title)
        if len(title_ids) > 1:
            raise ValueError(f"Ambiguous ID in tab title {title!r}")
        if title in slots:
            found_slots.add(title)
            if is_template_slot(title, body):
                number = int(title[5:])
                if number in available or number in used or number in reserved:
                    raise ValueError(f"Duplicate template slot: {title}")
                available[number] = title
                width = max(width, len(title[5:]))
                continue
            # A previously filled slot can be a complete post, not a partial draft.
            required = ("Client and website", "WordPress post title", "URL slug", "Category",
                        "Focus keyword", "SEO title", "Meta description", "Featured image",
                        "Image alt text", "Facebook caption")
            content = re.search(r"^Article Body[ \t]*\r?\n([\s\S]*?)^END POST:", body, re.M)
            if (not all(re.search(r"^" + re.escape(label) + r":[ \t]*[^\s\r\n][^\r\n]*$", body, re.M)
                        for label in required)
                    or not content or content.group(1).strip() in ("", ".")):
                raise ValueError(f"Authorized template slot contains unexpected or partial content: {title}")
        current = None
        field_seen = False
        tab_ids = []
        for line in body.splitlines():
            line = line.strip()
            match = LINE.fullmatch(line)
            if not match:
                if re.match(r"^(?:START POST|END POST|Post ID)\b", line):
                    raise ValueError(f"Malformed marker in tab {title!r}: {line!r}")
                continue
            kind, value = match.groups()
            ident = ID_RE.fullmatch(value.strip())
            if not ident:
                raise ValueError(f"Malformed {kind} in tab {title!r}: {value!r}")
            pid = ident.group(0)
            number = int(ident.group(1))
            if number < 1:
                raise ValueError(f"ID must be at least BLOG-001: {pid}")
            width = max(width, len(ident.group(1)))
            if kind == "START POST":
                if current is not None or number in used or number in available:
                    raise ValueError(f"Nested or duplicate Post ID: {pid}")
                current = pid
                field_seen = False
            elif kind == "Post ID":
                if current != pid or field_seen:
                    raise ValueError(f"Missing, mismatched or repeated Post ID: {pid}")
                field_seen = True
            else:
                if current != pid or not field_seen:
                    raise ValueError(f"Mismatched or incomplete END POST: {pid}")
                used[number] = pid
                tab_ids.append(pid)
                current = None
                field_seen = False
        if current is not None:
            raise ValueError(f"Unclosed block: {current}")
        if title_ids:
            pid = title_ids[0]
            number = int(pid[5:])
            if number in reserved or number < 1:
                raise ValueError(f"Duplicate or invalid tab reservation: {pid}")
            reserved[number] = pid
            if tab_ids != [pid]:
                raise ValueError(f"ID-named tab has no matching single complete block: {title!r}")
    if any(number not in used or used[number] != pid for number, pid in reserved.items()):
        raise ValueError("Conflicting tab reservation")
    if slots - found_slots:
        raise ValueError("Expected authorized template tab missing: " + ", ".join(sorted(slots - found_slots)))
    largest = max(used, default=0)
    if available and min(available) <= largest:
        raise ValueError("Untouched template slot precedes a later used ID; clarify sequence")
    next_post = available[min(available)] if available else f"BLOG-{largest + 1:0{width}d}"
    return {"existing_ids": [used[n] for n in sorted(used)], "unused_authorized_template_slots": [available[n] for n in sorted(available)], "next_post_id": next_post, "mode": "fill_untouched_template_slot" if available else "append_new",
            "notice": "Read-only suggestion from supplied snapshot. Confirm all tabs were scanned and reread before writing."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot", type=Path)
    p.add_argument("--template-slot", action="append", default=[], help="Existing untouched template slot explicitly authorized by user")
    args = p.parse_args()
    try:
        print(json.dumps(next_id(json.loads(args.snapshot.read_text(encoding="utf-8")), args.template_slot), indent=2))
    except (ValueError, OSError) as exc:
        print(f"Sequence blocked: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
