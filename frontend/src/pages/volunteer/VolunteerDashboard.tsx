import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Award, CheckCircle2, ClipboardCheck, Package, Truck } from 'lucide-react';
import { api } from '../../services/api';
import { VolunteerAssignment, VolunteerAvailableTask } from '../../types';
import { StatCard } from '../../components/StatCard';
import { StatusBadge } from '../../components/StatusBadge';
import { LoadingSpinner } from '../../components/LoadingSpinner';

export const VolunteerDashboard: React.FC = () => {
  const [stats, setStats] = useState<{
    total_assignments: number;
    active_assignments: number;
    completed_deliveries: number;
    confirmed_deliveries: number;
    total_units_delivered: number;
  } | null>(null);
  const [tasks, setTasks] = useState<VolunteerAvailableTask[]>([]);
  const [assignments, setAssignments] = useState<VolunteerAssignment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.volunteerStats(), api.volunteerTasks(), api.volunteerAssignments()])
      .then(([sRes, tRes, aRes]) => {
        setStats(sRes);
        setTasks(tRes.items);
        setAssignments(aRes.items);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner message="Loading volunteer dashboard..." />;

  const active = assignments.filter((a) => ['pending', 'in_transit'].includes(a.delivery_status));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">Volunteer Dashboard</h1>
          <p className="text-sm text-slate-600">Accept nearby winter donation pickups and track deliveries.</p>
        </div>
        <Link to="/volunteer/tasks" className="btn-primary">
          <Truck className="h-4 w-4" />
          Browse Available Pickups ({tasks.length})
        </Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Available Tasks" value={tasks.length} icon={Package} accent="orange" />
        <StatCard label="Active Pickups" value={stats?.active_assignments ?? 0} icon={ClipboardCheck} accent="navy" />
        <StatCard label="Completed Runs" value={stats?.completed_deliveries ?? 0} icon={CheckCircle2} accent="emerald" />
        <StatCard label="Items Delivered" value={stats?.total_units_delivered ?? 0} icon={Award} accent="ice" />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-navy-900">Available Pickups Nearby</h2>
            <Link to="/volunteer/tasks" className="text-xs font-bold text-warm-600 hover:underline">
              See all →
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {tasks.length === 0 ? (
              <p className="py-6 text-center text-sm text-slate-500">All matched pickups are currently claimed.</p>
            ) : (
              tasks.slice(0, 4).map((t) => (
                <div key={t.match_id} className="flex items-center justify-between rounded-xl border border-slate-200 p-3.5">
                  <div>
                    <p className="text-sm font-bold text-navy-900">
                      {t.allocated_quantity} {t.category}
                    </p>
                    <p className="text-xs text-slate-500">
                      {t.pickup_area} → {t.shelter_name} ({t.delivery_area})
                    </p>
                  </div>
                  <StatusBadge value={t.urgency} />
                </div>
              ))
            )}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-navy-900">My Active Assignments</h2>
            <Link to="/volunteer/assignments" className="text-xs font-bold text-warm-600 hover:underline">
              Manage →
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {active.length === 0 ? (
              <p className="py-6 text-center text-sm text-slate-500">No active pickups assigned right now.</p>
            ) : (
              active.slice(0, 4).map((a) => (
                <div key={a.assignment_id} className="flex items-center justify-between rounded-xl border border-slate-200 p-3.5">
                  <div>
                    <p className="text-sm font-bold text-navy-900">
                      {a.allocated_quantity} {a.category}
                    </p>
                    <p className="text-xs text-slate-500">
                      {a.pickup_details.area} → {a.delivery_details.shelter_name}
                    </p>
                  </div>
                  <StatusBadge value={a.match_status} />
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
