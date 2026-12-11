from app.core.security import hash_password, verify_password, create_access_token, decode_access_token


def test_password_hash_and_verification():
    password_hash = hash_password("Test@123")
    assert password_hash != "Test@123"
    assert verify_password("Test@123", password_hash)
    assert not verify_password("wrong", password_hash)


def test_jwt_round_trip():
    token = create_access_token("admin", ["Super Admin"])
    payload = decode_access_token(token)
    assert payload["sub"] == "admin"
    assert "Super Admin" in payload["roles"]
