# List tasks with the paged task list

AI prompt:

> Use the selected SDK to export all tasks as JSON Lines using the paged task list. Optionally keep only tasks carrying a tag. Do not use the deprecated unpaged task list.

Run `tasks`. Optionally set `SEVENTHINGS_TASK_TAG` to keep tasks that carry that tag (case-insensitive). The command requests pages of 100 until the page metadata reaches `total`; the tag filter is sent with every page. Each line is one task including its `tags`, references (with the read-only `may_open` flag), and attachments.

The unpaged task list (`tasks.list` and equivalents) is deprecated and returns at most 10,000 tasks without page metadata. The paged list also supports sorting and more filters (`uuid`, `status`, `deadline`, `author`, `assignees`, `reference_type`, `title`, `slug`, `comment`, `created_at`, `tags`); extend the starter with the SDK's filter builders rather than hand-writing query strings. Sort directions must be lowercase on the wire; the SDKs handle this. The response echoes `sort` in uppercase or as an empty list.

Tags and updates: when updating a task, omit `tags` to keep the stored tags and send an empty list to clear them. Never send `null`.

Verification: the offline suite returns 101 tasks over two pages, including an empty-list `sort`, and verifies the tag filter reaches every page request and is absent when unset.

Implementations: [TypeScript](../starters/typescript/main.ts), [Python](../starters/python/main.py), [Go](../starters/go/main.go), [PHP](../starters/php/main.php), action `tasks`.
