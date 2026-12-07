"""Pytest fixtures for Flask application and database tests."""

import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app():
    """Create a Flask app configured for isolated testing."""
    app = create_app("testing")

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Provide a Flask test client."""
    return app.test_client()
