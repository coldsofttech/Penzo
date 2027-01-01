# Logs

Penzo's log files are redacted, hold one JSON object per line and are kept in the `logs` folder
inside the data folder.

A program that uses Penzo as a library keeps its own logging. To also write Penzo's log files,
start them:

```python
from pathlib import Path

import penzo

penzo.logs.start(Path("penzo-data"))
```

Starting again with another folder replaces the one used before. An application that wants the
warnings of other libraries in the same files passes `everything=True`.

## Settings

The settings belong to a data folder, and are read and saved through a client:

```python
import penzo
from penzo.logs import LogMode, LogSettings

with penzo.client("penzo-data") as client:
    client.set_log_settings(LogSettings(mode=LogMode.ERRORS, keep_days=7, max_mb=20))
    print(client.log_settings())
```

| Setting | Default | Allowed |
| --- | --- | --- |
| `mode` | `LogMode.NORMAL` | `OFF`, `ERRORS`, `NORMAL` or `DEBUG` |
| `keep_days` | 14 | 1 to 365 |
| `max_mb` | 50 | 1 to 1000, for all log files together |

A value outside these raises `ValueError`.
