import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  AreaChart,
  Area,
} from 'recharts';
import { Building2, CheckCircle2, Layers, PackageCheck, Users } from 'lucide-react';
import { api } from '../../services/api';
import { PlatformAnalytics } from '../../types';
import { formatMonthLabel } from '../../utils/formatters';
import { StatCard } from '../../components/StatCard';
import { LoadingSpinner } from '../../components/LoadingSpinner';

export const ImpactPage: React.FC = () => {
  const [data, setData] = useState<PlatformAnalytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .publicStats()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner message="Loading live platform statistics..." />;
  if (!data) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-16 text-center text-slate-600">
        Unable to load platform statistics right now.
      </div>
    );
  }

  const s = data.summary;
  const trends = data.monthly_trends.map((m) => ({
    ...m,
    label: formatMonthLabel(m.month),
  }));

  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-warm-600">Live Database Analytics</p>
          <h1 className="mt-1 text-3xl font-extrabold text-navy-900">Impact &amp; Statistics</h1>
          <p className="mt-2 text-sm text-slate-600">
            All metrics below are aggregated directly from live Blanket Run database records.
          </p>
        </div>
        {data.has_demo_data && (
          <span className="rounded-full border border-amber-200 bg-amber-50 px-3.5 py-1.5 text-xs font-semibold text-amber-800">
            Sample Demo Data Active · Updates live as new donations occur
          </span>
        )}
      </div>

      <div className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Total Blankets Pledged"
          value={s.total_blankets_collected}
          sublabel={`${s.total_jackets_collected} jackets · ${s.total_items_pledged} total items`}
          icon={Layers}
          accent="navy"
        />
        <StatCard
          label="Units Delivered"
          value={s.total_delivered_units}
          sublabel={`${s.completed_deliveries} completed deliveries`}
          icon={PackageCheck}
          accent="orange"
        />
        <StatCard
          label="Fulfilled Requests"
          value={`${s.fulfilled_requests} / ${s.total_shelter_requests}`}
          sublabel={`${s.pending_requests} requests still open`}
          icon={CheckCircle2}
          accent="emerald"
        />
        <StatCard
          label="Community Network"
          value={s.verified_shelters + s.active_volunteers}
          sublabel={`${s.verified_shelters} verified shelters · ${s.active_volunteers} volunteers`}
          icon={Users}
          accent="ice"
        />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h2 className="text-base font-bold text-navy-900">Donation vs. Request Volume by Category</h2>
          <p className="mt-1 text-xs text-slate-500">Units pledged compared against shelter demand</p>
          <div className="mt-5 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.category_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="category" tick={{ fontSize: 11, fill: '#334155' }} />
                <YAxis tick={{ fontSize: 11, fill: '#334155' }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="donated" name="Donated Units" fill="#1D3557" radius={[6, 6, 0, 0]} />
                <Bar dataKey="requested" name="Requested Units" fill="#EA580C" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="text-base font-bold text-navy-900">Monthly Warmth &amp; Delivery Trends</h2>
          <p className="mt-1 text-xs text-slate-500">Recorded monthly donations and confirmed deliveries</p>
          <div className="mt-5 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#334155' }} />
                <YAxis tick={{ fontSize: 11, fill: '#334155' }} />
                <Tooltip />
                <Legend />
                <Area
                  type="monotone"
                  dataKey="donated"
                  name="Donated"
                  stroke="#1D3557"
                  fill="#D6ECF8"
                  strokeWidth={2.5}
                />
                <Area
                  type="monotone"
                  dataKey="delivered"
                  name="Delivered"
                  stroke="#EA580C"
                  fill="#FFEDD5"
                  strokeWidth={2.5}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="card mt-6 flex flex-wrap items-center justify-between gap-4 bg-ice-50">
        <div className="flex items-center gap-3">
          <Building2 className="h-6 w-6 text-navy-800" />
          <div>
            <p className="text-sm font-bold text-navy-900">
              {s.total_donors} Active Donors · {s.verified_shelters} Verified Shelters ({s.pending_shelters} pending review)
            </p>
            <p className="text-xs text-slate-600">Every figure above updates live whenever donations, matches, or deliveries occur.</p>
          </div>
        </div>
      </div>
    </div>
  );
};
