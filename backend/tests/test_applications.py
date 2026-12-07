"""Phase 2 API tests for /api/v1/applications endpoints."""


def _create_sample(client, **overrides):
    payload = {
        "company_name": "Google",
        "job_title": "Data Engineer",
        "location": "Budapest",
        "status": "Applied",
        "job_url": "https://example.com/job",
        "applied_date": "2026-12-01",
        "salary": 120000,
        "currency": "USD",
        "notes": "Applied via careers portal",
    }
    payload.update(overrides)
    return client.post("/api/v1/applications", json=payload)


def test_create_application_minimal_defaults_status_saved(client):
    """POST /api/v1/applications creates a record and defaults status to Saved."""
    response = client.post(
        "/api/v1/applications",
        json={"company_name": "Stripe", "job_title": "Backend Engineer"},
    )

    assert response.status_code == 201
    data = response.get_json()
    assert data["id"] is not None
    assert data["company_name"] == "Stripe"
    assert data["job_title"] == "Backend Engineer"
    assert data["status"] == "Saved"
    assert data["created_at"] is not None


def test_create_application_full_payload(client):
    """POST /api/v1/applications persists optional fields accurately."""
    response = _create_sample(client)

    assert response.status_code == 201
    data = response.get_json()
    assert data["company_name"] == "Google"
    assert data["applied_date"] == "2026-12-01"
    assert data["salary"] == 120000.0
    assert data["currency"] == "USD"
    assert data["job_url"] == "https://example.com/job"


def test_create_application_validation_errors(client):
    """Invalid payloads return 400 with field-level details."""
    response = client.post(
        "/api/v1/applications",
        json={
            "company_name": "   ",
            "status": "UnknownStatus",
            "job_url": "not-a-url",
            "applied_date": "12-01-2026",
            "salary": -50,
        },
    )

    assert response.status_code == 400
    body = response.get_json()
    assert body["error"] == "Validation failed."
    assert set(body["details"].keys()) == {
        "company_name",
        "job_title",
        "status",
        "job_url",
        "applied_date",
        "salary",
    }


def test_create_application_rejects_unknown_fields_and_non_json(client):
    """Unknown fields or non-JSON bodies return 400."""
    unknown_resp = client.post(
        "/api/v1/applications",
        json={"company_name": "Acme", "job_title": "Dev", "extra_field": 123},
    )
    assert unknown_resp.status_code == 400

    text_resp = client.post(
        "/api/v1/applications",
        data="plain text",
        content_type="text/plain",
    )
    assert text_resp.status_code == 400

    bad_json_resp = client.post(
        "/api/v1/applications",
        data="{invalid json",
        content_type="application/json",
    )
    assert bad_json_resp.status_code == 400


def test_list_applications_filter_search_sort_and_paginate(client):
    """GET /api/v1/applications supports status filter, search, sorting, and pagination."""
    _create_sample(
        client,
        company_name="Alpha Tech",
        job_title="Python Developer",
        location="Remote",
        status="Applied",
        applied_date="2026-11-10",
    )
    _create_sample(
        client,
        company_name="Beta Corp",
        job_title="Data Engineer",
        location="London",
        status="Interview",
        applied_date="2026-12-05",
    )
    _create_sample(
        client,
        company_name="Gamma Labs",
        job_title="ML Engineer",
        location="Berlin",
        status="Applied",
        applied_date="2026-11-25",
    )

    # Filter by status and sort ascending by applied_date
    filtered = client.get("/api/v1/applications?status=Applied&sort_by=applied_date&sort_order=asc")
    assert filtered.status_code == 200
    filtered_data = filtered.get_json()
    assert [item["company_name"] for item in filtered_data["items"]] == [
        "Alpha Tech",
        "Gamma Labs",
    ]
    assert filtered_data["pagination"]["total"] == 2

    # Search across job_title/location/company
    searched = client.get("/api/v1/applications?search=london")
    assert searched.status_code == 200
    assert len(searched.get_json()["items"]) == 1
    assert searched.get_json()["items"][0]["company_name"] == "Beta Corp"

    # Pagination
    page_1 = client.get("/api/v1/applications?page=1&per_page=2&sort_by=-applied_date")
    assert page_1.status_code == 200
    p1_data = page_1.get_json()
    assert [item["company_name"] for item in p1_data["items"]] == [
        "Beta Corp",
        "Gamma Labs",
    ]
    assert p1_data["pagination"] == {
        "page": 1,
        "per_page": 2,
        "total": 3,
        "pages": 2,
    }


def test_list_applications_invalid_query_params_return_400(client):
    """Invalid status, page, per_page, or sort_by query params return 400."""
    assert client.get("/api/v1/applications?status=Bogus").status_code == 400
    assert client.get("/api/v1/applications?page=0").status_code == 400
    assert client.get("/api/v1/applications?per_page=500").status_code == 400
    assert client.get("/api/v1/applications?sort_by=unknown_col").status_code == 400


def test_get_individual_application_and_404(client):
    """GET /api/v1/applications/<id> returns the item or 404 when missing."""
    created = _create_sample(client).get_json()

    ok_resp = client.get(f"/api/v1/applications/{created['id']}")
    assert ok_resp.status_code == 200
    assert ok_resp.get_json()["id"] == created["id"]

    missing_resp = client.get("/api/v1/applications/99999")
    assert missing_resp.status_code == 404
    assert missing_resp.get_json() == {"error": "Application 99999 not found."}


def test_update_application_partial_and_errors(client):
    """PATCH /api/v1/applications/<id> updates selected fields and validates input."""
    created = _create_sample(client).get_json()
    app_id = created["id"]

    patch_resp = client.patch(
        f"/api/v1/applications/{app_id}",
        json={"status": "Interview", "notes": "Phone screen scheduled", "salary": None},
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.get_json()
    assert updated["status"] == "Interview"
    assert updated["notes"] == "Phone screen scheduled"
    assert updated["salary"] is None
    assert updated["company_name"] == "Google"

    assert client.patch(f"/api/v1/applications/{app_id}", json={}).status_code == 400
    assert (
        client.patch(f"/api/v1/applications/{app_id}", json={"status": "Nope"}).status_code
        == 400
    )
    assert client.patch("/api/v1/applications/99999", json={"status": "Offer"}).status_code == 404


def test_delete_application_and_404(client):
    """DELETE /api/v1/applications/<id> returns 204 and removes the record."""
    created = _create_sample(client).get_json()
    app_id = created["id"]

    del_resp = client.delete(f"/api/v1/applications/{app_id}")
    assert del_resp.status_code == 204
    assert del_resp.data == b""

    assert client.get(f"/api/v1/applications/{app_id}").status_code == 404
    assert client.delete(f"/api/v1/applications/{app_id}").status_code == 404
