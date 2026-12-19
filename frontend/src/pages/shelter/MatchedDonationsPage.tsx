import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../../services/api';
import { MatchRecord } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { TrackingTimeline } from '../../components/TrackingTimeline';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';

export const MatchedDonationsPage: React.FC = () => {
  const [matches, setMatches] = useState<MatchRecord[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .shelterMatches()
      .then((res) => setMatches(res.items))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Matched Donations</h1>
        <p className="text-sm text-slate-600">Track incoming donations assigned to your shelter requests.</p>
      </div>

      {matches.length === 0 ? (
        <EmptyState
          title="No matched donations yet"
          description="Once donors register supplies matching your requests, incoming deliveries appear here."
          action={<Link to="/shelter/requests" className="btn-primary">View My Requests</Link>}
        />
      ) : (
        <div className="space-y-4">
          {matches.map((m) => (
            <div key={m.match_id} className="card space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h3 className="text-base font-bold text-navy-900">
                    {m.allocated_quantity} {m.category}{' '}
                    <span className="font-normal text-slate-500">({m.condition || 'Standard'})</span>
                  </h3>
                  <p className="text-xs text-slate-500">
                    From {m.pickup_area || 'Local Donor'} · Volunteer: {m.volunteer_name || 'Awaiting Volunteer'}
                  </p>
                </div>
                <StatusBadge value={m.status} />
              </div>

              <TrackingTimeline status={m.status} shelterConfirmed={m.shelter_confirmed} />

              {(m.status === 'Delivered' || m.status === 'In Transit') && !m.shelter_confirmed && (
                <div className="flex justify-end">
                  <Link to="/shelter/confirmations" className="btn-primary px-4 py-2 text-xs">
                    Go to Delivery Confirmation
                  </Link>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
