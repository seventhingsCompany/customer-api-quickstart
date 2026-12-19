# PHP

Read `starters/php/main.php`. Package: `seventhings/customer-api-php` on Packagist. PHP 8.5+, Composer 2, Guzzle 7 through the SDK.

- Construct with `Client::withToken` or `Client::withCredentials`.
- Ping lives on `$client->auth`, unlike the other starters.
- `$client->objects->list($options)` returns arrays; `all($options)` yields `Fields` with public `data`.
- Use `AssetTrackingTemplate::Asset` for field definitions.
- Use `FilterEntry::like` and named `ListOptions` arguments.
- Attachment responses expose `statusCode` and `json()`.
- API v0.21728: `$client->categories->list(new PageOptions(...))`, `$client->objects->listComments/createComment/deleteComment/resolveComment/reopenComment/pagedHistory` (`hasMore`), `tasks->listPaged(new ListOptions(...))`, `users->listPaged`, `files->listPaged`, `rentals->createWithResult`. `objects->history`, `tasks->list`, and `users->list` are deprecated. `FilterEntry::in('tags', 'x')`; `tags: null` on update is omitted (kept), `[]` clears. Typed results serialize with camelCase public properties (`writtenAt`, `perPage`).
- `withToken`/`withCredentials` accept `requestsPerMinute:` (default `RateLimiter::DEFAULT_REQUESTS_PER_MINUTE`, 200; zero disables). `ApiException::retryAfter()` returns whole seconds or null; `isRateLimited()` detects 429.

Checks: `composer validate --no-check-publish`, `composer check`, and the shared offline suite. Run: `php main.php <action>`. Install with `composer install`; no GitHub SSH repository entry is needed.
