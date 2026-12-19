# List object categories

AI prompt:

> Use the selected SDK to export all object categories as JSON Lines, following page metadata.

Run `categories`. Each line is one category with `uuid`, `id`, `name`, and `position`. The command requests pages of 100 until the page metadata reaches `total`, which counts every category, not only the current page. An instance without categories succeeds with no stdout.

Use categories to resolve the values of a field whose type is `CATEGORY`: fetch the field definitions first (see [dynamic fields](../context/dynamic-fields.md)), then match values against category UUIDs. Do not hard-code category names or IDs; they belong to the instance. Categories need the API v0.21728; older instances answer 404.

Verification: the offline suite returns 101 categories over two pages and checks that every one is printed.

Implementations: [TypeScript](../starters/typescript/main.ts), [Python](../starters/python/main.py), [Go](../starters/go/main.go), [PHP](../starters/php/main.php), action `categories`.
