import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../../services/api';
import { Donation } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { TrackingTimeline } from '../../components/TrackingTimeline';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';

export const DonationTrackingPage: React.FC = () => {
  const [donations, setDonations] = useState<Donation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .myDonations('?limit=50')
      .then((res) => setDonations(res.items))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner message="Loading live tracking status..." />;

  const activeDonations = donations.filter((d) => d.status !== 'Cancelled');

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Donation Tracking</h1>
        <p className="text-sm text-slate-600">
          Real-time pickup, transit, and shelter delivery status for every pledge.
        </p>
      </div>

      {activeDonations.length === 0 ? (
        <EmptyState
          title="Nothing to track yet"
          description="Once you register a donation, every match and volunteer milestone appears here."
          action={<Link to="/donor/donate" className="btn-primary">Donate Now</Link>}
        />
      ) : (
        <div className="space-y-5">
          {activeDonations.map((d) => (
            <div key={d.donation_id} className="card space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-base font-bold text-navy-900">
                    {d.quantity} {d.category} ({d.available_quantity} unallocated)
                  </h2>
                  <p className="text-xs text-slate-500">Donation ID: {d.donation_id}</p>
                </div>
                <StatusBadge value={d.status} />
              </div>

              {!d.matches || d.matches.length === 0 ? (
                <TrackingTimeline status={d.status} />
              ) : (
                <div className="space-y-4 border-t border-slate-100 pt-4">
                  {d.matches.map((m) => (
                    <div key={m.match_id} className="rounded-xl bg-slate-50 p-4 space-y-3">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <p className="text-xs font-bold text-navy-900">
                          Batch {m.match_id} · {m.allocated_quantity} {m.category}
                        </p>
                        <StatusBadge value={m.status} />
                      </div>
                      <TrackingTimeline status={m.status} shelterConfirmed={m.shelter_confirmed} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
