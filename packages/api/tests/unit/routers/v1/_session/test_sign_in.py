from typing import Any

from fastapi.testclient import TestClient

from ....conftest import CREDENTIALS, bearer

OWN = "members-own-password"


def test_profiles_sign_in_with_their_own_passwords(
    client: TestClient, created: dict[str, Any], auth: dict[str, str]
) -> None:
    added = client.post(
        "/api/v1/profiles",
        headers=auth,
        json={"name": "Ravi", "type": "adult", "date_of_birth": "1990-01-01"},
    ).json()
    listed = client.get(f"/api/v1/families/{created['family']['id']}/profiles").json()
    assert [(p["name"], p["is_admin"]) for p in listed] == [("Admin", True), ("Ravi", False)]

    login = {**CREDENTIALS, "profile_id": added["id"], "password": added["temporary_password"]}
    signed_in = client.post("/api/v1/families/login", json=login).json()
    assert (signed_in["is_admin"], signed_in["must_change_password"]) == (False, True)
    member = bearer(signed_in["token"])
    assert client.get("/api/v1/profiles", headers=member).status_code == 403

    change = {"current_password": added["temporary_password"], "new_password": OWN}
    assert client.post("/api/v1/session/password", headers=member, json=change).status_code == 204
    assert client.get("/api/v1/profiles", headers=member).status_code == 200
    assert client.post("/api/v1/session/primary", headers=member).status_code == 403
    assert client.get("/api/v1/session", headers=auth).status_code == 200

    reset = client.post(f"/api/v1/profiles/{added['id']}/reset-password", headers=auth)
    assert reset.json()["temporary_password"]
    assert client.get("/api/v1/session", headers=member).status_code == 401
