"""Application database model and domain constraints."""

from datetime import datetime, timezone

from sqlalchemy import CheckConstraint

from app.extensions import db

APPLICATION_STATUSES = (
    "Saved",
    "Applied",
    "Interview",
    "Offer",
    "Rejected",
    "Withdrawn",
    "Ghosted",
)


def _utc_now() -> datetime:
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc)


class Application(db.Model):
    """Represents a single job application tracked by the user."""

    __tablename__ = "applications"
    __table_args__ = (
        CheckConstraint(
            "length(trim(company_name)) > 0",
            name="ck_applications_company_name_not_empty",
        ),
        CheckConstraint(
            "length(trim(job_title)) > 0",
            name="ck_applications_job_title_not_empty",
        ),
        CheckConstraint(
            "status IN ('Saved', 'Applied', 'Interview', 'Offer', "
            "'Rejected', 'Withdrawn', 'Ghosted')",
            name="ck_applications_valid_status",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(150), nullable=False)
    job_title = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=True)
    job_url = db.Column(db.String(500), nullable=True)
    applied_date = db.Column(db.Date, nullable=True)
    salary = db.Column(db.Numeric(12, 2), nullable=True)
    currency = db.Column(db.String(10), nullable=True)
    status = db.Column(db.String(30), nullable=False, default="Saved")
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utc_now)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=_utc_now,
        onupdate=_utc_now,
    )

    def to_dict(self) -> dict:
        """Serialize the Application model to a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "company_name": self.company_name,
            "job_title": self.job_title,
            "location": self.location,
            "job_url": self.job_url,
            "applied_date": self.applied_date.isoformat() if self.applied_date else None,
            "salary": float(self.salary) if self.salary is not None else None,
            "currency": self.currency,
            "status": self.status,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return f"<Application id={self.id} company={self.company_name!r} title={self.job_title!r}>"
