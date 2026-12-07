"""REST API endpoints for managing job applications."""

from flask import Blueprint, jsonify, request

from app.exceptions import ValidationError
from app.services import application_service

applications_bp = Blueprint("applications", __name__)


def _get_json_body() -> dict:
    """Parse a JSON object body or raise ValidationError."""
    if not request.is_json:
        raise ValidationError("Content-Type must be application/json.")
    data = request.get_json(silent=False)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")
    return data


@applications_bp.post("/applications")
def create_application():
    """Create a new job application."""
    data = _get_json_body()
    application = application_service.create_application(data)
    return jsonify(application.to_dict()), 201


@applications_bp.get("/applications")
def list_applications():
    """List applications with optional filtering, search, sorting, and pagination."""
    result = application_service.list_applications(
        status=request.args.get("status"),
        search=request.args.get("search"),
        page=request.args.get("page"),
        per_page=request.args.get("per_page"),
        sort_by=request.args.get("sort_by"),
        sort_order=request.args.get("sort_order"),
    )
    return jsonify(result), 200


@applications_bp.get("/applications/<int:application_id>")
def get_application(application_id: int):
    """Retrieve a single job application by ID."""
    application = application_service.get_application(application_id)
    return jsonify(application.to_dict()), 200


@applications_bp.patch("/applications/<int:application_id>")
def update_application(application_id: int):
    """Update selected fields on an existing job application."""
    data = _get_json_body()
    application = application_service.update_application(application_id, data)
    return jsonify(application.to_dict()), 200


@applications_bp.delete("/applications/<int:application_id>")
def delete_application(application_id: int):
    """Delete a job application by ID."""
    application_service.delete_application(application_id)
    return "", 204
