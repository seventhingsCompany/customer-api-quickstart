# Read and add object comments

AI prompt:

> Use the selected SDK to export every comment on an object as JSON Lines, and to add a comment to an object. Follow page metadata and do not assume a comment is unresolved.

Set `SEVENTHINGS_OBJECT_UUID`. Run `comments` to print each comment as one JSON line, in pages of 100 until the page metadata reaches `total`. Each comment has `uuid`, `text`, `written_at`, an `author` (`uuid` and a `name` that can be null), and a `resolution` that is null while the comment is open. SDKs spell these names in their own style; PHP and TypeScript use `writtenAt`.

To add a comment, also set `SEVENTHINGS_COMMENT_TEXT` and run `comment`. It prints `{ "uuid": "..." }` for the new comment and performs a real write; the text must not be empty, and creation does not deduplicate. A failed or ambiguous create should be reconciled by listing comments, not blindly repeated.

The starters do not wrap the other comment calls; use the SDK methods directly:

| Operation | TypeScript | Python | Go | PHP |
| --- | --- | --- | --- | --- |
| Resolve | `objects.commentResolve` | `objects.resolve_comment` | `ObjectCommentResolve` | `objects->resolveComment` |
| Reopen | `objects.commentReopen` | `objects.reopen_comment` | `ObjectCommentReopen` | `objects->reopenComment` |
| Delete | `objects.commentDelete` | `objects.delete_comment` | `ObjectCommentDelete` | `objects->deleteComment` |

Each takes the object UUID and the comment UUID. Resolve (PUT) and reopen (DELETE) both address `.../comments/{uuid}/resolution`. Comments need the API v0.21728; older instances answer 404.

Verification: the offline suite returns 101 comments over two pages, checks the `{"text": ...}` body of a create, and verifies that an empty comment text is rejected before any request.

Implementations: [TypeScript](../starters/typescript/main.ts), [Python](../starters/python/main.py), [Go](../starters/go/main.go), [PHP](../starters/php/main.php), action `comments` and `comment`.
