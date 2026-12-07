"""REST API endpoint for dashboard analytics."""

from flask import Blueprint, jsonify

from app.services import analytics_service

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.get("/analytics")
def get_analytics():
    """Return aggregated job application metrics."""
    data = analytics_service.get_application_analytics()
    return jsonify(data), 200
