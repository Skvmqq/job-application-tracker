import { STATUS_BADGE_CLASS } from '../constants/applicationStatuses';

export default function StatusBadge({ status }) {
  const badgeClass = STATUS_BADGE_CLASS[status] || 'badge-saved';
  return <span className={`status-badge ${badgeClass}`}>{status}</span>;
}
