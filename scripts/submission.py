#!/usr/bin/env python3
"""Render exact submission blocks and produce separate static QA. No publishing."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

FIELDS = (
    ("Post and publishing details", (
        ("Post ID", "post_id"), ("Client and website", "client_and_website"),
        ("WordPress post title", "wordpress_post_title"), ("URL slug", "url_slug"),
        ("Category", "category"), ("Status", "status"),
        ("Publish date and time", "publish_date_and_time"))),
    ("Rank Math SEO", (("Focus keyword", "focus_keyword"), ("SEO title", "seo_title"),
                       ("Meta description", "meta_description"))),
    ("Featured image and Facebook", (("Featured image", "featured_image"),
        ("Image alt text", "image_alt_text"), ("Facebook caption", "facebook_caption"))),
)
KEYS = {k for _, fs in FIELDS for _, k in fs} | {"article_body"}
MANUAL_FIELDS = {"status", "publish_date_and_time"}
ID = re.compile(r"BLOG-[0-9]{3,}$")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK = re.compile(r"\[([^\]\n]+)\]\((https?://[^\s)]+)\)")
MARKER = re.compile(r"^\s*(?:START POST|END POST|Post ID):", re.M)
PLACEHOLDER = re.compile(r"\[(?:website|client|category|post id|insert.*?|placeholder|image.*?|date.*?|url)\]", re.I)
WORDS = re.compile(r"\b[^\W_]+(?:['’-][^\W_]+)*\b", re.UNICODE)


def normalize(text):
    return " ".join(WORDS.findall(text.casefold()))


def visible(text):
    return LINK.sub(r"\1", text)


def hidden_character_candidates(text):
    """Identify candidates, not proof of a watermark; preserve legitimate Unicode."""
    findings = {}
    for index, char in enumerate(text):
        cp = ord(char)
        category = unicodedata.category(char)
        unusual = (
            (category in {"Cf", "Cc", "Co", "Cs", "Zl", "Zp"} and char not in "\n\r\t")
            or (category == "Zs" and char != " ")
            or cp in {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x3164, 0xFFA0}
            or 0xFE00 <= cp <= 0xFE0F
            or 0xE0100 <= cp <= 0xE01EF
        )
        if unusual:
            key = f"U+{cp:04X}"
            if key not in findings:
                findings[key] = {"codepoint": key, "name": unicodedata.name(char, "UNNAMED"),
                                 "count": 0, "first_offset": index}
            findings[key]["count"] += 1
    return list(findings.values())


def analyze(p, raw_findings=None):
    body = p["article_body"]
    keywords = [part.strip() for part in p["focus_keyword"].split(",")] if p["focus_keyword"].strip() else []
    kw = keywords[0] if keywords else ""
    keynorm = normalize(kw)
    plain = visible(body)
    wc = len(WORDS.findall(plain))
    exact = len(re.findall(r"(?<!\w)" + re.escape(kw) + r"(?!\w)", plain, re.I)) if kw else 0
    density = round(exact / wc * 100, 2) if wc else 0
    headings = re.findall(r"^#{2,4}\s+(.+)$", body, re.M)
    links = [url for _, url in LINK.findall(body)]
    website = re.search(r"https?://[^\s|]+", p["client_and_website"])
    base = website.group(0).rstrip("/") if website else ""
    host = urlparse(base).hostname or ""
    def family(h):
        return (h or "").lower().removeprefix("www.")
    internal = [u for u in links if host and family(urlparse(u).hostname) == family(host)]
    external = [u for u in links if family(urlparse(u).hostname) != family(host)]
    drive = urlparse(p["featured_image"])
    missing = [k for k in KEYS - MANUAL_FIELDS if not p[k].strip()]
    missing.sort()
    warnings = []
    hidden_findings = raw_findings if raw_findings is not None else {k: f for k, v in p.items() if (f := hidden_character_candidates(v))}
    if hidden_findings:
        warnings.append("Review unexpected invisible or unusual Unicode in the listed fields; candidates may be legitimate, not proof of a watermark.")
    if missing:
        warnings.append("Missing/blank values require review: " + ", ".join(missing))
    if not host:
        warnings.append("Client website missing or not an explicit HTTP(S) URL")
    if p["featured_image"] and (drive.scheme != "https" or drive.hostname != "drive.google.com"):
        warnings.append("Featured image is not a validated Google Drive file URL format")
    if p["featured_image"] and drive.hostname == "drive.google.com" and not (
        re.search(r"/file/d/[^/]+", drive.path) or re.search(r"(?:^|&)id=[^&]+", drive.query)
    ):
        warnings.append("Drive link does not identify a file")
    title = p["seo_title"]
    desc = p["meta_description"]
    slug = p["url_slug"]
    full_url = f"{base}/{slug}/" if base and slug else ""
    def has(text):
        return bool(kw and kw.casefold() in text.casefold())
    checks = {
        "no_hidden_unicode_candidates": not hidden_findings,
        "keyword_defined": bool(kw),
        "five_distinct_keywords": len(keywords) == 5 and len({k.casefold() for k in keywords}) == 5,
        "keyword_in_seo_title": has(title),
        "keyword_near_start_of_seo_title": bool(kw and has(title) and title.casefold().find(kw.casefold()) < len(title) / 2),
        "keyword_in_meta_description": has(desc),
        "keyword_in_url_slug": bool(keynorm and keynorm in normalize(slug.replace("-", " "))),
        "keyword_in_opening": has(next((x for x in plain.strip().split("\n\n") if x.strip() and not x.startswith("#")), "")),
        "keyword_in_body": exact > 0,
        "keyword_in_subheading": any(has(h) for h in headings),
        "density_near_one_percent_heuristic": 0.75 <= density <= 1.25,
        "full_url_length_guideline": (len(full_url) <= 75) if full_url else None,
        "external_link_present": bool(external),
        "internal_link_present": bool(internal),
        "image_alt_keyword": has(p["image_alt_text"]) if p["image_alt_text"] else None,
    }
    if not (50 <= len(title) <= 60):
        warnings.append("SEO title outside typical 50–60-character guideline; review rather than pad")
    if not (120 <= len(desc) <= 160):
        warnings.append("Meta description outside typical 120–160-character guideline; review accuracy")
    if not checks["density_near_one_percent_heuristic"]:
        warnings.append("Density differs from ~1%; prefer readability to keyword stuffing")
    if "—" in body or "—" in title or "—" in desc:
        warnings.append("Em dash found; replace per client writing preference")
    return {
        "post_id": p["post_id"], "review_required": True,
        "primary_focus_keyword": kw, "supporting_keywords": keywords[1:],
        "hidden_unicode_candidates": hidden_findings,
        "word_count_body": wc, "exact_keyword_occurrences": exact, "keyword_density_percent": density,
        "seo_title_characters": len(title), "meta_description_characters": len(desc),
        "proposed_url": full_url, "full_url_characters": len(full_url) or None,
        "heading_count": len(headings), "internal_links": internal, "external_links": external,
        "static_checks": checks, "missing_fields": missing, "intentionally_blank_manual_fields": sorted(MANUAL_FIELDS), "warnings": warnings,
        "manual_checks": ["Inspect final native document for concealed formatting, unintended synthetic markers or exposed watermark objects; verify any justified cleanup", "Keyword data and intent", "Client identity and service relevance",
            "Truthful title sentiment/power word and any promised numbered count",
            "Live URLs and factual source relevance", "Category and parser compatibility; Status and Publish date and time must be blank",
            "Actual Drive file access, image relevance and alt text",
            "Actual WordPress Rank Math score, DoFollow attributes and publication state"],
    }


def render(data):
    if not isinstance(data, dict) or set(data) != {"posts"} or not isinstance(data["posts"], list) or not data["posts"]:
        raise ValueError("Expected a JSON object with a nonempty posts array")
    seen, blocks, qa = set(), [], []
    for p in data["posts"]:
        if not isinstance(p, dict) or set(p) != KEYS or not all(isinstance(v, str) for v in p.values()):
            raise ValueError(f"Each post must have exactly these string keys: {', '.join(sorted(KEYS))}")
        raw_findings = {k: f for k, v in p.items() if (f := hidden_character_candidates(v))}
        p = {k: v.strip() for k, v in p.items()}
        pid = p["post_id"]
        if any(p[k] for k in MANUAL_FIELDS):
            raise ValueError(f"{pid}: leave Status and Publish date and time completely blank for user completion")
        if not ID.fullmatch(pid) or pid in seen:
            raise ValueError(f"Invalid or duplicate Post ID: {pid!r}")
        seen.add(pid)
        for k in KEYS - {"article_body"}:
            if "\n" in p[k] or "\r" in p[k]:
                raise ValueError(f"{pid}: metadata field {k} must fit on one logical line")
            if PLACEHOLDER.search(p[k]):
                raise ValueError(f"{pid}: unresolved placeholder in {k}")
        if p["url_slug"] and not SLUG.fullmatch(p["url_slug"]):
            raise ValueError(f"{pid}: URL slug must be lowercase hyphen-separated text")
        if p["focus_keyword"]:
            keywords = [part.strip() for part in p["focus_keyword"].split(",")]
            if len(keywords) != 5 or not all(keywords) or len({k.casefold() for k in keywords}) != 5:
                raise ValueError(f"{pid}: Focus keyword must contain one primary and four distinct supporting keywords")
            p["focus_keyword"] = ", ".join(keywords)
        body = p["article_body"]
        if not body or MARKER.search(body) or re.search(r"^#\s+", body, re.M):
            raise ValueError(f"{pid}: body must be nonempty with no duplicate H1 or nested post markers")
        if PLACEHOLDER.search(body) or re.search(r"^\s*\[(?:INTERNAL-LINK|IMAGE|CHART|TODO)[:\]]", body, re.M | re.I):
            raise ValueError(f"{pid}: unresolved drafting marker in article body")
        lines = [f"START POST: {pid}"]
        for heading, fields in FIELDS:
            lines.append(heading)
            for label, key in fields:
                lines.append(f"{label}: {p[key]}" if p[key] else f"{label}:")
        lines += ["Article Body", body, f"END POST: {pid}"]
        blocks.append("\n".join(lines))
        qa.append(analyze(p, raw_findings))
    return "\n\n".join(blocks) + "\n", {"posts": qa, "notice": "Static preflight only; no live publishing or Rank Math verification."}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--qa", required=True, type=Path)
    args = ap.parse_args()
    try:
        if len({args.input.resolve(), args.output.resolve(), args.qa.resolve()}) != 3:
            raise ValueError("Input, output, and QA paths must be distinct")
        submission, qa = render(json.loads(args.input.read_text(encoding="utf-8")))
        args.output.write_text(submission, encoding="utf-8")
        args.qa.write_text(json.dumps(qa, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Rendered {len(qa['posts'])} post block(s); review separate QA before use.")
    except (ValueError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
