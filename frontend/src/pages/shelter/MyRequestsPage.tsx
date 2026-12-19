import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { PlusCircle, Sparkles, XCircle } from 'lucide-react';
import { api } from '../../services/api';
import { ShelterRequest } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDate } from '../../utils/formatters';

export const MyRequestsPage: React.FC = () => {
  const [requests, setRequests] = useState<ShelterRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.myRequests('?limit=50');
      setRequests(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleRunMatch = async (requestId: string) => {
    setMessage(null);
    const res = await api.runMatching({ request_id: requestId });
    setMessage(
      res.matches_created > 0
        ? `Matched ${res.total_units_allocated} item(s) across ${res.matches_created} donation(s).`
        : 'No compatible open donations currently available.'
    );
    await load();
  };

  const handleCancel = async (requestId: string) => {
    setMessage(null);
    try {
      await api.cancelRequest(requestId);
      setMessage('Request cancelled.');
      await load();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Unable to cancel request');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">My Supply Requests</h1>
          <p className="text-sm text-slate-600">Monitor fulfillment progress and trigger matching checks.</p>
        </div>
        <Link to="/shelter/requests/new" className="btn-primary">
          <PlusCircle className="h-4 w-4" />
          New Request
        </Link>
      </div>

      {message && (
        <div className="rounded-xl border border-ice-300 bg-ice-50 px-4 py-3 text-sm font-semibold text-navy-900">
          {message}
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : requests.length === 0 ? (
        <EmptyState
          title="No requests yet"
          description="Submit your shelter's winter needs to connect with donors."
          action={<Link to="/shelter/requests/new" className="btn-primary">Create Request</Link>}
        />
      ) : (
        <div className="grid gap-4">
          {requests.map((r) => {
            const fulfilled = r.requested_quantity - r.remaining_quantity;
            const pct = r.requested_quantity > 0 ? Math.round((fulfilled / r.requested_quantity) * 100) : 0;
            return (
              <div key={r.request_id} className="card space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-base font-bold text-navy-900">
                        {r.requested_quantity} {r.category}
                      </h3>
                      <StatusBadge value={r.urgency} />
                      <StatusBadge value={r.status} />
                    </div>
                    <p className="mt-0.5 text-xs text-slate-500">
                      {r.delivery_location} · Created {formatDate(r.created_at)}
                    </p>
                  </div>

                  <div className="flex items-center gap-2">
                    {r.remaining_quantity > 0 && r.status !== 'Cancelled' && (
                      <button
                        type="button"
                        onClick={() => handleRunMatch(r.request_id)}
                        className="btn-outline px-3 py-1.5 text-xs"
                      >
                        <Sparkles className="h-3.5 w-3.5 text-warm-600" />
                        Run Match
                      </button>
                    )}
                    {r.status === 'Pending' && (
                      <button
                        type="button"
                        onClick={() => handleCancel(r.request_id)}
                        className="rounded-xl border border-rose-200 px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-50"
                      >
                        <XCircle className="mr-1 inline h-3.5 w-3.5" />
                        Cancel
                      </button>
                    )}
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-600">
                    <span>Allocated: {fulfilled} of {r.requested_quantity}</span>
                    <span>{pct}% matched</span>
                  </div>
                  <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-slate-100">
                    <div className="h-full rounded-full bg-warm-600 transition-all" style={{ width: `${pct}%` }} />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
