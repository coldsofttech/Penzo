# Notifications

`session.notifications` tells the signed-in profile what it should know about. Today there is one
kind, `NotificationKind.APPROVAL`: the admin is told when a name typed on an account is waiting for
approval. Other profiles receive none. Each kind has a `.code` (`approval`) and a `.full_name`
(`Approval`).

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        for each in session.notifications.list():
            print(each.title, each.text, each.read, each.resolved, each.outcome)
            session.notifications.mark_read(each.id)
        session.notifications.mark_all_read()
```

## Listing

`list()` brings the notifications up to date and returns open ones first, then newest first within
each group. Nothing is pushed to you, so call it again to check for new ones.

Each `Notification` has:

| Field | Meaning |
| --- | --- |
| `id` | Pass it to `mark_read`. |
| `kind` | A `NotificationKind`. |
| `title` | For example, `Acme Bank is waiting for approval`, then `Acme Bank was approved`. |
| `text` | Who added the name (you are shown as `you`, and first) and in which countries. |
| `created_at` | When the name was added to an account. |
| `read` | Whether it has been marked as read. |
| `resolved` | Whether it has been dealt with. |
| `outcome` | What happened to a resolved one, otherwise `None`. |

## Resolved notifications

A notification is resolved once there is nothing left to do. Its title changes to say what
happened, and it stays as history and counts as read.

| What happened | `outcome` |
| --- | --- |
| The name was approved | `Approved` |
| The name was merged into a listed institution | `Merged into <name>` |
| The name was dismissed | `Dismissed` |
| The name stopped waiting some other way | `No longer waiting` |

See [Institutions](institutions/README.md) for how to approve, merge and dismiss a name.

## Marking as read

- `mark_read(id)` marks one. It raises `NotificationNotFoundError` if the profile has no such
  notification, and `penzo.data.DataError` if `id` is not a valid ID.
- `mark_all_read()` marks every one of the profile's notifications.
