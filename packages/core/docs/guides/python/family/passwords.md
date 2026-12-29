# Passwords and recovery

Part of the [family guide](README.md).

## Passwords

A password is 12 to 60 characters.

| Situation | What to do |
| --- | --- |
| You know your password and want a new one | `session.change_password(current, new)` |
| A member forgot theirs | The admin calls `session.profiles.reset_password(profile_id)` |
| The admin forgot the family password | [Use the recovery key](#recovery) |

```python
import penzo

with penzo.client() as client:
    with client.families.login("Smith", "correct-horse-battery") as session:
        session.change_password("correct-horse-battery", "blue-kettle-morning")
```

Changing a password does not re-encrypt your data, and the recovery key stays the same.

### Wrong attempts

From the fifth wrong attempt, sign-in is locked for 30 seconds. Each further wrong attempt doubles
the wait, up to 15 minutes. The count is saved, so restarting the app does not clear it. A correct
password resets it.

## Recovery

The recovery key sets a new family password when the admin has forgotten it. It can be typed with
or without dashes and spaces, in any case.

```python
with penzo.client() as client:
    print(client.families.check_recovery_key("Smith", recovery_key))  # True; changes nothing
    client.families.recover("Smith", recovery_key, "green-lantern-evening")

    with client.families.login("Smith", "green-lantern-evening") as session:
        # The old key still works until you replace it.
        recovery_key = session.new_recovery_key("green-lantern-evening")
        print(recovery_key)  # show this once; the old key no longer works
```

Only the admin can create a new recovery key. Do this if the old one may have been seen or lost.

Next: [Manage families](managing.md)
