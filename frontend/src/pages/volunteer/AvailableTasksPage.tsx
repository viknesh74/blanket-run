import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Check, MapPin, Shield } from 'lucide-react';
import { api } from '../../services/api';
import { VolunteerAvailableTask } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';

export const AvailableTasksPage: React.FC = () => {
  const navigate = useNavigate();
  const [tasks, setTasks] = useState<VolunteerAvailableTask[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.volunteerTasks();
      setTasks(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleAccept = async (matchId: string) => {
    setBusyId(matchId);
    setError(null);
    try {
      await api.acceptVolunteerTask(matchId);
      navigate('/volunteer/assignments');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to claim task');
      await load();
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Available Pickup Tasks</h1>
        <p className="text-sm text-slate-600">
          Claim a matched donation below to unlock exact pickup &amp; shelter contact details.
        </p>
      </div>

      <div className="flex items-center gap-2 rounded-xl border border-ice-300 bg-ice-50 px-4 py-3 text-xs font-medium text-navy-800">
        <Shield className="h-4 w-4 shrink-0 text-navy-800" />
        Privacy Protection: Full addresses and phone numbers are revealed only after you accept an assignment.
      </div>

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : tasks.length === 0 ? (
        <EmptyState
          title="No unclaimed pickups available"
          description="Check back soon — new matches appear automatically when donors and shelters align."
        />
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {tasks.map((t) => (
            <div key={t.match_id} className="card flex flex-col justify-between gap-4">
              <div className="space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-base font-bold text-navy-900">
                    {t.allocated_quantity} {t.category}
                  </h3>
                  <StatusBadge value={t.urgency} />
                </div>
                <p className="text-xs text-slate-600">
                  Condition: <strong>{t.condition}</strong> · Shelter: <strong>{t.shelter_name}</strong>
                </p>
                <div className="rounded-xl bg-slate-50 p-3 text-xs text-slate-700 space-y-1">
                  <p className="flex items-center gap-1.5">
                    <MapPin className="h-3.5 w-3.5 text-warm-600" />
                    <span>Pickup Area: <strong>{t.pickup_area}</strong></span>
                  </p>
                  <p className="flex items-center gap-1.5">
                    <MapPin className="h-3.5 w-3.5 text-navy-800" />
                    <span>Delivery Area: <strong>{t.delivery_area}</strong></span>
                  </p>
                </div>
              </div>

              <button
                type="button"
                disabled={busyId === t.match_id}
                onClick={() => handleAccept(t.match_id)}
                className="btn-primary w-full"
              >
                <Check className="h-4 w-4" />
                {busyId === t.match_id ? 'Claiming Pickup...' : 'Accept Pickup Assignment'}
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
