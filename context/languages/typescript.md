# TypeScript

Read `starters/typescript/main.ts`. Package: `@seventhingscompany/customer-api`, pinned in `package.json` and `package-lock.json`. Node.js 22+; ESM and strict TypeScript.

- Construct `SeventhingsClient` with a token or await `withCredentials`.
- `client.objects.list(options)` returns records; `all(options)` is an async iterable of `Fields`. Export `field.data`.
- `Filter.like(field, value)` constructs a filter; options use `perPage`.
- `client.fieldDefinitions.list('asset')` returns definitions.
- `client.objects.pagedHistory(uuid, options)` returns camelCase pagination fields with `hasMore`; `objects.history` is deprecated.
- API v0.21728: `categories.list({page, perPage})`, `objects.commentsList/commentCreate/commentDelete/commentResolve/commentReopen`, `tasks.listPaged({..., filters: [Filter.in('tags', 'x')]})`, `users.listPaged`, `files.listPaged`, `rentals.createWithResult`. `tasks.list`, `users.list`, and `objects.history` are `@deprecated`. `tags: undefined`/`null` on update is omitted (kept); `[]` clears.
- `client.objects.addFiles` returns `{status, body}`; inspect status 207.
- The `rateLimit` client option sets requests per minute (default `DEFAULT_REQUESTS_PER_MINUTE`, 200; zero or less disables). `ApiError.retryAfter()` returns milliseconds or `undefined`; `isRateLimited(err)` detects 429.

Checks: `npm ci`, `npm run check`, `npm run build`. Run with `npm start -- <action>`; for clean JSON redirection use `node dist/main.js <action>`.

For additional methods inspect `node_modules/@seventhingscompany/customer-api/dist/index.d.ts` and the version-matched SDK README.
