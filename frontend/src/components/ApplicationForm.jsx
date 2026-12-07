import { useState } from 'react';
import { APPLICATION_STATUSES } from '../constants/applicationStatuses';

const EMPTY_FORM = {
  company_name: '',
  job_title: '',
  location: '',
  job_url: '',
  applied_date: '',
  salary: '',
  currency: 'USD',
  status: 'Saved',
  notes: '',
};

function toInitialState(initialValues) {
  if (!initialValues) {
    return EMPTY_FORM;
  }
  return {
    company_name: initialValues.company_name || '',
    job_title: initialValues.job_title || '',
    location: initialValues.location || '',
    job_url: initialValues.job_url || '',
    applied_date: initialValues.applied_date || '',
    salary: initialValues.salary != null ? String(initialValues.salary) : '',
    currency: initialValues.currency || 'USD',
    status: initialValues.status || 'Saved',
    notes: initialValues.notes || '',
  };
}

function validateForm(values) {
  const errors = {};

  if (!values.company_name.trim()) {
    errors.company_name = 'Company name is required.';
  }
  if (!values.job_title.trim()) {
    errors.job_title = 'Job title is required.';
  }
  if (values.job_url.trim()) {
    try {
      const parsed = new URL(values.job_url.trim());
      if (!['http:', 'https:'].includes(parsed.protocol)) {
        errors.job_url = 'Job URL must start with http:// or https://.';
      }
    } catch {
      errors.job_url = 'Please enter a valid URL (e.g. https://example.com/job).';
    }
  }
  if (values.salary.trim() !== '') {
    const num = Number(values.salary);
    if (Number.isNaN(num) || num < 0) {
      errors.salary = 'Salary must be a non-negative number.';
    }
  }

  return errors;
}

export default function ApplicationForm({
  initialValues = null,
  isSubmitting = false,
  submitError = null,
  onSubmit,
  onCancel,
}) {
  const [values, setValues] = useState(() => toInitialState(initialValues));
  const [fieldErrors, setFieldErrors] = useState({});

  const isEditing = Boolean(initialValues);

  function handleChange(event) {
    const { name, value } = event.target;
    setValues((prev) => ({ ...prev, [name]: value }));
    if (fieldErrors[name]) {
      setFieldErrors((prev) => ({ ...prev, [name]: undefined }));
    }
  }

  function handleSubmit(event) {
    event.preventDefault();
    const errors = validateForm(values);
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      return;
    }

    const payload = {
      company_name: values.company_name.trim(),
      job_title: values.job_title.trim(),
      location: values.location.trim() || null,
      job_url: values.job_url.trim() || null,
      applied_date: values.applied_date || null,
      salary: values.salary.trim() !== '' ? Number(values.salary) : null,
      currency: values.salary.trim() !== '' ? values.currency.trim() || null : null,
      status: values.status,
      notes: values.notes.trim() || null,
    };

    onSubmit(payload);
  }

  return (
    <section className="panel" aria-label="Application form">
      <div className="panel-header">
        <div>
          <h2>{isEditing ? 'Edit Application' : 'Add Job Application'}</h2>
          <p className="panel-subtitle">
            Fields marked with * are required.
          </p>
        </div>
      </div>

      {submitError && (
        <div className="alert alert-error" role="alert">
          {submitError}
        </div>
      )}

      <form className="app-form" onSubmit={handleSubmit} noValidate>
        <div className="form-grid">
          <div className="form-field">
            <label htmlFor="company_name">Company Name *</label>
            <input
              id="company_name"
              name="company_name"
              type="text"
              value={values.company_name}
              onChange={handleChange}
              placeholder="e.g. Google"
              required
            />
            {fieldErrors.company_name && (
              <span className="field-error">{fieldErrors.company_name}</span>
            )}
          </div>

          <div className="form-field">
            <label htmlFor="job_title">Job Title *</label>
            <input
              id="job_title"
              name="job_title"
              type="text"
              value={values.job_title}
              onChange={handleChange}
              placeholder="e.g. Data Engineer"
              required
            />
            {fieldErrors.job_title && (
              <span className="field-error">{fieldErrors.job_title}</span>
            )}
          </div>

          <div className="form-field">
            <label htmlFor="status">Status *</label>
            <select
              id="status"
              name="status"
              value={values.status}
              onChange={handleChange}
            >
              {APPLICATION_STATUSES.map((status) => (
                <option key={status} value={status}>
                  {status}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="applied_date">Application Date</label>
            <input
              id="applied_date"
              name="applied_date"
              type="date"
              value={values.applied_date}
              onChange={handleChange}
            />
          </div>

          <div className="form-field">
            <label htmlFor="location">Job Location</label>
            <input
              id="location"
              name="location"
              type="text"
              value={values.location}
              onChange={handleChange}
              placeholder="e.g. Remote, Budapest"
            />
          </div>

          <div className="form-field">
            <label htmlFor="job_url">Job Posting URL</label>
            <input
              id="job_url"
              name="job_url"
              type="url"
              value={values.job_url}
              onChange={handleChange}
              placeholder="https://example.com/job"
            />
            {fieldErrors.job_url && (
              <span className="field-error">{fieldErrors.job_url}</span>
            )}
          </div>

          <div className="form-field">
            <label htmlFor="salary">Salary (Optional)</label>
            <input
              id="salary"
              name="salary"
              type="number"
              min="0"
              step="0.01"
              value={values.salary}
              onChange={handleChange}
              placeholder="e.g. 120000"
            />
            {fieldErrors.salary && (
              <span className="field-error">{fieldErrors.salary}</span>
            )}
          </div>

          <div className="form-field">
            <label htmlFor="currency">Currency (Optional)</label>
            <input
              id="currency"
              name="currency"
              type="text"
              maxLength={10}
              value={values.currency}
              onChange={handleChange}
              placeholder="USD, EUR, GBP"
            />
          </div>
        </div>

        <div className="form-field">
          <label htmlFor="notes">Notes</label>
          <textarea
            id="notes"
            name="notes"
            rows={4}
            value={values.notes}
            onChange={handleChange}
            placeholder="Recruiter contact, referral details, key requirements..."
          />
        </div>

        <div className="form-actions">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={onCancel}
            disabled={isSubmitting}
          >
            Cancel
          </button>
          <button
            type="submit"
            className="btn btn-primary"
            disabled={isSubmitting}
          >
            {isSubmitting
              ? 'Saving...'
              : isEditing
                ? 'Save Changes'
                : 'Add Application'}
          </button>
        </div>
      </form>
    </section>
  );
}
