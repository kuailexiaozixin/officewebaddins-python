"""Self-signed TLS certificate generation, trust-store install, and Edge loopback exemption.

Used by an OfficeWebAddIns-Python backend to serve the add-in UI over local HTTPS
(Office Web Add-ins require https:// for the task-pane SourceLocation).

Reusable as-is: call ensure_certs() at startup, then (preferably with admin rights)
install_cert_to_trust_store() and add_loopback_exemption().

NOTE: certs are generated at runtime next to the EXE; do NOT bundle them.
"""
import ipaddress
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

CERT_DAYS = 365


def get_cert_dir() -> Path:
    """Certs live next to the EXE (writable at runtime); in dev, next to this file's project root."""
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).parent
    else:
        base = Path(__file__).parent.parent
    return base / "certs"


def ensure_certs() -> tuple[Path, Path]:
    """Return (key_path, cert_path), generating a self-signed cert on first call.

    SAN includes both localhost and 127.0.0.1 so the manifest can use 127.0.0.1.
    """
    cert_dir = get_cert_dir()
    cert_dir.mkdir(parents=True, exist_ok=True)
    key_path = cert_dir / "key.pem"
    cert_path = cert_dir / "cert.pem"
    if key_path.exists() and cert_path.exists():
        return key_path, cert_path

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "CN"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Local"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "Local"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "OfficeAddinLocal"),
        x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
    ])
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(timezone.utc) - timedelta(days=1))
        .not_valid_after(datetime.now(timezone.utc) + timedelta(days=CERT_DAYS))
        .add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
                # MUST wrap the address in ipaddress.IPv4Address; a raw string raises TypeError.
                x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
            ]),
            critical=False,
        )
        .sign(key, hashes.SHA256())
    )
    key_path.write_bytes(
        key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return key_path, cert_path


def install_cert_to_trust_store(cert_path: Path) -> bool:
    """Install the cert into the Windows ROOT store. Requires administrator privileges."""
    try:
        subprocess.run(
            ["certutil", "-addstore", "-f", "ROOT", str(cert_path)],
            check=True,
            capture_output=True,
        )
        return True
    except Exception as e:
        print(f"[WARN] 证书安装失败（可能需要管理员权限）: {e}")
        return False


def add_loopback_exemption() -> bool:
    """Allow the Edge WebView host to reach 127.0.0.1. Requires administrator privileges."""
    try:
        subprocess.run(
            [
                "CheckNetIsolation.exe",
                "LoopbackExempt",
                "-a",
                '-n="microsoft.win32webviewhost_cw5n1h2txyewy"',
            ],
            check=True,
            capture_output=True,
        )
        return True
    except Exception as e:
        print(f"[WARN] 环回豁免设置失败（可能需要管理员权限）: {e}")
        return False


if __name__ == "__main__":
    k, c = ensure_certs()
    print(f"cert: {c}\nkey:  {k}")
    ok1 = install_cert_to_trust_store(c)
    ok2 = add_loopback_exemption()
    print(f"trust_store={ok1} loopback={ok2}")
