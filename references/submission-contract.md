# WordPress automation submission contract

This reproduces the bundled generic Blog Post Submission.docx. Preserve exact capitalization and spacing of labels (one space after field colon is normal), and preserve order. The original has two example blocks; they do not prescribe a real ID, category, or publish status.

```text
START POST: BLOG-001
Post and publishing details
Post ID: BLOG-001
Client and website:
WordPress post title:
URL slug:
Category:
Status:
Publish date and time:
Rank Math SEO
Focus keyword:
SEO title:
Meta description:
Featured image and Facebook
Featured image:
Image alt text:
Facebook caption:
Article Body
[complete article body only; replace this example]
END POST: BLOG-001
```

## Field rules

- START POST, Post ID, and END POST must use the very same ID. Use a supplied unique BLOG-NNN ID when no master is connected. When the user designates the authorized master document, derive each ID from its verified existing sequence as specified in [master-document.md](master-document.md), without asking the user to repeat it. Do not guess existing IDs.
- Client and website: exact verified client display name and website URL on one line. Avoid credentials.
- WordPress post title: visible post title, distinct from the SEO title when useful. The WordPress post title functions as H1; do not duplicate H1 in Article Body.
- URL slug: bare lowercase hyphen-separated slug, not the complete URL. Include the primary focus keyword naturally; omit punctuation as appropriate. For existing posts, preserve the current slug unless explicitly authorized to change it; warn about redirects.
- Category: use the exact category name supplied by the user, or the actual numeric ID when required and verified. If the user has authorized proposing new categories, write the proposed descriptive category name in the existing Category field when the topic warrants it; flag it as proposed in separate QA, not as an existing WordPress category. Do not create categories in WordPress, invent numeric IDs, or add extra fields. When the user explicitly allows a blank Category for a particular post, keep that label and value blank and record the authorized exception; no repeated category question for that post.
- Status: always leave the value blank. The user fills it manually after the skill writes the post. Do not enter Draft, Ready for Draft, Approved to Publish, placeholders, or any other value. Keep the label.
- Publish date and time: always leave the value blank. The user fills it manually later. Do not enter any date, time, timezone, or placeholder. Keep the label. Neither manual field is a missing-input error or an append blocker.
- Focus keyword: exactly five distinct phrases on one line: primary exact phrase first, then four relevant supporting keywords, separated by comma and space. No trailing comma, numbering, extra field, or label. Use the first phrase alone for primary Rank Math checks; research and use the four supporting phrases naturally. If the keyword list is not yet known, leave the field blank only for an incomplete review draft. Live parser compatibility remains to be verified.
- SEO title: put focus keyword near the beginning; accurate, readable, sentiment/power word.
- Meta description: concise, compelling, relevant and includes the exact primary keyword.
- Featured image: accessible Google Drive URL for the actual selected image saved by the skill to the designated client folder, or for an existing user-supplied image file. Follow [featured-image-drive.md](featured-image-drive.md); verify file identity, destination, and access as possible. No placeholder, local path or social URL. Leave blank and report if missing. Do not grant public access solely to satisfy a parser.
- Image alt text: accurately describe the attached/selected photo; naturally include the keyword where it makes sense. No description of nonexistent features. Leave blank if no photo selected and include proposed text outside the block.
- Facebook caption: one logical paragraph on a single field line so it cannot be mistaken for a new field. No false publication claim, fabricated destination, or token; Facebook Social Planner handles subsequent posting.
- Article Body: full body, not a summary, SEO checklist, sources ledger, or proposed image placeholder. Use native H2/H3 headings, lists and hyperlinks if delivering DOCX/Google Docs. For Markdown use H2/H3, ordinary inline links and valid lists. Avoid H1 because WordPress title supplies it. Keep cited sources inline. Between end marker and the next start marker only whitespace is allowed.
- No extra labels, headings in metadata, notes, separator fences, frontmatter, JSON or markdown label emphasis that might alter the expected literal parser values. Native bold label styling in DOCX is acceptable only when visible text remains exactly the same. No duplicate label lines.

## Input to bundled helper

Pass a JSON object with a `posts` array. Each post has exactly the keys below. Status and publish_date_and_time must always be empty strings; other strings may be empty only when values are missing or intentionally blank. The helper will refuse ambiguous structural inputs, but will produce a review draft plus warnings when required publishing details are missing.

```json
{"posts": [{"post_id": "BLOG-003", "client_and_website": "Example Client | https://example.com/", "wordpress_post_title": "Window Cleaning Tips: A Practical Guide", "url_slug": "window-cleaning-tips", "category": "", "status": "", "publish_date_and_time": "", "focus_keyword": "window cleaning tips, streak-free windows, cleaning window glass, window maintenance, window cleaning checklist", "seo_title": "Window Cleaning Tips: Best Ways to Keep Glass Clear", "meta_description": "Explore window cleaning tips for a clearer view, including practical preparation, suitable tools, and simple maintenance.", "featured_image": "", "image_alt_text": "", "facebook_caption": "Refresh your view with these practical window cleaning tips.", "article_body": "These window cleaning tips can help you plan routine maintenance.\n\n## Practical window cleaning tips\n\nChoose suitable tools for the glass and follow the manufacturer's care instructions."}]}
```

If no ID is known, derive it from the verified authorized master document when connected. Otherwise do not guess; write an editorial draft separately and ask for the ID before emitting a parser-ready block. Do not use fake or placeholder values in a production record. The example is illustrative, not a real client submission.

Run:
`python3 scripts/submission.py /absolute/input.json --output /absolute/submission.md --qa /absolute/qa.json`

The helper produces a plain-text template with Markdown body; Markdown rendering and native document conversion are separate. Verify the final Google Doc/DOCX has one block per post/tab with the intended body formatting; test in a safe draft-only environment only upon explicit authorization. Never assume a static validator proves workflow compatibility or a live Rank Math result.
