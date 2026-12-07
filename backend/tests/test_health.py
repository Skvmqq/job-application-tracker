"""Phase 1 smoke tests for health-check endpoint and Application model."""

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Application


def test_health_check_returns_200(client):
    """GET /api/v1/health confirms API and DB connectivity."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "database": "connected"}


def test_cors_allows_configured_frontend_origin(client):
    """API responses include Access-Control-Allow-Origin for configured frontend URLs."""
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.status_code == 200
    assert response.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"


def test_unknown_route_returns_json_404(client):
    """Missing endpoints return consistent JSON 404 responses."""
    response = client.get("/api/v1/unknown-endpoint")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Resource not found."}


def test_application_model_persists_and_serializes(app):
    """Application model saves valid fields and serializes cleanly."""
    with app.app_context():
        record = Application(
            company_name="Acme Corp",
            job_title="Backend Engineer",
            location="Remote",
            job_url="https://example.com/jobs/1",
            applied_date=date(2026, 12, 1),
            salary=Decimal("95000.00"),
            currency="USD",
            status="Applied",
            notes="Referred by colleague",
        )
        db.session.add(record)
        db.session.commit()

        saved = db.session.get(Application, record.id)
        assert saved is not None
        data = saved.to_dict()
        assert data["company_name"] == "Acme Corp"
        assert data["job_title"] == "Backend Engineer"
        assert data["applied_date"] == "2026-12-01"
        assert data["salary"] == 95000.0
        assert data["status"] == "Applied"
        assert data["created_at"] is not None
        assert data["updated_at"] is not None


@pytest.mark.parametrize(
    "kwargs",
    [
        {"company_name": "   ", "job_title": "Engineer", "status": "Saved"},
        {"company_name": "Acme", "job_title": "", "status": "Saved"},
        {"company_name": "Acme", "job_title": "Engineer", "status": "InvalidStatus"},
    ],
)
def test_application_model_enforces_constraints(app, kwargs):
    """Database check constraints reject empty names/titles and invalid statuses."""
    with app.app_context():
        record = Application(**kwargs)
        db.session.add(record)
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()
