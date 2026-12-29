"""The self-signed certificate of ``--mode lan``, kept so a device only has to trust it once."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def _still_good(cert_file: Path, address: str) -> bool:
    """Whether the saved certificate is for ``address`` and does not expire soon."""
    from datetime import UTC, datetime, timedelta
    from ipaddress import ip_address

    from cryptography import x509

    from penzo_desktop._settings import _CERT_RENEW_DAYS

    try:
        cert = x509.load_pem_x509_certificate(cert_file.read_bytes())
        names = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    except (OSError, ValueError, x509.ExtensionNotFound):
        return False
    soon = datetime.now(UTC) + timedelta(days=_CERT_RENEW_DAYS)
    return cert.not_valid_after_utc > soon and ip_address(address) in names.get_values_for_type(
        x509.IPAddress
    )


def _certificate(folder: Path, address: str) -> tuple[Path, Path]:
    """Return the certificate and key files for ``address``, making new ones when needed."""
    cert_file, key_file = folder / "lan-cert.pem", folder / "lan-key.pem"
    if key_file.is_file() and _still_good(cert_file, address):
        return cert_file, key_file

    from datetime import UTC, datetime, timedelta
    from ipaddress import ip_address

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

    from penzo_desktop._settings import _CERT_DAYS

    key = ec.generate_private_key(ec.SECP384R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Penzo on your network")])
    now = datetime.now(UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=_CERT_DAYS))
        .add_extension(
            x509.SubjectAlternativeName([x509.IPAddress(ip_address(address))]), critical=False
        )
        # Not an authority: trusting it must not let its key vouch for other sites.
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
        .sign(key, hashes.SHA384())
    )
    folder.mkdir(parents=True, exist_ok=True)
    key_file.touch(mode=0o600, exist_ok=True)
    key_file.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    cert_file.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return cert_file, key_file


def _fingerprint(cert_file: Path) -> str:
    """Return the SHA-256 fingerprint a browser shows, to compare before trusting."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes

    cert = x509.load_pem_x509_certificate(cert_file.read_bytes())
    return cert.fingerprint(hashes.SHA256()).hex(":").upper()
