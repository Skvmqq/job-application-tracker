import { useState } from 'react';
import StatusBadge from './StatusBadge';

function isSafeHttpUrl(rawUrl) {
  if (!rawUrl) return false;
  try {
    const parsed = new URL(rawUrl);
    return parsed.protocol === 'http:' || parsed.protocol === 'https:';
  } catch {
    return false;
  }
}

export default function ApplicationDetails({
  application,
  isLoading = false,
  isDeleting = false,
  error = null,
  onBack,
  onEdit,
  onDelete,
}) {
  const [confirmingDelete, setConfirmingDelete] = useState(false);

  if (isLoading && !application) {
    return (
      <section className="panel">
        <div className="empty-state">Loading application details...</div>
      </section>
    );
  }

  if (!application) {
    return (
      <section className="panel">
        {error && (
          <div className="alert alert-error" role="alert">
            {error}
          </div>
        )}
        <p>Application not found.</p>
        <button type="button" className="btn btn-secondary" onClick={onBack}>
          Back to Applications
        </button>
      </section>
    );
  }

  return (
    <section className="panel" aria-label="Application details">
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      <div className="details-header">
        <div>
          <button
            type="button"
            className="btn btn-ghost btn-sm back-link"
            onClick={onBack}
          >
            ← Back to Applications
          </button>
          <div className="details-title-row">
            <h2>{application.job_title}</h2>
            <StatusBadge status={application.status} />
          </div>
          <p className="panel-subtitle">{application.company_name}</p>
        </div>

        <div className="details-actions">
          <button
            type="button"
            className="btn btn-secondary"
            disabled={isDeleting}
            onClick={() => onEdit(application)}
          >
            Edit
          </button>
          {!confirmingDelete ? (
            <button
              type="button"
              className="btn btn-danger"
              disabled={isDeleting}
              onClick={() => setConfirmingDelete(true)}
            >
              Delete
            </button>
          ) : (
            <div className="confirm-delete">
              <button
                type="button"
                className="btn btn-danger"
                disabled={isDeleting}
                onClick={() => onDelete(application.id)}
              >
                {isDeleting ? 'Deleting...' : 'Confirm Delete'}
              </button>
              <button
                type="button"
                className="btn btn-ghost"
                disabled={isDeleting}
                onClick={() => setConfirmingDelete(false)}
              >
                Cancel
              </button>
            </div>
          )}
        </div>
      </div>

      <dl className="details-grid">
        <div>
          <dt>Location</dt>
          <dd>{application.location || '—'}</dd>
        </div>
        <div>
          <dt>Application Date</dt>
          <dd>{application.applied_date || 'Not applied yet'}</dd>
        </div>
        <div>
          <dt>Salary</dt>
          <dd>
            {application.salary != null
              ? `${Number(application.salary).toLocaleString()} ${application.currency || ''}`.trim()
              : '—'}
          </dd>
        </div>
        <div>
          <dt>Job Posting</dt>
          <dd>
            {isSafeHttpUrl(application.job_url) ? (
              <a
                href={application.job_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                Open Posting ↗
              </a>
            ) : (
              '—'
            )}
          </dd>
        </div>
        <div>
          <dt>Created</dt>
          <dd>
            {application.created_at
              ? new Date(application.created_at).toLocaleDateString()
              : '—'}
          </dd>
        </div>
        <div>
          <dt>Last Updated</dt>
          <dd>
            {application.updated_at
              ? new Date(application.updated_at).toLocaleDateString()
              : '—'}
          </dd>
        </div>
      </dl>

      <div className="details-notes">
        <h3>Notes</h3>
        <p>{application.notes || 'No notes recorded yet.'}</p>
      </div>
    </section>
  );
}
