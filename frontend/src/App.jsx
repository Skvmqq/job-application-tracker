import { useCallback, useEffect, useState } from 'react';
import { applicationsApi } from './api/client';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import ApplicationDetails from './components/ApplicationDetails';
import ApplicationForm from './components/ApplicationForm';
import ApplicationList from './components/ApplicationList';
import Layout from './components/Layout';

function formatApiError(err, fallbackMessage) {
  if (err?.details && typeof err.details === 'object') {
    const detailText = Object.entries(err.details)
      .map(([field, message]) => `${field}: ${message}`)
      .join(' | ');
    if (detailText) {
      return `${err.message || fallbackMessage} (${detailText})`;
    }
  }
  return err?.message || fallbackMessage;
}

export default function App() {
  const [applications, setApplications] = useState([]);
  const [pagination, setPagination] = useState({
    page: 1,
    per_page: 20,
    total: 0,
    pages: 0,
  });
  const [analytics, setAnalytics] = useState(null);
  const [isLoadingAnalytics, setIsLoadingAnalytics] = useState(true);
  const [analyticsError, setAnalyticsError] = useState(null);

  const [view, setView] = useState('list');
  const [selectedApplication, setSelectedApplication] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [sortOrder, setSortOrder] = useState('desc');
  const [page, setPage] = useState(1);

  const [apiStatus, setApiStatus] = useState('connecting');
  const [isLoadingList, setIsLoadingList] = useState(true);
  const [listError, setListError] = useState(null);
  const [isLoadingDetails, setIsLoadingDetails] = useState(false);
  const [detailsError, setDetailsError] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [reloadTick, setReloadTick] = useState(0);

  const refreshData = useCallback(() => {
    setReloadTick((prev) => prev + 1);
  }, []);

  useEffect(() => {
    let cancelled = false;
    const timer = setTimeout(async () => {
      setIsLoadingList(true);
      setListError(null);
      try {
        const data = await applicationsApi.list({
          status: statusFilter,
          search: searchQuery.trim(),
          sort_by: 'applied_date',
          sort_order: sortOrder,
          page,
          per_page: 20,
        });
        if (!cancelled) {
          setApplications(data.items || []);
          setPagination(
            data.pagination || { page: 1, per_page: 20, total: 0, pages: 0 }
          );
          setApiStatus('connected');
        }
      } catch (err) {
        if (!cancelled) {
          setApiStatus('error');
          setListError(
            formatApiError(
              err,
              'Unable to reach the backend API. Make sure Flask is running.'
            )
          );
        }
      } finally {
        if (!cancelled) {
          setIsLoadingList(false);
        }
      }
    }, 200);

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [searchQuery, statusFilter, sortOrder, page, reloadTick]);

  useEffect(() => {
    let cancelled = false;
    async function loadAnalytics() {
      setIsLoadingAnalytics(true);
      setAnalyticsError(null);
      try {
        const data = await applicationsApi.getAnalytics();
        if (!cancelled) {
          setAnalytics(data);
          setApiStatus('connected');
        }
      } catch (err) {
        if (!cancelled) {
          setAnalyticsError(
            formatApiError(err, 'Unable to load dashboard analytics.')
          );
        }
      } finally {
        if (!cancelled) {
          setIsLoadingAnalytics(false);
        }
      }
    }

    loadAnalytics();
    return () => {
      cancelled = true;
    };
  }, [reloadTick]);

  function handleSearchChange(value) {
    setSearchQuery(value);
    setPage(1);
  }

  function handleStatusFilterChange(value) {
    setStatusFilter(value);
    setPage(1);
  }

  function handleSortOrderChange(value) {
    setSortOrder(value);
    setPage(1);
  }

  function handleSelectAnalyticsStatus(status) {
    setStatusFilter(status);
    setPage(1);
    setView('list');
  }

  async function handleSelectApplication(id) {
    const cached = applications.find((item) => item.id === id) || null;
    setSelectedApplication(cached);
    setDetailsError(null);
    setIsLoadingDetails(true);
    setView('details');

    try {
      const fresh = await applicationsApi.getById(id);
      setSelectedApplication(fresh);
      setApiStatus('connected');
    } catch (err) {
      setDetailsError(formatApiError(err, 'Failed to load application details.'));
    } finally {
      setIsLoadingDetails(false);
    }
  }

  function handleStartCreate() {
    setSelectedApplication(null);
    setSubmitError(null);
    setView('create');
  }

  function handleStartEdit(application) {
    setSelectedApplication(application);
    setSubmitError(null);
    setView('edit');
  }

  async function handleCreateSubmit(payload) {
    setIsSubmitting(true);
    setSubmitError(null);
    try {
      const created = await applicationsApi.create(payload);
      setSelectedApplication(created);
      setApiStatus('connected');
      refreshData();
      setView('details');
    } catch (err) {
      setSubmitError(formatApiError(err, 'Failed to create application.'));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleUpdateSubmit(payload) {
    if (!selectedApplication) return;
    setIsSubmitting(true);
    setSubmitError(null);
    try {
      const updated = await applicationsApi.update(
        selectedApplication.id,
        payload
      );
      setSelectedApplication(updated);
      setApiStatus('connected');
      refreshData();
      setView('details');
    } catch (err) {
      setSubmitError(formatApiError(err, 'Failed to update application.'));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDelete(id) {
    setIsDeleting(true);
    setDetailsError(null);
    try {
      await applicationsApi.remove(id);
      setSelectedApplication(null);
      setApiStatus('connected');
      refreshData();
      setView('list');
    } catch (err) {
      setDetailsError(formatApiError(err, 'Failed to delete application.'));
    } finally {
      setIsDeleting(false);
    }
  }

  return (
    <Layout
      activeView={view}
      summary={analytics?.summary}
      apiStatus={apiStatus}
      onNavigate={setView}
      onNewApplication={handleStartCreate}
    >
      {view === 'list' && (
        <ApplicationList
          applications={applications}
          pagination={pagination}
          searchQuery={searchQuery}
          statusFilter={statusFilter}
          sortOrder={sortOrder}
          isLoading={isLoadingList}
          error={listError}
          onSearchChange={handleSearchChange}
          onStatusFilterChange={handleStatusFilterChange}
          onSortOrderChange={handleSortOrderChange}
          onPageChange={setPage}
          onRetry={refreshData}
          onSelectApplication={handleSelectApplication}
          onEditApplication={handleStartEdit}
        />
      )}

      {view === 'analytics' && (
        <AnalyticsDashboard
          analytics={analytics}
          isLoading={isLoadingAnalytics}
          error={analyticsError}
          onSelectStatus={handleSelectAnalyticsStatus}
        />
      )}

      {view === 'create' && (
        <ApplicationForm
          isSubmitting={isSubmitting}
          submitError={submitError}
          onSubmit={handleCreateSubmit}
          onCancel={() => setView('list')}
        />
      )}

      {view === 'edit' && (
        <ApplicationForm
          key={selectedApplication?.id}
          initialValues={selectedApplication}
          isSubmitting={isSubmitting}
          submitError={submitError}
          onSubmit={handleUpdateSubmit}
          onCancel={() => setView(selectedApplication ? 'details' : 'list')}
        />
      )}

      {view === 'details' && (
        <ApplicationDetails
          application={selectedApplication}
          isLoading={isLoadingDetails}
          isDeleting={isDeleting}
          error={detailsError}
          onBack={() => setView('list')}
          onEdit={handleStartEdit}
          onDelete={handleDelete}
        />
      )}
    </Layout>
  );
}
