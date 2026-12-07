export default function Layout({
  activeView,
  summary,
  apiStatus,
  onNavigate,
  onNewApplication,
  children,
}) {
  const statusLabel =
    apiStatus === 'connected'
      ? 'API Connected'
      : apiStatus === 'error'
        ? 'API Unavailable'
        : 'Connecting...';

  const statusClass =
    apiStatus === 'connected'
      ? 'mode-pill mode-pill-ok'
      : apiStatus === 'error'
        ? 'mode-pill mode-pill-error'
        : 'mode-pill';

  return (
    <div className="app-shell">
      <header className="top-bar">
        <div className="top-bar-inner">
          <button
            type="button"
            className="brand-button"
            onClick={() => onNavigate('list')}
          >
            <span className="brand-mark">JT</span>
            <span>
              <strong>Job Application Tracker</strong>
              <small>Personal Pipeline Workspace</small>
            </span>
          </button>

          <nav className="top-nav" aria-label="Primary navigation">
            <button
              type="button"
              className={`nav-tab ${activeView !== 'analytics' ? 'nav-tab-active' : ''}`}
              onClick={() => onNavigate('list')}
            >
              Applications
            </button>
            <button
              type="button"
              className={`nav-tab ${activeView === 'analytics' ? 'nav-tab-active' : ''}`}
              onClick={() => onNavigate('analytics')}
            >
              Analytics
            </button>
          </nav>

          <div className="top-bar-actions">
            <span className={statusClass}>{statusLabel}</span>
            <button
              type="button"
              className="btn btn-primary"
              onClick={onNewApplication}
            >
              + Add Application
            </button>
          </div>
        </div>
      </header>

      <main className="main-content">
        <section className="summary-strip" aria-label="Quick summary">
          <div className="summary-card">
            <span className="summary-label">Total Applications</span>
            <strong className="summary-value">
              {summary?.total_applications ?? 0}
            </strong>
          </div>
          <div className="summary-card">
            <span className="summary-label">Interviews</span>
            <strong className="summary-value">
              {summary?.total_interviews ?? 0}
            </strong>
          </div>
          <div className="summary-card">
            <span className="summary-label">Offers</span>
            <strong className="summary-value">
              {summary?.total_offers ?? 0}
            </strong>
          </div>
        </section>

        {children}
      </main>
    </div>
  );
}
