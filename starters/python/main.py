"""Run a Customer API recipe; configuration is read from the environment."""

import dataclasses
import json
import os
import sys
from pathlib import Path

from seventhings import APIError, Client
from seventhings.models import (
    FileAttachment,
    HistoryListOptions,
    ListOptions,
    ObjectCommentInput,
    PageOptions,
    in_,
    like,
)

NOT_FOUND_EXIT = 3


def required(key):
    value = os.environ.get(key)
    if not value:
        raise ValueError(f"Set {key}")
    return value


def output(value):
    def encode(obj):
        if dataclasses.is_dataclass(obj):
            return dataclasses.asdict(obj)
        raise TypeError(f"Cannot serialize {type(obj).__name__}")

    print(json.dumps(value, default=encode))


def run(client, action):
    options = ListOptions(page=1, per_page=100)
    if os.environ.get("SEVENTHINGS_FILTER_FIELD") or os.environ.get("SEVENTHINGS_FILTER_VALUE"):
        options = options.where(
            like(required("SEVENTHINGS_FILTER_FIELD"), required("SEVENTHINGS_FILTER_VALUE"))
        )
    if action == "hello":
        output(
            {
                "ping": client.ping(),
                "fieldDefinitions": client.field_definitions.list("asset"),
                "objects": client.objects.list(options),
            }
        )
    elif action == "export":
        for obj in client.objects.all(options):
            output(dict(obj))
    elif action == "lookup":
        barcode = required("SEVENTHINGS_BARCODE")
        try:
            output(client.objects.get_by_barcode(barcode))
        except APIError as error:
            if not error.is_not_found:
                raise
            print(f"No object found for barcode: {barcode}", file=sys.stderr)
            sys.exit(NOT_FOUND_EXIT)
    elif action in ("create", "update"):
        fields = json.loads(Path(required("SEVENTHINGS_PAYLOAD_FILE")).read_text())
        if not isinstance(fields, dict):
            raise ValueError("Payload must be a JSON object")
        if action == "create":
            missing = client.field_definitions.missing_mandatory_fields("asset", fields)
            if missing:
                raise ValueError(f"Missing required fields: {', '.join(missing)}")
            output({"uuid": client.objects.create(fields)})
        else:
            uuid = required("SEVENTHINGS_OBJECT_UUID")
            client.objects.patch(uuid, fields)
            output({"uuid": uuid, "updated": True})
    elif action == "attach":
        uuid = required("SEVENTHINGS_OBJECT_UUID")
        field = required("SEVENTHINGS_ATTACHMENT_FIELD")
        file_uuid = os.environ.get("SEVENTHINGS_FILE_UUID")
        if not file_uuid:
            path = Path(required("SEVENTHINGS_FILE"))
            with path.open("rb") as stream:
                file_uuid = client.files.upload(path.name, stream)
        result = client.objects.add_files(uuid, [FileAttachment(field, file_uuid)])
        output({"fileUuid": file_uuid, "status": result.status_code, "body": result.json()})
        if result.status_code == 207:
            raise ValueError("Partial attachment result; inspect output before retrying")
    elif action == "history":
        uuid = required("SEVENTHINGS_OBJECT_UUID")
        # Paged history has no total: keep going while the server reports has_more.
        page = 1
        while True:
            result = client.objects.paged_history(uuid, HistoryListOptions(page=page, per_page=100))
            for item in result.items:
                output(item)
            if not result.has_more or not result.items:
                break
            page += 1
    elif action == "categories":
        for item in paged(
            lambda page: client.categories.list(PageOptions(page=page, per_page=100))
        ):
            output(item)
    elif action == "comments":
        uuid = required("SEVENTHINGS_OBJECT_UUID")
        for item in paged(
            lambda page: client.objects.list_comments(uuid, PageOptions(page=page, per_page=100))
        ):
            output(item)
    elif action == "comment":
        uuid = required("SEVENTHINGS_OBJECT_UUID")
        text = required("SEVENTHINGS_COMMENT_TEXT")
        output({"uuid": client.objects.create_comment(uuid, ObjectCommentInput(text))})
    elif action == "tasks":
        tag = os.environ.get("SEVENTHINGS_TASK_TAG")

        def fetch(page):
            task_options = ListOptions(page=page, per_page=100)
            return client.tasks.list_paged(
                task_options.where(in_("tags", tag)) if tag else task_options
            )

        for item in paged(fetch):
            output(item)


def paged(fetch):
    """Yield items of a page/per_page/total endpoint until the reported total is reached."""
    page = 1
    while True:
        result = fetch(page)
        yield from result.items
        if result.page * result.per_page >= result.total or not result.items:
            return
        page += 1


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else "hello"
    actions = (
        "hello",
        "export",
        "lookup",
        "create",
        "update",
        "attach",
        "history",
        "categories",
        "comments",
        "comment",
        "tasks",
    )
    if action not in actions:
        raise ValueError(f"Use {', '.join(actions[:-1])}, or {actions[-1]}")
    url = required("SEVENTHINGS_INSTANCE_URL")
    token = os.environ.get("SEVENTHINGS_TOKEN")
    client = (
        Client(url, token=token)
        if token
        else Client.with_credentials(
            url,
            required("SEVENTHINGS_USERNAME"),
            required("SEVENTHINGS_PASSWORD"),
            required("SEVENTHINGS_CLIENT_ID"),
        )
    )
    with client:
        run(client, action)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
