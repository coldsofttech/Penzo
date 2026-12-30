"""Facts about this installation, to send when something goes wrong."""

from ._licenses import licenses
from ._models import Diagnostics, DiagnosticsCheck, ThirdPartyLicense
from ._run import run

__all__ = ["Diagnostics", "DiagnosticsCheck", "ThirdPartyLicense", "licenses", "run"]
