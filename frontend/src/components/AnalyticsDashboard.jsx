import StatusBadge from './StatusBadge';

export default function AnalyticsDashboard({
  analytics,
  isLoading,
  error,
  onSelectStatus,
}) {
  if (isLoading && !analytics) {
    return (
      <section className="panel" aria-label="Dashboard analytics">
        <div className="empty-state">Loading analytics...</div>
      </section>
    );
  }

  if (error && !analytics) {
    return (
      <section className="panel" aria-label="Dashboard analytics">
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      </section>
    );
  }

  const summary = analytics?.summary || {
    total_applications: 0,
    total_interviews: 0,
    total_offers: 0,
    total_rejections: 0,
    interview_conversion_rate: 0,
  };
  const byStatus = analytics?.by_status || [];
  const timeline = analytics?.timeline || [];

  const maxStatusCount = Math.max(
    1,
    ...byStatus.map((item) => item.count)
  );
  const maxTimelineCount = Math.max(
    1,
    ...timeline.map((item) => item.count)
  );

  return (
    <div className="analytics-stack">
      <section className="panel" aria-label="Analytics overview">
        <div className="panel-header">
          <div>
            <h2>Dashboard Analytics</h2>
            <p className="panel-subtitle">
              Pipeline conversion, status distribution, and monthly application activity.
            </p>
          </div>
        </div>

        <div className="analytics-kpi-grid">
          <div className="kpi-card">
            <span className="summary-label">Total Applications</span>
            <strong className="summary-value">{summary.total_applications}</strong>
          </div>
          <div className="kpi-card">
            <span className="summary-label">Interviews</span>
            <strong className="summary-value">{summary.total_interviews}</strong>
          </div>
          <div className="kpi-card">
            <span className="summary-label">Offers</span>
            <strong className="summary-value">{summary.total_offers}</strong>
          </div>
          <div className="kpi-card">
            <span className="summary-label">Rejections</span>
            <strong className="summary-value">{summary.total_rejections}</strong>
          </div>
          <div className="kpi-card">
            <span className="summary-label">Interview Conversion</span>
            <strong className="summary-value">
              {summary.interview_conversion_rate}%
            </strong>
            <small className="kpi-hint">Interview + Offer / Total</small>
          </div>
        </div>
      </section>

      <div className="analytics-two-col">
        <section className="panel" aria-label="Applications by status">
          <div className="panel-header">
            <h3>Applications by Status</h3>
            <p className="panel-subtitle">
              Click a status row to filter the applications list.
            </p>
          </div>

          <div className="bar-list">
            {byStatus.map((item) => {
              const widthPct =
                summary.total_applications > 0
                  ? Math.round((item.count / maxStatusCount) * 100)
                  : 0;
              return (
                <button
                  key={item.status}
                  type="button"
                  className="bar-row-button"
                  onClick={() => onSelectStatus(item.status)}
                >
                  <div className="bar-row-meta">
                    <StatusBadge status={item.status} />
                    <span className="bar-count">{item.count}</span>
                  </div>
                  <div className="bar-track">
                    <div
                      className="bar-fill"
                      style={{ width: `${widthPct}%` }}
                    />
                  </div>
                </button>
              );
            })}
          </div>
        </section>

        <section className="panel" aria-label="Applications over time">
          <div className="panel-header">
            <h3>Applications Over Time</h3>
            <p className="panel-subtitle">Monthly application volume.</p>
          </div>

          {timeline.length === 0 ? (
            <div className="empty-state">
              Add applications to see your monthly timeline.
            </div>
          ) : (
            <div className="bar-list">
              {timeline.map((item) => {
                const widthPct = Math.round(
                  (item.count / maxTimelineCount) * 100
                );
                return (
                  <div key={item.period} className="bar-row">
                    <div className="bar-row-meta">
                      <span className="timeline-period">{item.period}</span>
                      <span className="bar-count">{item.count}</span>
                    </div>
                    <div className="bar-track">
                      <div
                        className="bar-fill bar-fill-timeline"
                        style={{ width: `${widthPct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
