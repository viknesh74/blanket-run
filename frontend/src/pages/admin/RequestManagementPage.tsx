import React, { useEffect, useState } from 'react';
import { Sparkles, XCircle } from 'lucide-react';
import { api } from '../../services/api';
import { ShelterRequest } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDate } from '../../utils/formatters';

export const RequestManagementPage: React.FC = () => {
  const [items, setItems] = useState<ShelterRequest[]>([]);
  const [urgency, setUrgency] = useState('');
  const [loading, setLoading] = useState(true);
  const [feedback, setFeedback] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const qs = urgency ? `?urgency=${encodeURIComponent(urgency)}&limit=100` : '?limit=100';
      const res = await api.adminRequests(qs);
      setItems(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [urgency]);

  const handleMatch = async (requestId: string) => {
    const res = await api.runMatching({ request_id: requestId });
    setFeedback(`Matched ${res.total_units_allocated} unit(s) for request ${requestId}.`);
    await load();
  };

  const handleCancel = async (requestId: string) => {
    try {
      await api.cancelRequest(requestId);
      setFeedback(`Request ${requestId} cancelled.`);
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'Unable to cancel request');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">Request Management</h1>
          <p className="text-sm text-slate-600">Monitor shelter requests by urgency and coordinate matching.</p>
        </div>
        <select value={urgency} onChange={(e) => setUrgency(e.target.value)} className="input-field w-auto">
          <option value="">All Urgencies</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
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
                <th className="px-5 py-3.5">Shelter &amp; Category</th>
                <th className="px-5 py-3.5">Urgency</th>
                <th className="px-5 py-3.5">Remaining / Needed</th>
                <th className="px-5 py-3.5">City</th>
                <th className="px-5 py-3.5">Status</th>
                <th className="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {items.map((r) => (
                <tr key={r.request_id} className="hover:bg-slate-50/70">
                  <td className="px-5 py-3.5">
                    <p className="font-bold text-navy-900">{r.shelter_name || r.shelter_id}</p>
                    <p className="text-xs text-slate-500">{r.category} · {formatDate(r.created_at)}</p>
                  </td>
                  <td className="px-5 py-3.5"><StatusBadge value={r.urgency} /></td>
                  <td className="px-5 py-3.5 font-semibold text-navy-900">
                    {r.remaining_quantity} / {r.requested_quantity}
                  </td>
                  <td className="px-5 py-3.5 text-slate-600">{r.delivery_city || '—'}</td>
                  <td className="px-5 py-3.5"><StatusBadge value={r.status} /></td>
                  <td className="px-5 py-3.5 text-right">
                    <div className="inline-flex items-center gap-2">
                      {r.remaining_quantity > 0 && r.status !== 'Cancelled' && (
                        <button
                          type="button"
                          onClick={() => handleMatch(r.request_id)}
                          className="btn-outline px-2.5 py-1 text-xs"
                        >
                          <Sparkles className="h-3.5 w-3.5 text-warm-600" />
                          Match
                        </button>
                      )}
                      {r.status === 'Pending' && (
                        <button
                          type="button"
                          onClick={() => handleCancel(r.request_id)}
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
