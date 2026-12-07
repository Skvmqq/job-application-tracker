"""Business logic and validation for job applications."""

from datetime import date
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

from sqlalchemy import or_, select
from sqlalchemy.exc import SQLAlchemyError

from app.exceptions import NotFoundError, ValidationError
from app.extensions import db
from app.models import APPLICATION_STATUSES, Application

ALLOWED_FIELDS = {
    "company_name",
    "job_title",
    "location",
    "job_url",
    "applied_date",
    "salary",
    "currency",
    "status",
    "notes",
}

SORTABLE_COLUMNS = {
    "applied_date": Application.applied_date,
    "created_at": Application.created_at,
    "updated_at": Application.updated_at,
    "company_name": Application.company_name,
}


def _validate_required_str(value, field_name: str, max_length: int) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string.")
    if "\x00" in value:
        raise ValueError(f"{field_name} contains invalid characters.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty.")
    if len(cleaned) > max_length:
        raise ValueError(f"{field_name} must be at most {max_length} characters.")
    return cleaned


def _validate_optional_str(value, field_name: str, max_length: int | None = None) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string.")
    if "\x00" in value:
        raise ValueError(f"{field_name} contains invalid characters.")
    cleaned = value.strip()
    if not cleaned:
        return None
    if max_length is not None and len(cleaned) > max_length:
        raise ValueError(f"{field_name} must be at most {max_length} characters.")
    return cleaned


def _validate_job_url(value) -> str | None:
    cleaned = _validate_optional_str(value, "job_url", 500)
    if cleaned is None:
        return None
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("job_url must be a valid http or https URL.")
    return cleaned


def _validate_applied_date(value) -> date | None:
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ValueError("applied_date must be an ISO date string (YYYY-MM-DD).")
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError("applied_date must be in YYYY-MM-DD format.") from exc


def _validate_salary(value) -> Decimal | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        raise ValueError("salary must be a valid non-negative number.")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("salary must be a valid non-negative number.") from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError("salary must be a non-negative number.")
    if amount > Decimal("9999999999.99"):
        raise ValueError("salary exceeds the maximum allowed value.")
    return amount.quantize(Decimal("0.01"))


def _validate_status(value) -> str:
    if not isinstance(value, str) or value.strip() not in APPLICATION_STATUSES:
        allowed = ", ".join(APPLICATION_STATUSES)
        raise ValueError(f"status must be one of: {allowed}.")
    return value.strip()


FIELD_VALIDATORS = {
    "company_name": lambda v: _validate_required_str(v, "company_name", 150),
    "job_title": lambda v: _validate_required_str(v, "job_title", 150),
    "location": lambda v: _validate_optional_str(v, "location", 150),
    "job_url": _validate_job_url,
    "applied_date": _validate_applied_date,
    "salary": _validate_salary,
    "currency": lambda v: _validate_optional_str(v, "currency", 10),
    "status": _validate_status,
    "notes": lambda v: _validate_optional_str(v, "notes", 10000),
}


def _validate_payload(data: dict, partial: bool = False) -> dict:
    """Validate and normalize create/update payloads for Application."""
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")

    unknown_fields = sorted(set(data.keys()) - ALLOWED_FIELDS)
    if unknown_fields:
        raise ValidationError(
            "Unknown fields in request body.",
            details={"unknown_fields": unknown_fields},
        )

    if partial and not data:
        raise ValidationError("At least one field must be provided for update.")

    cleaned: dict = {}
    errors: dict[str, str] = {}

    if not partial:
        for required_field in ("company_name", "job_title"):
            if required_field not in data:
                errors[required_field] = f"{required_field} is required."

    for field, value in data.items():
        try:
            cleaned[field] = FIELD_VALIDATORS[field](value)
        except ValueError as exc:
            errors[field] = str(exc)

    if not partial and "status" not in data and "status" not in errors:
        cleaned["status"] = "Saved"

    if errors:
        raise ValidationError("Validation failed.", details=errors)

    return cleaned


def _parse_positive_int(raw_value: str | None, default: int, field_name: str, max_value: int | None = None) -> int:
    if raw_value is None or raw_value == "":
        return default
    try:
        parsed = int(raw_value)
    except ValueError as exc:
        raise ValidationError(f"{field_name} must be an integer.") from exc
    if parsed < 1:
        raise ValidationError(f"{field_name} must be at least 1.")
    if max_value is not None and parsed > max_value:
        raise ValidationError(f"{field_name} must be at most {max_value}.")
    return parsed


def _build_order_by(sort_by: str | None, sort_order: str | None) -> list:
    if not sort_by:
        return [Application.created_at.desc(), Application.id.desc()]

    descending = True
    field_key = sort_by.strip()
    if field_key.startswith("-"):
        descending = True
        field_key = field_key[1:]
    elif sort_order:
        normalized_order = sort_order.strip().lower()
        if normalized_order not in {"asc", "desc"}:
            raise ValidationError("sort_order must be 'asc' or 'desc'.")
        descending = normalized_order == "desc"

    column = SORTABLE_COLUMNS.get(field_key)
    if column is None:
        supported = ", ".join(SORTABLE_COLUMNS.keys())
        raise ValidationError(f"Unsupported sort_by field. Supported values: {supported}.")

    primary_sort = column.desc() if descending else column.asc()
    return [primary_sort, Application.id.desc()]


def create_application(data: dict) -> Application:
    """Validate and persist a new job application."""
    cleaned = _validate_payload(data, partial=False)
    application = Application(**cleaned)
    try:
        db.session.add(application)
        db.session.commit()
    except SQLAlchemyError as exc:
        db.session.rollback()
        raise exc
    return application


def list_applications(
    status: str | None = None,
    search: str | None = None,
    page: str | None = None,
    per_page: str | None = None,
    sort_by: str | None = None,
    sort_order: str | None = None,
) -> dict:
    """Retrieve paginated, filtered, searched, and sorted applications."""
    page_num = _parse_positive_int(page, default=1, field_name="page")
    per_page_num = _parse_positive_int(per_page, default=20, field_name="per_page", max_value=100)

    stmt = select(Application)

    if status:
        try:
            valid_status = _validate_status(status)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        stmt = stmt.where(Application.status == valid_status)

    if search and search.strip():
        cleaned_search = search.strip()
        if len(cleaned_search) > 200:
            raise ValidationError("search must be at most 200 characters.")
        pattern = f"%{cleaned_search}%"
        stmt = stmt.where(
            or_(
                Application.company_name.ilike(pattern),
                Application.job_title.ilike(pattern),
                Application.location.ilike(pattern),
                Application.notes.ilike(pattern),
            )
        )

    stmt = stmt.order_by(*_build_order_by(sort_by, sort_order))
    pagination = db.paginate(stmt, page=page_num, per_page=per_page_num, error_out=False)

    return {
        "items": [item.to_dict() for item in pagination.items],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        },
    }


def get_application(application_id: int) -> Application:
    """Retrieve a single application by ID or raise NotFoundError."""
    application = db.session.get(Application, application_id)
    if application is None:
        raise NotFoundError(f"Application {application_id} not found.")
    return application


def update_application(application_id: int, data: dict) -> Application:
    """Validate and apply partial updates to an existing application."""
    application = get_application(application_id)
    cleaned = _validate_payload(data, partial=True)

    for field, value in cleaned.items():
        setattr(application, field, value)

    try:
        db.session.commit()
    except SQLAlchemyError as exc:
        db.session.rollback()
        raise exc
    return application


def delete_application(application_id: int) -> None:
    """Delete an existing application by ID."""
    application = get_application(application_id)
    try:
        db.session.delete(application)
        db.session.commit()
    except SQLAlchemyError as exc:
        db.session.rollback()
        raise exc
