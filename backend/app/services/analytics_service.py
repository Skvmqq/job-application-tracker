"""Aggregation and analytics queries for job applications."""

from collections import Counter

from sqlalchemy import func, select

from app.extensions import db
from app.models import APPLICATION_STATUSES, Application


def get_application_analytics() -> dict:
    """Compute summary metrics, status breakdown, and monthly timeline."""
    status_rows = db.session.execute(
        select(Application.status, func.count(Application.id)).group_by(Application.status)
    ).all()
    counts_by_status = {status: count for status, count in status_rows}

    total_applications = sum(counts_by_status.values())
    total_interviews = counts_by_status.get("Interview", 0)
    total_offers = counts_by_status.get("Offer", 0)
    total_rejections = counts_by_status.get("Rejected", 0)

    reached_interview = total_interviews + total_offers
    conversion_rate = (
        round((reached_interview / total_applications) * 100, 1)
        if total_applications > 0
        else 0.0
    )

    by_status = [
        {"status": status, "count": counts_by_status.get(status, 0)}
        for status in APPLICATION_STATUSES
    ]

    date_rows = db.session.execute(
        select(Application.applied_date, Application.created_at)
    ).all()
    period_counts: Counter[str] = Counter()
    for applied_date, created_at in date_rows:
        target_date = applied_date or (created_at.date() if created_at else None)
        if target_date is not None:
            period_counts[target_date.strftime("%Y-%m")] += 1

    timeline = [
        {"period": period, "count": period_counts[period]}
        for period in sorted(period_counts.keys())
    ]

    return {
        "summary": {
            "total_applications": total_applications,
            "total_interviews": total_interviews,
            "total_offers": total_offers,
            "total_rejections": total_rejections,
            "interview_conversion_rate": conversion_rate,
        },
        "by_status": by_status,
        "timeline": timeline,
    }
