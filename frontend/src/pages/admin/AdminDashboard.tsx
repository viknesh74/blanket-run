import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  LineChart,
  Line,
} from 'recharts';
import {
  Building2,
  CheckCircle2,
  ClipboardList,
  Layers,
  Package,
  Sparkles,
  Truck,
  Users,
} from 'lucide-react';
import { api } from '../../services/api';
import { PlatformAnalytics } from '../../types';
import { StatCard } from '../../components/StatCard';
import { LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDateTime, formatMonthLabel } from '../../utils/formatters';

export const AdminDashboard: React.FC = () => {
  const [data, setData] = useState<PlatformAnalytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [matchResult, setMatchResult] = useState<string | null>(null);
  const [runningMatch, setRunningMatch] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.adminStats();
      setData(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleGlobalMatch = async () => {
    setRunningMatch(true);
    setMatchResult(null);
    try {
      const res = await api.runMatching({});
      setMatchResult(
        `Matching engine completed: ${res.matches_created} new match(es), ${res.total_units_allocated} unit(s) allocated.`
      );
      await load();
    } finally {
      setRunningMatch(false);
    }
  };

  if (loading || !data) return <LoadingSpinner message="Loading administrator analytics..." />;

  const s = data.summary;
  const trends = data.monthly_trends.map((m) => ({ ...m, label: formatMonthLabel(m.month) }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-extrabold text-navy-900">Admin Dashboard</h1>
            {data.has_demo_data && (
              <span className="rounded-full border border-amber-200 bg-amber-50 px-2.5 py-0.5 text-xs font-semibold text-amber-800">
                Includes Sample Data
              </span>
            )}
          </div>
          <p className="text-sm text-slate-600">
            Real-time overview of donations, shelter demand, matching engine, and deliveries.
          </p>
        </div>
        <button type="button" onClick={handleGlobalMatch} disabled={runningMatch} className="btn-primary">
          <Sparkles className="h-4 w-4" />
          {runningMatch ? 'Matching...' : 'Run Matching Engine'}
        </button>
      </div>

      {matchResult && (
        <div className="rounded-xl border border-ice-300 bg-ice-50 px-4 py-3 text-sm font-semibold text-navy-900">
          {matchResult}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Total Donations"
          value={s.total_donations}
          sublabel={`${s.total_blankets_collected} blankets · ${s.total_jackets_collected} jackets`}
          icon={Layers}
          accent="navy"
        />
        <StatCard
          label="Shelter Requests"
          value={s.total_shelter_requests}
          sublabel={`${s.fulfilled_requests} fulfilled · ${s.pending_requests} pending`}
          icon={ClipboardList}
          accent="orange"
        />
        <StatCard
          label="Active Volunteers"
          value={s.active_volunteers}
          sublabel={`${s.active_assignments} in-progress assignments`}
          icon={Users}
          accent="ice"
        />
        <StatCard
          label="Completed Deliveries"
          value={s.completed_deliveries}
          sublabel={`${s.total_delivered_units} units delivered`}
          icon={CheckCircle2}
          accent="emerald"
        />
      </div>

      {s.pending_shelters > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-amber-200 bg-amber-50 px-5 py-3.5 text-sm text-amber-900">
          <div className="flex items-center gap-2 font-semibold">
            <Building2 className="h-5 w-5 text-amber-600" />
            {s.pending_shelters} shelter account(s) awaiting NGO verification.
          </div>
          <Link to="/admin/shelters" className="btn-secondary px-4 py-1.5 text-xs">
            Review Shelters
          </Link>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h2 className="text-base font-bold text-navy-900">Monthly Donation &amp; Delivery Trends</h2>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="donated" name="Donated" stroke="#1D3557" strokeWidth={2.5} />
                <Line type="monotone" dataKey="delivered" name="Delivered" stroke="#EA580C" strokeWidth={2.5} />
                <Line type="monotone" dataKey="requests" name="Requested" stroke="#64748B" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="text-base font-bold text-navy-900">Category Distribution</h2>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.category_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="donated" name="Donated Units" fill="#1D3557" radius={[6, 6, 0, 0]} />
                <Bar dataKey="requested" name="Requested Units" fill="#EA580C" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-4">
        <Link to="/admin/users" className="card flex items-center gap-3 p-4 hover:border-navy-700">
          <Users className="h-5 w-5 text-navy-800" />
          <span className="text-sm font-bold text-navy-900">Manage Users</span>
        </Link>
        <Link to="/admin/donations" className="card flex items-center gap-3 p-4 hover:border-navy-700">
          <Package className="h-5 w-5 text-warm-600" />
          <span className="text-sm font-bold text-navy-900">Manage Donations</span>
        </Link>
        <Link to="/admin/requests" className="card flex items-center gap-3 p-4 hover:border-navy-700">
          <ClipboardList className="h-5 w-5 text-navy-800" />
          <span className="text-sm font-bold text-navy-900">Manage Requests</span>
        </Link>
        <Link to="/admin/deliveries" className="card flex items-center gap-3 p-4 hover:border-navy-700">
          <Truck className="h-5 w-5 text-emerald-700" />
          <span className="text-sm font-bold text-navy-900">Monitor Deliveries</span>
        </Link>
      </div>

      <div className="card">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-bold text-navy-900">Recent Admin Audit Activity</h2>
          <Link to="/admin/reports" className="text-xs font-bold text-warm-600 hover:underline">
            Full audit log →
          </Link>
        </div>
        <div className="mt-4 space-y-2">
          {!data.recent_audit_logs || data.recent_audit_logs.length === 0 ? (
            <p className="text-xs text-slate-500">No admin mutations logged yet.</p>
          ) : (
            data.recent_audit_logs.map((log) => (
              <div key={log.log_id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-slate-50 px-3.5 py-2.5 text-xs">
                <div>
                  <span className="font-bold text-navy-900">{log.action}</span>{' '}
                  <span className="text-slate-600">({log.target_type}: {log.target_id}) — {log.details}</span>
                </div>
                <span className="text-slate-400">{formatDateTime(log.created_at)}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
