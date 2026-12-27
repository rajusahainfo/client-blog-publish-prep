# Client Blog Publish Prep

A reusable agent skill for researching, optimizing, and preparing client blog posts for a Google Docs → WordPress publishing workflow. It supports Rank Math, local SEO, AEO and GEO content practices, five-keyword targeting, featured-image handling, and sequential post IDs.

The skill prepares content. It does not publish posts, activate n8n workflows, schedule publication, or send Facebook posts.

## What's included

- `SKILL.md`: main workflow and quality rules.
- `references/`: SEO checklist, field contract, privacy-safe client setup, document and image procedures.
- `assets/Blog Post Submission.docx`: blank Word template containing example post IDs.
- `scripts/submission.py`: renders a parser-friendly blog block and produces a separate static QA report.
- `scripts/next_post_id.py`: checks a complete document snapshot and suggests the next unique ID.
- `agents/openai.yaml`: agent interface metadata.

## Install and use

1. Download or clone this repository. Keep the skill's directory structure intact.
2. Import the folder into your compatible agent/skills environment using its skill installation procedure. For an environment requiring a `SKILL.md`, keep that file with its resources.
3. For standalone content preparation, provide the original article, business website, target audience, and preferred focus keyword if known.
4. For recurring Google Docs and Drive use, connect an authorized account and privately configure each client using [the configuration guide](references/client-master-documents.md). Copy the [example record](references/client-master-documents.example.md) into your private local configuration if appropriate. Never commit private client records, file links, or credentials.
5. Invoke the skill with a request such as: “Use Client Blog Publish Prep to optimize this article for my configured client and prepare the next submission.”

The skill uses one primary and exactly four supporting keywords, separated by commas in the existing Focus keyword field. Status and Publish date and time are intentionally blank for manual review and approval.

## Optional local scripts

Python 3.9 or newer; the scripts use Python's standard library. They do not need network access or credentials.

```bash
python3 scripts/submission.py input.json --output submission.md --qa qa.json
python3 scripts/next_post_id.py snapshot.json
```

See [the submission contract](references/submission-contract.md) for the input JSON format and [the sequence guide](references/master-document.md) for the snapshot schema. Always verify all document tabs before allocating or writing an ID. Review QA before importing content. The scripts do not call Google Docs, Semrush, WordPress, or n8n.

## Integrations and limitations

- Live keyword volumes need an authorized data provider such as Semrush; unavailable data is reported as unknown.
- Document writes and image uploads need authorized connectors and explicit destination setup. This repository has no private links, access tokens, or connected accounts.
- A WordPress/n8n workflow must be configured separately to ingest the template; test field parsing, image permissions, and draft behavior before publishing.
- Static SEO checks do not guarantee rankings, traffic, or a live Rank Math score.
- Hidden-character inspection flags unusual Unicode and formatting for review; it cannot prove the absence of undisclosed watermarks or guarantee AI-detection results.

## License

Licensed under the [MIT License](LICENSE). Copyright (c) 2026 Raju Saha.
