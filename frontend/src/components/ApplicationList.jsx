import { APPLICATION_STATUSES } from '../constants/applicationStatuses';
import StatusBadge from './StatusBadge';

export default function ApplicationList({
  applications,
  pagination,
  searchQuery,
  statusFilter,
  sortOrder,
  isLoading,
  error,
  onSearchChange,
  onStatusFilterChange,
  onSortOrderChange,
  onPageChange,
  onRetry,
  onSelectApplication,
  onEditApplication,
}) {
  return (
    <section className="panel" aria-label="Applications list">
      <div className="panel-header">
        <div>
          <h2>Applications</h2>
          <p className="panel-subtitle">
            Search, filter by status, and sort by application date.
          </p>
        </div>
      </div>

      <div className="toolbar">
        <div className="toolbar-field toolbar-search">
          <label htmlFor="search-input" className="sr-only">
            Search applications
          </label>
          <input
            id="search-input"
            type="search"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Search by company, job title, location, or notes..."
          />
        </div>

        <div className="toolbar-field">
          <label htmlFor="status-filter">Status</label>
          <select
            id="status-filter"
            value={statusFilter}
            onChange={(e) => onStatusFilterChange(e.target.value)}
          >
            <option value="">All Statuses</option>
            {APPLICATION_STATUSES.map((status) => (
              <option key={status} value={status}>
                {status}
              </option>
            ))}
          </select>
        </div>

        <div className="toolbar-field">
          <label htmlFor="sort-order">Applied Date</label>
          <select
            id="sort-order"
            value={sortOrder}
            onChange={(e) => onSortOrderChange(e.target.value)}
          >
            <option value="desc">Newest First</option>
            <option value="asc">Oldest First</option>
          </select>
        </div>
      </div>

      {error && (
        <div className="alert alert-error alert-with-action" role="alert">
          <span>{error}</span>
          {onRetry && (
            <button type="button" className="btn btn-secondary btn-sm" onClick={onRetry}>
              Retry
            </button>
          )}
        </div>
      )}

      {isLoading ? (
        <div className="empty-state">Loading applications...</div>
      ) : applications.length === 0 ? (
        <div className="empty-state">
          No applications found. Click &ldquo;+ Add Application&rdquo; to create one.
        </div>
      ) : (
        <>
          <div className="table-wrapper">
            <table className="applications-table">
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Job Title</th>
                  <th>Location</th>
                  <th>Status</th>
                  <th>Applied Date</th>
                  <th>Salary</th>
                  <th className="actions-col">Actions</th>
                </tr>
              </thead>
              <tbody>
                {applications.map((app) => (
                  <tr key={app.id}>
                    <td>
                      <button
                        type="button"
                        className="link-button"
                        onClick={() => onSelectApplication(app.id)}
                      >
                        {app.company_name}
                      </button>
                    </td>
                    <td>{app.job_title}</td>
                    <td>{app.location || '—'}</td>
                    <td>
                      <StatusBadge status={app.status} />
                    </td>
                    <td>{app.applied_date || 'Not applied'}</td>
                    <td>
                      {app.salary != null
                        ? `${Number(app.salary).toLocaleString()} ${app.currency || ''}`.trim()
                        : '—'}
                    </td>
                    <td className="actions-col">
                      <div className="row-actions">
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => onSelectApplication(app.id)}
                        >
                          View
                        </button>
                        <button
                          type="button"
                          className="btn btn-ghost btn-sm"
                          onClick={() => onEditApplication(app)}
                        >
                          Edit
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {pagination && pagination.pages > 1 && (
            <div className="pagination-bar">
              <span className="pagination-info">
                Page {pagination.page} of {pagination.pages} ({pagination.total} total)
              </span>
              <div className="pagination-actions">
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={pagination.page <= 1}
                  onClick={() => onPageChange(pagination.page - 1)}
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={pagination.page >= pagination.pages}
                  onClick={() => onPageChange(pagination.page + 1)}
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </section>
  );
}
