import React, { useEffect, useState } from 'react';
import { UserCheck } from 'lucide-react';
import { api } from '../../services/api';
import { MatchRecord, User } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { LoadingSpinner } from '../../components/LoadingSpinner';

export const VolunteerManagementPage: React.FC = () => {
  const [volunteers, setVolunteers] = useState<User[]>([]);
  const [unassignedMatches, setUnassignedMatches] = useState<MatchRecord[]>([]);
  const [selectedVolMap, setSelectedVolMap] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [feedback, setFeedback] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const [uRes, dRes] = await Promise.all([
        api.adminUsers('?role=volunteer&limit=100'),
        api.adminDeliveries('?status=Matched&limit=100'),
      ]);
      setVolunteers(uRes.items);
      setUnassignedMatches(dRes.items.filter((m) => !m.volunteer_id));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleAssign = async (matchId: string) => {
    const volId = selectedVolMap[matchId] || volunteers[0]?.user_id;
    if (!volId) return;
    setFeedback(null);
    try {
      await api.adminAssignVolunteer(matchId, volId);
      setFeedback(`Assigned volunteer to match ${matchId}.`);
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'Unable to assign volunteer');
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Volunteer Management</h1>
        <p className="text-sm text-slate-600">
          Review active volunteers and assign unclaimed matched deliveries directly.
        </p>
      </div>

      {feedback && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-semibold text-emerald-800">
          {feedback}
        </div>
      )}

      <div className="card space-y-4">
        <h2 className="text-base font-bold text-navy-900">
          Unclaimed Matched Pickups ({unassignedMatches.length})
        </h2>
        {unassignedMatches.length === 0 ? (
          <p className="text-sm text-slate-500">All matched donations currently have assigned volunteers.</p>
        ) : (
          <div className="space-y-3">
            {unassignedMatches.map((m) => (
              <div key={m.match_id} className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 p-4">
                <div>
                  <p className="text-sm font-bold text-navy-900">
                    {m.allocated_quantity} {m.category} ({m.pickup_city} → {m.shelter_name})
                  </p>
                  <p className="text-xs text-slate-500">Match ID: {m.match_id}</p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <select
                    className="input-field w-auto py-1.5 text-xs"
                    value={selectedVolMap[m.match_id] || volunteers[0]?.user_id || ''}
                    onChange={(e) =>
                      setSelectedVolMap((prev) => ({ ...prev, [m.match_id]: e.target.value }))
                    }
                  >
                    {volunteers
                      .filter((v) => v.account_status === 'active')
                      .map((v) => (
                        <option key={v.user_id} value={v.user_id}>
                          {v.name} ({v.city || 'Local'})
                        </option>
                      ))}
                  </select>
                  <button
                    type="button"
                    onClick={() => handleAssign(m.match_id)}
                    className="btn-primary px-3 py-1.5 text-xs"
                  >
                    <UserCheck className="h-3.5 w-3.5" />
                    Assign Volunteer
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card space-y-3">
        <h2 className="text-base font-bold text-navy-900">Registered Volunteers ({volunteers.length})</h2>
        <div className="grid gap-3 md:grid-cols-2">
          {volunteers.map((v) => (
            <div key={v.user_id} className="flex items-center justify-between rounded-xl border border-slate-200 p-3.5">
              <div>
                <p className="text-sm font-bold text-navy-900">{v.name}</p>
                <p className="text-xs text-slate-500">
                  {v.city || 'Local'} · {v.vehicle_type || 'Standard vehicle'} · {v.phone}
                </p>
              </div>
              <StatusBadge value={v.account_status} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
