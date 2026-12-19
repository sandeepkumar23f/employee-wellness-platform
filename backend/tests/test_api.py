import os
import pytest
import httpx

BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://employee-wellness-platform-foi1.onrender.com/api/v1",
)

EMPLOYEE_CREDS = ("employee@acme.com", "Employee@123")
HR_CREDS = ("hr@acme.com", "Hr@123")
SUPER_ADMIN_CREDS = ("superadmin@platform.com", "Admin@123")


def login(email: str, password: str) -> httpx.Response:
    return httpx.post(
        f"{BASE_URL}/auth/login",
        data={
            "grant_type": "password",
            "username": email,
            "password": password,
        },
        timeout=60.0,
    )


def auth_headers(email: str, password: str) -> dict:
    resp = login(email, password)
    assert resp.status_code == 200, f"Login failed for {email}: {resp.text}"
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="module")
def employee_headers():
    return auth_headers(*EMPLOYEE_CREDS)


@pytest.fixture(scope="module")
def hr_headers():
    return auth_headers(*HR_CREDS)


@pytest.fixture(scope="module")
def super_admin_headers():
    return auth_headers(*SUPER_ADMIN_CREDS)


# 1. Authentication Tests
def test_login_invalid_credentials():
    resp = login("employee@acme.com", "WrongPassword")
    assert resp.status_code in (400, 401)


def test_auth_me_employee(employee_headers):
    resp = httpx.get(f"{BASE_URL}/auth/me", headers=employee_headers, timeout=30.0)
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == EMPLOYEE_CREDS[0]
    assert data["role"] == "employee"


def test_auth_me_unauthorized():
    resp = httpx.get(f"{BASE_URL}/auth/me", timeout=30.0)
    assert resp.status_code == 401


# 2. RBAC & Multi-Tenant Authorization Tests
def test_employee_cannot_access_hr_leaves(employee_headers):
    resp = httpx.get(f"{BASE_URL}/leaves/company", headers=employee_headers, timeout=30.0)
    assert resp.status_code == 403


def test_employee_cannot_access_hr_permissions(employee_headers):
    resp = httpx.get(f"{BASE_URL}/permissions/company", headers=employee_headers, timeout=30.0)
    assert resp.status_code == 403


def test_employee_cannot_access_super_admin_companies(employee_headers):
    resp = httpx.get(f"{BASE_URL}/super-admin/companies", headers=employee_headers, timeout=30.0)
    assert resp.status_code == 403


def test_hr_cannot_access_super_admin_companies(hr_headers):
    resp = httpx.get(f"{BASE_URL}/super-admin/companies", headers=hr_headers, timeout=30.0)
    assert resp.status_code == 403


def test_super_admin_can_list_companies(super_admin_headers):
    resp = httpx.get(f"{BASE_URL}/super-admin/companies", headers=super_admin_headers, timeout=30.0)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
    assert len(resp.json()) >= 1


# 3. Attendance Module Tests
def test_employee_get_my_attendance(employee_headers):
    resp = httpx.get(f"{BASE_URL}/attendance/me", headers=employee_headers, timeout=30.0)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_hr_get_company_attendance(hr_headers):
    resp = httpx.get(f"{BASE_URL}/attendance/company", headers=hr_headers, timeout=30.0)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# 4. Leaves & Permissions Module Tests
def test_employee_get_leave_types_and_balances(employee_headers):
    types_resp = httpx.get(f"{BASE_URL}/leaves/types", headers=employee_headers, timeout=30.0)
    bal_resp = httpx.get(f"{BASE_URL}/leaves/balances/me", headers=employee_headers, timeout=30.0)
    assert types_resp.status_code == 200
    assert bal_resp.status_code == 200


def test_employee_get_my_permissions(employee_headers):
    resp = httpx.get(f"{BASE_URL}/permissions/me", headers=employee_headers, timeout=30.0)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_hr_get_company_leaves_and_permissions(hr_headers):
    leaves_resp = httpx.get(f"{BASE_URL}/leaves/company", headers=hr_headers, timeout=30.0)
    perms_resp = httpx.get(f"{BASE_URL}/permissions/company", headers=hr_headers, timeout=30.0)
    assert leaves_resp.status_code == 200
    assert perms_resp.status_code == 200


# 5. Wellness & Awards Module Tests
def test_employee_wellness_endpoints(employee_headers):
    goals = httpx.get(f"{BASE_URL}/wellness/goals", headers=employee_headers, timeout=30.0)
    logs = httpx.get(f"{BASE_URL}/wellness/logs/me", headers=employee_headers, timeout=30.0)
    challenges = httpx.get(f"{BASE_URL}/wellness/challenges", headers=employee_headers, timeout=30.0)
    assert goals.status_code == 200
    assert logs.status_code == 200
    assert challenges.status_code == 200


def test_employee_awards_endpoints(employee_headers):
    tiers = httpx.get(f"{BASE_URL}/awards/tiers", headers=employee_headers, timeout=30.0)
    my_awards = httpx.get(f"{BASE_URL}/awards/me", headers=employee_headers, timeout=30.0)
    assert tiers.status_code == 200
    assert my_awards.status_code == 200
