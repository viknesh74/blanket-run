import React, { useEffect, useState } from 'react';
import { Sparkles, XCircle } from 'lucide-react';
import { api } from '../../services/api';
import { Donation } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDate, ITEM_CATEGORIES } from '../../utils/formatters';

export const DonationManagementPage: React.FC = () => {
  const [items, setItems] = useState<Donation[]>([]);
  const [category, setCategory] = useState('');
  const [loading, setLoading] = useState(true);
  const [feedback, setFeedback] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const qs = category ? `?category=${encodeURIComponent(category)}&limit=100` : '?limit=100';
      const res = await api.adminDonations(qs);
      setItems(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [category]);

  const handleMatch = async (donationId: string) => {
    const res = await api.runMatching({ donation_id: donationId });
    setFeedback(`Allocated ${res.total_units_allocated} unit(s) across ${res.matches_created} match(es).`);
    await load();
  };

  const handleCancel = async (donationId: string) => {
    try {
      await api.cancelDonation(donationId);
      setFeedback(`Donation ${donationId} cancelled.`);
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'Unable to cancel donation');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">Donation Management</h1>
          <p className="text-sm text-slate-600">Inspect, match, and moderate all platform donations.</p>
        </div>
        <select value={category} onChange={(e) => setCategory(e.target.value)} className="input-field w-auto">
          <option value="">All Categories</option>
          {ITEM_CATEGORIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      </div>

      {feedback && (
        <div className="rounded-xl border border-ice-300 bg-ice-50 px-4 py-3 text-sm font-semibold text-navy-900">
          {feedback}
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : (
        <div className="card overflow-x-auto p-0">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs font-bold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-5 py-3.5">Donation</th>
                <th className="px-5 py-3.5">Donor</th>
                <th className="px-5 py-3.5">Qty (Avail / Total)</th>
                <th className="px-5 py-3.5">City</th>
                <th className="px-5 py-3.5">Status</th>
                <th className="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {items.map((d) => (
                <tr key={d.donation_id} className="hover:bg-slate-50/70">
                  <td className="px-5 py-3.5">
                    <p className="font-bold text-navy-900">{d.category}</p>
                    <p className="text-xs text-slate-500">{d.condition} · {formatDate(d.created_at)}</p>
                  </td>
                  <td className="px-5 py-3.5 text-slate-700">{d.donor_name || d.donor_id}</td>
                  <td className="px-5 py-3.5 font-semibold text-navy-900">
                    {d.available_quantity} / {d.quantity}
                  </td>
                  <td className="px-5 py-3.5 text-slate-600">{d.pickup_city || '—'}</td>
                  <td className="px-5 py-3.5"><StatusBadge value={d.status} /></td>
                  <td className="px-5 py-3.5 text-right">
                    <div className="inline-flex items-center gap-2">
                      {d.available_quantity > 0 && d.status !== 'Cancelled' && (
                        <button
                          type="button"
                          onClick={() => handleMatch(d.donation_id)}
                          className="btn-outline px-2.5 py-1 text-xs"
                        >
                          <Sparkles className="h-3.5 w-3.5 text-warm-600" />
                          Match
                        </button>
                      )}
                      {d.status === 'Pending' && (
                        <button
                          type="button"
                          onClick={() => handleCancel(d.donation_id)}
                          className="rounded-xl border border-rose-200 px-2.5 py-1 text-xs font-semibold text-rose-700 hover:bg-rose-50"
                        >
                          <XCircle className="mr-1 inline h-3.5 w-3.5" />
                          Cancel
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
