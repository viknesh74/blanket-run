import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Eye, PackagePlus, Sparkles, XCircle } from 'lucide-react';
import { api } from '../../services/api';
import { Donation } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDate, ITEM_CATEGORIES } from '../../utils/formatters';

export const MyDonationsPage: React.FC = () => {
  const [items, setItems] = useState<Donation[]>([]);
  const [loading, setLoading] = useState(true);
  const [categoryFilter, setCategoryFilter] = useState('');
  const [feedback, setFeedback] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const qs = categoryFilter ? `?category=${encodeURIComponent(categoryFilter)}` : '';
      const res = await api.myDonations(qs);
      setItems(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [categoryFilter]);

  const handleAutoMatch = async (donationId: string) => {
    setFeedback(null);
    const res = await api.runMatching({ donation_id: donationId });
    setFeedback(
      res.matches_created > 0
        ? `Matched ${res.total_units_allocated} item(s) across ${res.matches_created} shelter request(s).`
        : 'No compatible open shelter requests right now — your donation remains active.'
    );
    await load();
  };

  const handleCancel = async (donationId: string) => {
    setFeedback(null);
    try {
      await api.cancelDonation(donationId);
      setFeedback('Donation cancelled cleanly.');
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'Could not cancel donation');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">My Donations</h1>
          <p className="text-sm text-slate-600">Manage pledges, remaining inventory, and shelter allocations.</p>
        </div>
        <div className="flex items-center gap-3">
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="input-field w-auto"
          >
            <option value="">All Categories</option>
            {ITEM_CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          <Link to="/donor/donate" className="btn-primary">
            <PackagePlus className="h-4 w-4" />
            New Donation
          </Link>
        </div>
      </div>

      {feedback && (
        <div className="rounded-xl border border-ice-300 bg-ice-50 px-4 py-3 text-sm font-semibold text-navy-900">
          {feedback}
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : items.length === 0 ? (
        <EmptyState
          title="No donations found"
          description="You haven't created a donation matching this filter yet."
          action={<Link to="/donor/donate" className="btn-primary">Create Donation</Link>}
        />
      ) : (
        <div className="grid gap-4">
          {items.map((d) => (
            <div key={d.donation_id} className="card flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2.5">
                  <h3 className="text-base font-bold text-navy-900">
                    {d.quantity} {d.category}
                  </h3>
                  <StatusBadge value={d.status} />
                  {d.is_completed && (
                    <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-bold text-emerald-800">
                      Completed
                    </span>
                  )}
                </div>
                <p className="text-xs text-slate-600">
                  Condition: {d.condition} · Available: <strong>{d.available_quantity}</strong> of {d.quantity} ·{' '}
                  {d.pickup_city || d.pickup_location} · {formatDate(d.created_at)}
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                {d.available_quantity > 0 && d.status !== 'Cancelled' && (
                  <button
                    type="button"
                    onClick={() => handleAutoMatch(d.donation_id)}
                    className="btn-outline px-3 py-1.5 text-xs"
                  >
                    <Sparkles className="h-3.5 w-3.5 text-warm-600" />
                    Find Match
                  </button>
                )}
                <Link to={`/donor/donations/${d.donation_id}`} className="btn-secondary px-3 py-1.5 text-xs">
                  <Eye className="h-3.5 w-3.5" />
                  Details
                </Link>
                {d.status === 'Pending' && (
                  <button
                    type="button"
                    onClick={() => handleCancel(d.donation_id)}
                    className="rounded-xl border border-rose-200 px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-50"
                  >
                    <XCircle className="inline h-3.5 w-3.5 mr-1" />
                    Cancel
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
