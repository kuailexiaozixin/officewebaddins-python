"""自签证书生成与系统信任库安装（通用，宿主无关）。

框架无关组件：被 ``src/main.py`` 与 ``scripts/smoke_test.py`` 调用。
证书 SAN 含 localhost + 127.0.0.1，使 manifest 的 SourceLocation 可用 127.0.0.1。
"""
import ipaddress
import os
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
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).parent
    else:
        base = Path(__file__).parent.parent
    return base / "certs"


def ensure_certs() -> tuple[Path, Path]:
    """确保存在 key.pem 和 cert.pem。返回 (key_path, cert_path)。"""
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
                x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
            ]),
            critical=False,
        )
        .sign(key, hashes.SHA256())
    )

    key_path.write_bytes(key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    ))
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return key_path, cert_path


def _run_certutil(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="gbk", errors="ignore")


def cert_thumbprint(cert_path) -> str | None:
    try:
        cert = x509.load_pem_x509_certificate(Path(cert_path).read_bytes())
        return cert.fingerprint(hashes.SHA1()).hex()
    except Exception as e:
        print(f"[WARN] 计算证书指纹失败: {e}")
        return None


def is_cert_in_root_store(cert_path) -> bool:
    thumb = cert_thumbprint(cert_path)
    if not thumb:
        return False
    out = _run_certutil(["certutil", "-store", "-silent", "ROOT"])
    if out.returncode != 0 or not out.stdout:
        return False
    for line in out.stdout.splitlines():
        if "Cert Hash" in line or "证书哈希" in line:
            h = line.split(":", 1)[-1].strip().replace(" ", "").replace("，", ",").lower()
            if h == thumb:
                return True
    return False


def install_cert_to_trust_store(cert_path) -> bool:
    try:
        r = _run_certutil(["certutil", "-addstore", "-f", "ROOT", str(cert_path)])
        if r.returncode != 0:
            print(f"[WARN] 证书安装失败（可能需要管理员权限）: {r.stderr or r.stdout}")
            return False
        return True
    except Exception as e:
        print(f"[WARN] 证书安装失败（可能需要管理员权限）: {e}")
        return False


def ensure_cert_trusted(cert_path) -> bool:
    if is_cert_in_root_store(cert_path):
        print("[OK] 证书已在 ROOT 信任库")
        return True
    print("[INFO] 证书未在 ROOT 信任库，尝试安装...")
    return install_cert_to_trust_store(cert_path)


def add_loopback_exemption() -> bool:
    try:
        subprocess.run(
            ["CheckNetIsolation.exe", "LoopbackExempt", "-a",
             '-n="microsoft.win32webviewhost_cw5n1h2txyewy"'],
            check=True, capture_output=True,
        )
        return True
    except Exception as e:
        print(f"[WARN] 环回豁免设置失败（可能需要管理员权限）: {e}")
        return False


if __name__ == "__main__":
    # 开发期/排障：以管理员身份运行一次，生成自签证书并装入信任库、加 Edge WebView2 环回豁免。
    k, c = ensure_certs()
    print(f"cert: {c}\nkey:  {k}")
    ok1 = install_cert_to_trust_store(c)
    ok2 = add_loopback_exemption()
    print(f"trust_store={ok1} loopback={ok2}")
