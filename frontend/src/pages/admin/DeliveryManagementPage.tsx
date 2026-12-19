import React, { useEffect, useState } from 'react';
import { api } from '../../services/api';
import { MatchRecord } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { TrackingTimeline } from '../../components/TrackingTimeline';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDateTime } from '../../utils/formatters';

export const DeliveryManagementPage: React.FC = () => {
  const [deliveries, setDeliveries] = useState<MatchRecord[]>([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const qs = statusFilter ? `?status=${encodeURIComponent(statusFilter)}&limit=100` : '?limit=100';
    api
      .adminDeliveries(qs)
      .then((res) => setDeliveries(res.items))
      .finally(() => setLoading(false));
  }, [statusFilter]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">Delivery Management</h1>
          <p className="text-sm text-slate-600">Inspect every matched allocation, volunteer transit, and delivery proof.</p>
        </div>
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="input-field w-auto">
          <option value="">All Statuses</option>
          <option value="Matched">Matched</option>
          <option value="Pickup Assigned">Pickup Assigned</option>
          <option value="Collected">Collected</option>
          <option value="In Transit">In Transit</option>
          <option value="Delivered">Delivered</option>
          <option value="Cancelled">Cancelled</option>
        </select>
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : deliveries.length === 0 ? (
        <EmptyState title="No deliveries match this filter" description="Select another status filter above." />
      ) : (
        <div className="space-y-4">
          {deliveries.map((m) => (
            <div key={m.match_id} className="card space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h3 className="text-base font-bold text-navy-900">
                    {m.allocated_quantity} {m.category} · {m.donor_name} → {m.shelter_name}
                  </h3>
                  <p className="text-xs text-slate-500">
                    {m.pickup_city} → {m.delivery_city} · Volunteer: {m.volunteer_name || 'Unassigned'} ·{' '}
                    {formatDateTime(m.created_at)}
                  </p>
                </div>
                <StatusBadge value={m.status} />
              </div>

              <TrackingTimeline status={m.status} shelterConfirmed={m.shelter_confirmed} />

              {m.assignment?.proof_image_url && (
                <div>
                  <p className="mb-1 text-xs font-semibold text-slate-600">Uploaded Delivery Proof:</p>
                  <img
                    src={m.assignment.proof_image_url}
                    alt="Delivery proof"
                    className="h-32 rounded-xl border border-slate-200 object-cover"
                  />
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
