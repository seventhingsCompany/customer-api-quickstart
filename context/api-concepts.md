# API concepts

The SDK takes an instance root such as `https://example.seventhings.com` and appends `/customer-api/v1`. Resources include objects/assets, object categories and comments, catalog items, rooms, locations, persons, users, tasks, rentals, files, reports, field definitions, and CircularityHub. This quickstart targets API release v0.21728 and SDK 1.6.0.

Object records have an instance-defined schema. Preserve arbitrary field keys and values. `asset` is the field-definition template corresponding to objects.

## Lists and filters

The four SDKs' object `list` methods return arrays of records, not page metadata. Their `all` iterators walk pages lazily and expose field wrappers (Go yields a record and an error). An iterator stops on a short/empty page. The starters use a page size of 100 and the SDK's `like` filter for substring searches.

Several list endpoints return `items`, `page`, `per_page`, and `total` on the wire: categories, object comments, files (paged), the task list, and the user list. Language SDKs map these names differently (`perPage` in TypeScript and PHP, `PerPage` in Go). The recipes loop until `page * per_page >= total`, with an empty-page termination condition. `total` counts every record, not only the current page.

Object paged history (`GET /object/{uuid}/history` replacement) returns `items`, `page`, `per_page`, and `has_more` and no total, which spares the server an expensive count. Loop while `has_more` is true, again stopping on an empty page. History entries are dynamic maps and newest first.

### Deprecated calls and their replacements

| Deprecated (still works) | Use instead | Notes |
| --- | --- | --- |
| Object `history` | Object paged history | `has_more` instead of `total` |
| Task `list` (`GET /task-management/tasks`) | Paged task list | Adds paging, filter, sort, tags |
| User `list` (`GET /users`) | Paged user list | Adds filters and `total` |
| Files `list` (first page only) | Paged files list | Page, `per_page`, and filters on `uuid`, `name`, `type`, `size`, `created_at`; no sort. The old cap of 20 files is gone |

SDK names: TypeScript `objects.pagedHistory`, `tasks.listPaged`, `users.listPaged`, `files.listPaged`; Python `objects.paged_history`, `tasks.list_paged`, `users.list_paged`, `files.list_paged`; Go `ObjectPagedHistory`, `TaskListPaged`, `UserListPaged`, `FilesListPaged`; PHP `objects->pagedHistory`, `tasks->listPaged`, `users->listPaged`, `files->listPaged`. Categories (`CategoriesList` and equivalents) and object comments take plain `page`/`per_page` options.

### Persons

The persons list accepts `filter` and a `quick_search` string that matches name and e-mail text. When `quick_search` is given, the server ignores `filter`. The persons count accepts the same.

### Tasks, tags, and rental cases

Tasks and rental cases carry `tags` (1 to 64 characters each; the server deduplicates case-insensitively). Update semantics: **omit `tags` to keep the stored tags; send an empty list to clear them.** SDKs omit `tags` for unset/null values and never send `null`. Task and rental references expose a read-only `may_open` flag that says whether the caller may open the referenced entity. Rental cases also carry `notify`. Sending `tags` or `notify` to a pre-v0.21728 server answers 400 ("additional properties").

Task-list filter fields are `uuid`, `status`, `deadline`, `author`, `assignees`, `reference_type`, `title`, `slug`, `comment`, `created_at`, and `tags` (`tags` supports only the `in` operator, which keeps tasks carrying all given tags).

### Object comments

Comments are listed per object (paged), created with a text (the new comment UUID is returned from the `Location-UUID` header), deleted, resolved, and reopened. Resolving sets the comment's `resolution` (`at` and `by`); `resolution` is null while the comment is open.

Pagination is not a consistent snapshot: records can change while an export is running. Define ordering and reconciliation requirements when building a recurring synchronization.

## Rate limiting

Each SDK client throttles itself to 200 requests per minute by default, evenly spaced without bursts. The limit covers every request of that client, including authentication and uploads; separate clients and processes do not share it. A full export of N records needs about N/100 page requests, so large exports take minutes rather than seconds. The SDKs do not retry HTTP 429. Errors expose response headers and a Retry-After parser; the caller decides whether to wait and resend. Lower the limit when several clients share an instance; do not disable it to speed up an export.

## Writes

Creation returns the new UUID. Patch returns differ by SDK; starters emit a uniform `{uuid, updated: true}` after a successful request. Patch only the fields you intend to change. Rental case creates and updates require a renter; the SDKs reject a missing renter before sending. Creation is not an upsert and the examples do not assume idempotency guarantees. The plain rental-case create returns only the UUID. The API may skip referenced objects that are not reservable and list them as `skipped_object_uuids` in the 201 body; use the SDK's `createWithResult` variant (`rentals.createWithResult`, `rentals.create_with_result`, `RentalCaseCreateWithResult`, `rentals->createWithResult`) when the caller must know which objects were skipped.

File attachment is two operations: upload bytes, then link the resulting file UUID to a configured attachment field. Inspect HTTP 207 bodies for per-item failures. The starter prints the upload UUID and response so a failed link can be diagnosed without uploading again.

## Observed live-server behavior (v0.21728, conformance instance, 2026-12-19)

These deviate from or go beyond the specification; the SDKs already handle them.

- The task list accepts only lowercase sort directions (`asc`/`desc`); uppercase answers 400. The SDKs lowercase directions. The response echoes `sort` in uppercase (`{"deadline": "DESC"}`) or as an empty list when unsorted, so compare case-insensitively.
- Creating a rental case for an object that is already reserved in the period answers 400 "Rental case references are not available", not 201 with `skipped_object_uuids`. Treat `skipped_object_uuids` as possibly empty on success and handle the 400.
- An unknown field in the persons `filter` answers 500, not the 400 the specification declares.
- Files cannot be deleted through the API; remove test uploads through the application.
- `GET /files` returns relative `data_uri` and `thumbnail_uri` paths.
- No MULTI_SELECT field existed on that instance, so multi-select defaults were verified only through the SDK tests.
