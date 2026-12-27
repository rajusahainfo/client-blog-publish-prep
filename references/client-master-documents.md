# Client-specific destination registry

No clients or destinations are preconfigured in this public release. Collect and verify the current user's own client details before any document or image write. Treat each client as a separate identity and destination mapping. Use the exact verified website as the routing key.

For recurring use, maintain mappings in an authorized private store, or create a local copy of [client-master-documents.example.md](client-master-documents.example.md) named `client-master-documents.local.md` in this references directory. This local file is ignored by version control. Read it only if available and authorized. Never commit it, add private mappings to this public reference, or store credentials in the skill. In a hosted skill environment without persistent private storage, resolve the mapping from the current authorized context or ask the user when missing.

Required per client: verified display name, official website, exact authorized master Google Docs link, dedicated image folder link, category list or mapping, official image source when available, document layout, and any explicitly authorized blank category or untouched template slot. Establish permission to append and upload once; do not assume that a link grants access or authorization. Recheck the client identity, exact destination, permissions and current document sequence before each write. Refuse ambiguous or mismatched routes. Confirm a user-supplied change before replacing an existing mapping.

Use separate master documents where possible. A master has its own sequence; compute the next ID from all of its current entries, not a saved counter. Always leave Status and Publish date and time blank. Never publish, schedule, or share to social media as part of this skill.

If user-provided categories are unavailable, ask for them or get authorization to propose a descriptive new category in the document only. Never invent numeric IDs or create categories in WordPress. Record an intentionally blank Category only with the user's approval for that specific post.
