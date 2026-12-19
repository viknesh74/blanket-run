import React from 'react';

const STYLE_MAP: Record<string, string> = {
  Pending: 'bg-slate-100 text-slate-700 border-slate-200',
  'Partially Fulfilled': 'bg-amber-50 text-amber-800 border-amber-200',
  Matched: 'bg-ice-100 text-navy-800 border-ice-300',
  'Pickup Assigned': 'bg-indigo-50 text-indigo-800 border-indigo-200',
  Collected: 'bg-sky-50 text-sky-800 border-sky-200',
  'In Transit': 'bg-warm-50 text-warm-700 border-warm-500/30',
  Delivered: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  Fulfilled: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  Cancelled: 'bg-rose-50 text-rose-700 border-rose-200',
  // Urgency
  critical: 'bg-rose-100 text-rose-800 border-rose-200',
  high: 'bg-warm-100 text-warm-700 border-warm-500/30',
  medium: 'bg-ice-100 text-navy-800 border-ice-300',
  low: 'bg-slate-100 text-slate-700 border-slate-200',
  // Verification & Account
  verified: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  pending: 'bg-amber-50 text-amber-800 border-amber-200',
  rejected: 'bg-rose-50 text-rose-700 border-rose-200',
  active: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  suspended: 'bg-rose-50 text-rose-700 border-rose-200',
  // Delivery sub-statuses
  assigned: 'bg-indigo-50 text-indigo-800 border-indigo-200',
  collected: 'bg-sky-50 text-sky-800 border-sky-200',
  in_transit: 'bg-warm-50 text-warm-700 border-warm-500/30',
  delivered: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  confirmed: 'bg-emerald-100 text-emerald-900 border-emerald-300',
};

const LABEL_MAP: Record<string, string> = {
  critical: 'Critical',
  high: 'High',
  medium: 'Medium',
  low: 'Low',
  verified: 'Verified NGO',
  pending: 'Pending',
  rejected: 'Rejected',
  active: 'Active',
  suspended: 'Suspended',
  assigned: 'Assigned',
  collected: 'Collected',
  in_transit: 'In Transit',
  delivered: 'Delivered',
  confirmed: 'Confirmed',
};

export const StatusBadge: React.FC<{ value?: string | null; className?: string }> = ({
  value,
  className = '',
}) => {
  const key = value || 'Pending';
  const style = STYLE_MAP[key] || 'bg-slate-100 text-slate-700 border-slate-200';
  const label = LABEL_MAP[key] || key;
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${style} ${className}`}
    >
      {label}
    </span>
  );
};
