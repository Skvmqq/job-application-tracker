"""Phase 6 analytics and Phase 7 security hardening tests."""

import pytest

from app import create_app


def _post_app(client, **overrides):
    payload = {
        "company_name": "Acme",
        "job_title": "Engineer",
        "status": "Applied",
    }
    payload.update(overrides)
    return client.post("/api/v1/applications", json=payload)


def test_analytics_empty_database(client):
    """GET /api/v1/analytics returns zeroed metrics on an empty database."""
    response = client.get("/api/v1/analytics")

    assert response.status_code == 200
    data = response.get_json()
    assert data["summary"] == {
        "total_applications": 0,
        "total_interviews": 0,
        "total_offers": 0,
        "total_rejections": 0,
        "interview_conversion_rate": 0.0,
    }
    assert len(data["by_status"]) == 7
    assert all(item["count"] == 0 for item in data["by_status"])
    assert data["timeline"] == []


def test_analytics_aggregates_summary_status_and_timeline(client):
    """GET /api/v1/analytics computes totals, conversion rate, and monthly timeline."""
    _post_app(client, company_name="A", status="Applied", applied_date="2026-11-10")
    _post_app(client, company_name="B", status="Interview", applied_date="2026-11-22")
    _post_app(client, company_name="C", status="Offer", applied_date="2026-12-01")
    _post_app(client, company_name="D", status="Rejected", applied_date="2026-12-03")
    _post_app(client, company_name="E", status="Saved")

    response = client.get("/api/v1/analytics")
    assert response.status_code == 200
    data = response.get_json()

    assert data["summary"] == {
        "total_applications": 5,
        "total_interviews": 1,
        "total_offers": 1,
        "total_rejections": 1,
        "interview_conversion_rate": 40.0,
    }
    status_map = {item["status"]: item["count"] for item in data["by_status"]}
    assert status_map["Applied"] == 1
    assert status_map["Interview"] == 1
    assert status_map["Offer"] == 1
    assert status_map["Rejected"] == 1
    assert status_map["Saved"] == 1
    assert status_map["Withdrawn"] == 0

    assert sum(item["count"] for item in data["timeline"]) == 5
    periods = [item["period"] for item in data["timeline"]]
    assert periods == sorted(periods)


def test_security_headers_are_attached(client):
    """API responses include defensive HTTP security headers."""
    response = client.get("/api/v1/health")

    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert response.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert response.headers.get("Cache-Control") == "no-store"


def test_cors_blocks_untrusted_origin(client):
    """Untrusted origins do not receive Access-Control-Allow-Origin."""
    response = client.get(
        "/api/v1/applications",
        headers={"Origin": "https://evil.example.com"},
    )

    assert response.status_code == 200
    assert response.headers.get("Access-Control-Allow-Origin") is None


@pytest.mark.parametrize(
    "bad_url",
    [
        "javascript:alert(1)",
        "data:text/html,<script>alert(1)</script>",
        "ftp://example.com/file",
    ],
)
def test_rejects_unsafe_job_urls(client, bad_url):
    """Only http:// and https:// URLs are accepted for job_url."""
    response = _post_app(client, job_url=bad_url)
    assert response.status_code == 400


def test_rejects_null_bytes_and_oversized_fields(client):
    """Null bytes, oversized notes, and oversized search queries return 400."""
    null_resp = _post_app(client, company_name="Acme\x00Corp")
    assert null_resp.status_code == 400

    long_notes_resp = _post_app(client, notes="a" * 10001)
    assert long_notes_resp.status_code == 400

    long_search_resp = client.get(f"/api/v1/applications?search={'x' * 201}")
    assert long_search_resp.status_code == 400


def test_rejects_oversized_payload_with_413(client):
    """Payloads exceeding MAX_CONTENT_LENGTH return JSON 413."""
    huge_payload = '{"company_name": "Acme", "job_title": "Dev", "notes": "' + ("x" * (1024 * 1024 + 50)) + '"}'
    response = client.post(
        "/api/v1/applications",
        data=huge_payload,
        content_type="application/json",
    )

    assert response.status_code == 413
    assert response.get_json() == {"error": "Request payload is too large."}


def test_search_treats_sql_injection_strings_as_literals(client):
    """SQL injection payloads in search are safely parameterized."""
    _post_app(client, company_name="SafeCo")

    response = client.get("/api/v1/applications?search=' OR 1=1; --")
    assert response.status_code == 200
    assert response.get_json()["items"] == []


def test_production_config_requires_database_url_and_secret(monkeypatch):
    """Production mode refuses startup without DATABASE_URL and a non-default SECRET_KEY."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("SECRET_KEY", "dev-secret-key")
    with pytest.raises(RuntimeError):
        create_app("production")
