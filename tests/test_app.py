import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    for mod in ("main", "database", "auth", "models"):
        sys.modules.pop(mod, None)
    from sqlmodel import SQLModel
    SQLModel.metadata.clear()
    from fastapi.testclient import TestClient
    import main
    with TestClient(main.app) as c:
        yield c


def register_and_login(client, username="budi"):
    r = client.post("/register", data={
        "username": username, "email": f"{username}@example.com",
        "password": "rahasia123", "konfirmasi": "rahasia123",
    }, follow_redirects=False)
    assert r.status_code == 303
    r = client.post("/login", data={"username": username, "password": "rahasia123"}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"].startswith("/barang")


def add(client, kode="BRG001", **overrides):
    data = {"kode": kode, "nama_barang": "Laptop", "harga_beli": "100", "harga_jual": "150", "stok": "5"}
    data.update(overrides)
    return client.post("/insert", data=data, follow_redirects=False)


def test_pages_require_login(client):
    for path in ("/barang", "/insert", "/barang/export"):
        r = client.get(path, follow_redirects=False)
        assert r.status_code == 303
        assert r.headers["location"].startswith("/login")


def test_wrong_password_is_rejected(client):
    register_and_login(client)
    client.post("/logout")
    r = client.post("/login", data={"username": "budi", "password": "salah12345"})
    assert r.status_code == 401


def test_crud_flow(client):
    register_and_login(client)
    assert add(client).status_code == 303
    assert "Laptop" in client.get("/barang").text

    r = client.post("/edit/BRG001", data={"nama_barang": "Laptop Pro", "harga_beli": "200",
                                          "harga_jual": "300", "stok": "3"}, follow_redirects=False)
    assert r.status_code == 303
    page = client.get("/barang?filter_stok=menipis").text
    assert "Laptop Pro" in page

    csv_text = client.get("/barang/export").text
    assert "BRG001,Laptop Pro,200.0,300.0,3,600.0" in csv_text

    client.post("/delete/BRG001")
    assert "Laptop Pro" not in client.get("/barang").text


def test_duplicate_code_is_rejected(client):
    register_and_login(client)
    add(client)
    r = add(client)
    assert r.status_code == 200 and "sudah dipakai" in r.text


@pytest.mark.parametrize("overrides, message", [
    ({"stok": "-1"}, "Stok tidak boleh negatif"),
    ({"harga_beli": "-5"}, "Harga tidak boleh negatif"),
    ({"kode": "KODEYANGPANJANGSEKALI"}, "maksimal 10 karakter"),
    ({"nama_barang": "   "}, "Nama barang wajib diisi"),
])
def test_invalid_input_is_rejected_server_side(client, overrides, message):
    register_and_login(client)
    r = add(client, **overrides)
    assert r.status_code == 400
    assert message in r.text


def test_sort_column_is_whitelisted(client):
    register_and_login(client)
    add(client)
    r = client.get("/barang?sort=nama_barang;DROP TABLE barang&order=desc")
    assert r.status_code == 200 and "Laptop" in r.text
