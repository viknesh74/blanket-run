import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, Truck } from 'lucide-react';
import { api } from '../../services/api';
import { VolunteerAssignment } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { TrackingTimeline } from '../../components/TrackingTimeline';
import { ImageUploader } from '../../components/ImageUploader';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';

export const DeliveryTrackingPage: React.FC = () => {
  const [assignments, setAssignments] = useState<VolunteerAssignment[]>([]);
  const [loading, setLoading] = useState(true);
  const [notesMap, setNotesMap] = useState<Record<string, string>>({});
  const [proofMap, setProofMap] = useState<Record<string, string | null>>({});
  const [busyId, setBusyId] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.volunteerAssignments();
      setAssignments(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const updateDelivery = async (assignmentId: string, status: 'in_transit' | 'delivered') => {
    setBusyId(assignmentId);
    setFeedback(null);
    try {
      await api.updateDeliveryStatus(assignmentId, {
        status,
        notes: notesMap[assignmentId],
        proof_image_url: proofMap[assignmentId] || undefined,
      });
      setFeedback(
        status === 'in_transit'
          ? 'Delivery marked In Transit! Shelter and donor have been notified.'
          : 'Delivery marked Delivered! Waiting for shelter confirmation.'
      );
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'Unable to update delivery status');
    } finally {
      setBusyId(null);
    }
  };

  const actionable = assignments.filter(
    (a) => a.pickup_status === 'collected' && ['pending', 'in_transit'].includes(a.delivery_status)
  );

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Delivery Tracking</h1>
        <p className="text-sm text-slate-600">
          Update collected supplies to In Transit or Delivered and attach proof of delivery.
        </p>
      </div>

      {feedback && (
        <div className="rounded-xl border border-ice-300 bg-ice-50 px-4 py-3 text-sm font-semibold text-navy-900">
          {feedback}
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : actionable.length === 0 ? (
        <EmptyState
          title="No collected items awaiting delivery"
          description="First mark an assigned pickup as Collected under Assigned Pickups."
          action={<Link to="/volunteer/assignments" className="btn-primary">Go to Assigned Pickups</Link>}
        />
      ) : (
        <div className="space-y-5">
          {actionable.map((a) => (
            <div key={a.assignment_id} className="card space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h3 className="text-lg font-bold text-navy-900">
                    {a.allocated_quantity} {a.category} → {a.delivery_details.shelter_name}
                  </h3>
                  <p className="text-xs text-slate-500">{a.delivery_details.location}</p>
                </div>
                <StatusBadge value={a.match_status} />
              </div>

              <TrackingTimeline status={a.match_status || 'Collected'} />

              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="input-label">Delivery Notes (Optional)</label>
                  <textarea
                    rows={3}
                    className="input-field"
                    placeholder="Handed over to receiving desk..."
                    value={notesMap[a.assignment_id] ?? a.delivery_notes ?? ''}
                    onChange={(e) =>
                      setNotesMap((prev) => ({ ...prev, [a.assignment_id]: e.target.value }))
                    }
                  />
                </div>
                <ImageUploader
                  purpose="proofs"
                  label="Proof of Delivery Photo (Optional)"
                  value={proofMap[a.assignment_id] ?? a.proof_image_url ?? null}
                  onChange={(url) => setProofMap((prev) => ({ ...prev, [a.assignment_id]: url }))}
                />
              </div>

              <div className="flex flex-wrap justify-end gap-3">
                {a.delivery_status === 'pending' && (
                  <button
                    type="button"
                    disabled={busyId === a.assignment_id}
                    onClick={() => updateDelivery(a.assignment_id, 'in_transit')}
                    className="btn-secondary"
                  >
                    <Truck className="h-4 w-4" />
                    Mark In Transit
                  </button>
                )}
                <button
                  type="button"
                  disabled={busyId === a.assignment_id}
                  onClick={() => updateDelivery(a.assignment_id, 'delivered')}
                  className="btn-primary"
                >
                  <CheckCircle2 className="h-4 w-4" />
                  Mark Delivered
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
