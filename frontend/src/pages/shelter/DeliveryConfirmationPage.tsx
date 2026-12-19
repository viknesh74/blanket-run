import React, { useEffect, useState } from 'react';
import { CheckCircle2 } from 'lucide-react';
import { api } from '../../services/api';
import { MatchRecord } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDateTime } from '../../utils/formatters';

export const DeliveryConfirmationPage: React.FC = () => {
  const [matches, setMatches] = useState<MatchRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.shelterMatches();
      setMatches(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleConfirm = async (matchId: string) => {
    setBusyId(matchId);
    setFeedback(null);
    try {
      await api.confirmShelterDelivery(matchId);
      setFeedback('Receipt confirmed! Donor and volunteer have been notified and statistics updated.');
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'Unable to confirm receipt');
    } finally {
      setBusyId(null);
    }
  };

  if (loading) return <LoadingSpinner />;

  const actionable = matches.filter(
    (m) => (m.status === 'Delivered' || m.status === 'In Transit') && !m.shelter_confirmed
  );
  const confirmed = matches.filter((m) => m.shelter_confirmed);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Delivery Confirmation</h1>
        <p className="text-sm text-slate-600">
          Verify physical receipt of winter supplies delivered by community volunteers.
        </p>
      </div>

      {feedback && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-semibold text-emerald-800">
          {feedback}
        </div>
      )}

      <div className="space-y-4">
        <h2 className="text-base font-bold text-navy-900">Awaiting Shelter Receipt Confirmation ({actionable.length})</h2>
        {actionable.length === 0 ? (
          <EmptyState
            title="No pending confirmations"
            description="Once a volunteer marks an incoming delivery In Transit or Delivered, you can confirm receipt here."
          />
        ) : (
          actionable.map((m) => (
            <div key={m.match_id} className="card flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <h3 className="text-base font-bold text-navy-900">
                    {m.allocated_quantity} {m.category}
                  </h3>
                  <StatusBadge value={m.status} />
                </div>
                <p className="text-xs text-slate-600">
                  Volunteer: {m.volunteer_name || 'Assigned Volunteer'} · Match ID: {m.match_id}
                </p>
                {m.assignment?.delivery_notes && (
                  <p className="text-xs text-slate-500">Note: {m.assignment.delivery_notes}</p>
                )}
                {m.assignment?.proof_image_url && (
                  <img
                    src={m.assignment.proof_image_url}
                    alt="Delivery proof"
                    className="h-28 w-44 rounded-lg border border-slate-200 object-cover"
                  />
                )}
              </div>

              <button
                type="button"
                disabled={busyId === m.match_id}
                onClick={() => handleConfirm(m.match_id)}
                className="btn-primary shrink-0"
              >
                <CheckCircle2 className="h-4 w-4" />
                {busyId === m.match_id ? 'Confirming...' : 'Confirm Received Supplies'}
              </button>
            </div>
          ))
        )}
      </div>

      {confirmed.length > 0 && (
        <div className="space-y-3 pt-4">
          <h2 className="text-base font-bold text-navy-900">Confirmed Deliveries ({confirmed.length})</h2>
          {confirmed.map((m) => (
            <div key={m.match_id} className="card flex flex-wrap items-center justify-between gap-3 bg-emerald-50/40">
              <div>
                <p className="text-sm font-bold text-navy-900">
                  {m.allocated_quantity} {m.category}
                </p>
                <p className="text-xs text-slate-500">
                  Confirmed {formatDateTime(m.confirmed_at)} · Volunteer: {m.volunteer_name || 'Volunteer'}
                </p>
              </div>
              <StatusBadge value="confirmed" />
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
