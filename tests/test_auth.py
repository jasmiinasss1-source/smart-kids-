import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_register_and_login_jwt(api_client):
    register_url = reverse("auth-register")
    payload = {
        "email": "newkid@smartkidshub.example",
        "first_name": "Leo",
        "last_name": "Kim",
        "password": "ComplexPassword99!",
        "password_confirm": "ComplexPassword99!",
        "role": "STUDENT",
    }
    res = api_client.post(register_url, payload, format="json")
    assert res.status_code == 201

    login_url = reverse("auth-login")
    login_res = api_client.post(
        login_url,
        {"email": payload["email"], "password": payload["password"]},
        format="json",
    )
    assert login_res.status_code == 200
    assert "access" in login_res.data
    assert "refresh" in login_res.data
    assert login_res.data["user"]["role"] == "STUDENT"


@pytest.mark.django_db
def test_register_blocks_admin_escalation(api_client):
    register_url = reverse("auth-register")
    res = api_client.post(
        register_url,
        {
            "email": "bad@smartkidshub.example",
            "first_name": "Eve",
            "last_name": "Test",
            "password": "ComplexPassword99!",
            "password_confirm": "ComplexPassword99!",
            "role": "ADMIN",
        },
        format="json",
    )
    assert res.status_code == 400


@pytest.mark.django_db
def test_me_requires_authentication(api_client):
    res = api_client.get(reverse("auth-me"))
    assert res.status_code == 401
