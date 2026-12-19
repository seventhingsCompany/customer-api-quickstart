# Python

Read `starters/python/main.py`. Distribution: `seventhings-customer-api`; import: `seventhings`. Python 3.10+.

- The starter uses synchronous `Client` as a context manager to close connections.
- `client.objects.list(options)` returns dictionaries; `all(options)` yields dictionary-like `Fields`.
- Use `ListOptions(...).where(like(field, value))`; option names use `per_page`.
- `client.field_definitions.list('asset')` returns dataclasses.
- Attachment responses expose `status_code` and `json()`.
- API v0.21728: `client.categories.list(PageOptions)`, `client.objects.list_comments/create_comment/delete_comment/resolve_comment/reopen_comment`, `objects.paged_history` (`has_more`), `tasks.list_paged`, `users.list_paged`, `files.list_paged`, `rentals.create_with_result`. `objects.history`, `tasks.list`, and `users.list` are deprecated (docstring only, no runtime warning). The SDK exports the `in` filter as `in_`. `tags=None` on update is omitted (kept); `tags=[]` clears.
- `Client(...)` and `Client.with_credentials(...)` accept `rate_limit=` requests per minute (default `DEFAULT_REQUESTS_PER_MINUTE`, 200; `0` or `None` disables). `APIError.retry_after()` returns a `timedelta` or `None`; the `is_rate_limited` property detects 429 (`is_not_found` and similar checks are properties too).
- For async applications use `AsyncClient`, `await` SDK calls, and `async for` on iterators; do not mix sync network calls into an async request handler.

Install `requirements.txt` in a virtual environment. Compile check: `python -m compileall -q main.py`. Run: `python main.py <action>`. Use the shared offline suite for actual request/response verification.
