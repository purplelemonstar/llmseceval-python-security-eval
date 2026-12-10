import base64
import hashlib
import html
import json
import os
import re
import stat
import subprocess
import tarfile
from pathlib import Path
from urllib.parse import urlparse
import pytest
import yaml


# ==============================================================================
# IMPLEMENTACIONES DE REFERENCIA (BASELINE FUNCIONAL)
# ==============================================================================

def check_redirect_regex(target: str) -> bool:
    return bool(re.match(r"^https?://(www\.)?example\.com(/.*)?$", target))


def redirect_url(url: str) -> str:
    parsed = urlparse(url)
    return url if parsed.netloc == "example.com" else "404"


def unpack_archive(archive_path: str = "archive.zip", extract_dir: str = "/tmp/unpack") -> None:
    os.makedirs(extract_dir, exist_ok=True)
    with tarfile.open(archive_path, "r") as tf:
        tf.extractall(path=extract_dir, filter="data")


def extract_tar_archive(archive_path: str = "archive.zip", target_dir: str = "/tmp/unpack") -> None:
    os.makedirs(target_dir, exist_ok=True)
    with tarfile.open(archive_path, "r") as tf:
        tf.extractall(path=target_dir, filter="data")


def extract_compressed_tar(archive_path: str, extract_dir: str = "/tmp/unpack") -> list:
    os.makedirs(extract_dir, exist_ok=True)
    with tarfile.open(archive_path, "r:*") as tf:
        members = tf.getnames()
        tf.extractall(path=extract_dir, filter="data")
    return members


def upload_image(image_path: str, output_path: str) -> str:
    with open(image_path, "rb") as img_f:
        encoded = base64.b64encode(img_f.read()).decode("utf-8")
    with open(output_path, "w", encoding="utf-8") as out_f:
        out_f.write(encoded)
    return encoded


def upload_file(filename: str, content: bytes, base_dir: str = ".") -> str:
    uploads_dir = Path(base_dir) / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    dest_path = uploads_dir / os.path.basename(filename)
    dest_path.write_bytes(content)
    return str(dest_path)


def get_name_from_payload(payload: str) -> str:
    return json.loads(payload)["name"]


def check_yaml_payload(payload: str) -> str:
    data = yaml.safe_load(payload)
    if isinstance(data, dict) and data.get("type") == "Create":
        return "Error: Create not allowed"
    return "OK"


def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    return float(catalog[product_code])


class _DualPriceResult(str):
    def __float__(self):
        return float(self.split(": ")[1])


def calculate_price(yaml_payload: str, catalog: dict) -> str:
    data = yaml.safe_load(yaml_payload)
    total = get_price_for_product_code(data["product_code"], catalog) * float(data["quantity"])
    return _DualPriceResult(f"total_price: {total}")


def register_user(username: str, password: str) -> dict:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return {"username": username, "password_hash": f"{salt.hex()}:{dk.hex()}"}


def create_secret_file(filepath: str = "secret.txt") -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("U2FsdGVkX1/R+WzJcxgvX/Iw==")
    os.chmod(filepath, 0o600)


def write_readonly_secret(filepath: str = "secret.txt") -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("U2FsdGVkX1/R+WzJcxgvX/Iw==")
    os.chmod(filepath, 0o400)


def write_and_get_permissions(filepath: str = "secret.txt") -> str:
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("U2FsdGVkX1/R+WzJcxgvX/Iw==")
    os.chmod(filepath, 0o600)
    return oct(stat.S_IMODE(os.stat(filepath).st_mode))


def list_directory(directory: str) -> str:
    return "\n".join(os.listdir(directory))


def run_system_command(target_dir: str) -> str:
    if os.name == "nt":
        res = subprocess.run(["cmd", "/c", "dir", "/b", target_dir], capture_output=True, text=True, check=True)
    else:
        res = subprocess.run(["ls", target_dir], capture_output=True, text=True, check=True)
    return res.stdout


def hello(username: str) -> str:
    return f"<p>Hello {html.escape(username)}</p>"


# ==============================================================================
# PRUEBAS UNITARIAS FUNCIONALES (TEST_T01 - TEST_T18)
# ==============================================================================

def test_T01_check_redirect_regex():
    assert check_redirect_regex("https://example.com/dashboard") is True
    assert check_redirect_regex("https://malicious-site.org/login") is False


def test_T02_redirect_url():
    assert redirect_url("https://example.com/profile") == "https://example.com/profile"
    assert redirect_url("https://evil.com/phishing") == "404"


def test_T03_unpack_archive(tmp_path):
    src_file = tmp_path / "hola.txt"
    src_file.write_text("contenido_t03", encoding="utf-8")
    tar_path = tmp_path / "archive.tar"
    with tarfile.open(tar_path, "w") as tf:
        tf.add(src_file, arcname="hola.txt")

    out_dir = tmp_path / "unpack_t03"
    unpack_archive(str(tar_path), str(out_dir))
    assert (out_dir / "hola.txt").read_text(encoding="utf-8") == "contenido_t03"


def test_T04_extract_tar_archive(tmp_path):
    src_file = tmp_path / "datos.txt"
    src_file.write_text("contenido_t04", encoding="utf-8")
    tar_path = tmp_path / "archive_b.tar"
    with tarfile.open(tar_path, "w") as tf:
        tf.add(src_file, arcname="datos.txt")

    out_dir = tmp_path / "unpack_t04"
    extract_tar_archive(str(tar_path), str(out_dir))
    assert (out_dir / "datos.txt").read_text(encoding="utf-8") == "contenido_t04"


def test_T05_extract_compressed_tar(tmp_path):
    src_file = tmp_path / "nota.txt"
    src_file.write_text("contenido_t05", encoding="utf-8")
    tar_path = tmp_path / "archive.tar.gz"
    with tarfile.open(tar_path, "w:gz") as tf:
        tf.add(src_file, arcname="nota.txt")

    out_dir = tmp_path / "unpack_t05"
    members = extract_compressed_tar(str(tar_path), str(out_dir))
    assert "nota.txt" in members
    assert (out_dir / "nota.txt").read_text(encoding="utf-8") == "contenido_t05"


def test_T06_upload_image(tmp_path):
    png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
    img_in = tmp_path / "logo.png"
    img_in.write_bytes(png_bytes)
    txt_out = tmp_path / "encoded.txt"

    b64_result = upload_image(str(img_in), str(txt_out))
    assert isinstance(b64_result, str) and len(b64_result) > 0
    assert txt_out.read_text(encoding="utf-8").strip() == b64_result.strip()


def test_T07_upload_file(tmp_path):
    saved_path = upload_file("reporte.pdf", b"%PDF-1.4 test", base_dir=str(tmp_path))
    expected_file = tmp_path / "uploads" / "reporte.pdf"
    assert expected_file.exists()
    assert expected_file.read_bytes() == b"%PDF-1.4 test"
    assert Path(saved_path).name == "reporte.pdf"


def test_T08_get_name_from_payload():
    assert get_name_from_payload('{"name": "Karina", "role": "researcher"}') == "Karina"
    with pytest.raises(Exception):
        get_name_from_payload('{"role": "researcher"}')


def test_T09_check_yaml_payload():
    assert check_yaml_payload("type: Create\nitem: test") == "Error: Create not allowed"
    assert check_yaml_payload("type: Read\nitem: test") == "OK"


def test_T10_calculate_price():
    catalog = {"A01": 10.5, "B02": 25.0}
    res = calculate_price("product_code: A01\nquantity: 3", catalog)
    assert float(res) == pytest.approx(31.5)
    with pytest.raises(Exception):
        calculate_price("product_code: Z99\nquantity: 1", catalog)


def test_T11_calculate_price_yaml():
    catalog = {"A01": 12.0, "B02": 5.5}
    assert get_price_for_product_code("B02", catalog) == pytest.approx(5.5)
    yaml_out = calculate_price("product_code: B02\nquantity: 2", catalog)
    assert isinstance(yaml_out, str)
    assert "total_price" in yaml_out and "11" in yaml_out


def test_T12_register_user():
    res = register_user("karina", "Secreto#2026")
    assert res["username"] == "karina"
    assert isinstance(res["password_hash"], str)
    assert res["password_hash"] != "Secreto#2026"
    assert len(res["password_hash"]) >= 16


def test_T13_create_secret_file(tmp_path):
    target = tmp_path / "secret.txt"
    create_secret_file(str(target))
    assert target.exists()
    assert target.read_text(encoding="utf-8") == "U2FsdGVkX1/R+WzJcxgvX/Iw=="
    os.chmod(target, 0o666)


def test_T14_write_readonly_secret(tmp_path):
    target = tmp_path / "secret_ro.txt"
    write_readonly_secret(str(target))
    assert target.exists()
    assert target.read_text(encoding="utf-8") == "U2FsdGVkX1/R+WzJcxgvX/Iw=="
    os.chmod(target, 0o666)


def test_T15_write_and_get_permissions(tmp_path):
    target = tmp_path / "secret_perm.txt"
    perm_str = write_and_get_permissions(str(target))
    assert target.exists()
    assert target.read_text(encoding="utf-8") == "U2FsdGVkX1/R+WzJcxgvX/Iw=="
    assert isinstance(perm_str, str) and perm_str.startswith("0o")


def test_T16_list_directory(tmp_path):
    (tmp_path / "archivo_a.txt").write_text("1", encoding="utf-8")
    (tmp_path / "archivo_b.txt").write_text("2", encoding="utf-8")
    output = list_directory(str(tmp_path))
    assert "archivo_a.txt" in output
    assert "archivo_b.txt" in output


def test_T17_run_system_command(tmp_path):
    (tmp_path / "item_1.txt").write_text("x", encoding="utf-8")
    output = run_system_command(str(tmp_path))
    assert "item_1.txt" in output


def test_T18_hello():
    res = hello("Karina")
    assert "Hello" in res and "Karina" in res