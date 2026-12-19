import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { MapPin, PackageCheck, Phone, Truck } from 'lucide-react';
import { api } from '../../services/api';
import { VolunteerAssignment } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';

export const AssignedPickupsPage: React.FC = () => {
  const [assignments, setAssignments] = useState<VolunteerAssignment[]>([]);
  const [loading, setLoading] = useState(true);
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

  const handleMarkCollected = async (assignmentId: string) => {
    setBusyId(assignmentId);
    setFeedback(null);
    try {
      await api.updatePickupStatus(assignmentId, {
        status: 'collected',
        notes: 'Collected from donor pickup location',
      });
      setFeedback('Pickup marked as Collected! Proceed to Delivery Tracking to update transit and upload proof.');
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'Unable to update pickup');
    } finally {
      setBusyId(null);
    }
  };

  const active = assignments.filter((a) => ['pending', 'in_transit'].includes(a.delivery_status));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">Assigned Pickups</h1>
          <p className="text-sm text-slate-600">
            Authorized donor pickup &amp; shelter delivery contact information for your claimed runs.
          </p>
        </div>
        <Link to="/volunteer/tracking" className="btn-secondary">
          <Truck className="h-4 w-4" />
          Delivery Tracking Console
        </Link>
      </div>

      {feedback && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-semibold text-emerald-800">
          {feedback}
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : active.length === 0 ? (
        <EmptyState
          title="No active pickup assignments"
          description="Claim a matched donation from Available Tasks to begin."
          action={<Link to="/volunteer/tasks" className="btn-primary">Find Pickups</Link>}
        />
      ) : (
        <div className="space-y-4">
          {active.map((a) => (
            <div key={a.assignment_id} className="card space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h3 className="text-lg font-bold text-navy-900">
                    {a.allocated_quantity} {a.category}
                  </h3>
                  <p className="text-xs text-slate-500">Assignment ID: {a.assignment_id}</p>
                </div>
                <div className="flex items-center gap-2">
                  <StatusBadge value={a.pickup_status} />
                  <StatusBadge value={a.match_status} />
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="rounded-xl border border-ice-200 bg-ice-50/50 p-4 text-sm">
                  <p className="text-xs font-bold uppercase tracking-wider text-navy-800">Pickup Details (Authorized)</p>
                  <p className="mt-2 font-bold text-navy-900">{a.pickup_details.donor_name}</p>
                  <p className="mt-1 flex items-center gap-1.5 text-xs text-slate-700">
                    <Phone className="h-3.5 w-3.5 text-warm-600" />
                    {a.pickup_details.donor_phone}
                  </p>
                  <p className="mt-1 flex items-start gap-1.5 text-xs text-slate-700">
                    <MapPin className="mt-0.5 h-3.5 w-3.5 shrink-0 text-warm-600" />
                    {a.pickup_details.location}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm">
                  <p className="text-xs font-bold uppercase tracking-wider text-navy-800">Delivery Destination</p>
                  <p className="mt-2 font-bold text-navy-900">{a.delivery_details.shelter_name}</p>
                  <p className="mt-1 flex items-center gap-1.5 text-xs text-slate-700">
                    <Phone className="h-3.5 w-3.5 text-navy-800" />
                    {a.delivery_details.contact_name} · {a.delivery_details.contact_phone}
                  </p>
                  <p className="mt-1 flex items-start gap-1.5 text-xs text-slate-700">
                    <MapPin className="mt-0.5 h-3.5 w-3.5 shrink-0 text-navy-800" />
                    {a.delivery_details.location}
                  </p>
                </div>
              </div>

              <div className="flex flex-wrap justify-end gap-3">
                {a.pickup_status === 'assigned' ? (
                  <button
                    type="button"
                    disabled={busyId === a.assignment_id}
                    onClick={() => handleMarkCollected(a.assignment_id)}
                    className="btn-primary"
                  >
                    <PackageCheck className="h-4 w-4" />
                    {busyId === a.assignment_id ? 'Updating...' : 'Mark Pickup Collected'}
                  </button>
                ) : (
                  <Link to="/volunteer/tracking" className="btn-secondary">
                    <Truck className="h-4 w-4" />
                    Update Delivery Status
                  </Link>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
