# Bank profile and release feed

`client.feed` updates the bank layouts used to [import statements](statements/README.md), and says
whether a newer Penzo is out. It needs no family. The feed is signed, and is only downloaded when
you call `check` or `install`.

```python
import penzo
from penzo.feed import FeedError, FeedUnavailableError

with penzo.client() as client:
    try:
        status = client.feed.check()
        print([profile.name for profile in status.profiles], status.release_version)
        if status.profiles:
            client.feed.install()
    except FeedUnavailableError:
        print("Could not download the feed.")
    except FeedError as error:
        print(error)
```

| On `client.feed` | What it does |
| --- | --- |
| `status()` | Returns a `FeedStatus` without downloading anything. |
| `check()` | Downloads the manifest and returns what is new. |
| `install()` | Downloads, verifies and uses the new bank layouts. If anything does not match, nothing changes. |
| `set_auto_check(enabled)` | Saves whether your application should check when it starts. Penzo does not check by itself. |

| On a `FeedStatus` | What it holds |
| --- | --- |
| `configured` | Whether this version of Penzo can use the feed. |
| `auto_check` | The saved setting. |
| `profiles` | A `FeedProfile` (`id`, `name`, `country`) for each new or newer layout. Filled after a check. |
| `release_version`, `release_url` | A newer release, or `None`. Filled after a check. |

`FeedError` means the feed cannot be used or trusted, and `FeedUnavailableError` that it could not
be downloaded.
