import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Download, Mail } from 'lucide-react';
import { api } from '../../services/api';
import { AuditLog, ContactMessage, PlatformAnalytics } from '../../types';
import { LoadingSpinner } from '../../components/LoadingSpinner';
import { exportRowsToCsv, formatDateTime } from '../../utils/formatters';

const PIE_COLORS = ['#0F1F38', '#EA580C', '#1D3557', '#F97316', '#60A5FA'];

export const ReportsAnalyticsPage: React.FC = () => {
  const [data, setData] = useState<
    | (PlatformAnalytics & {
        audit_logs: AuditLog[];
        contact_messages: ContactMessage[];
        volunteer_performance: Array<{
          user_id: string;
          name: string;
          city: string;
          vehicle_type: string;
          total_assignments: number;
          completed_deliveries: number;
        }>;
      })
    | null
  >(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .adminReports()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading || !data) return <LoadingSpinner message="Generating analytics report..." />;

  const pieData = data.category_distribution.filter((c) => c.donated > 0);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">Reports &amp; Analytics</h1>
          <p className="text-sm text-slate-600">Exportable platform metrics, volunteer leaderboard, and audit logs.</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => exportRowsToCsv('blanket-run-categories.csv', data.category_distribution)}
            className="btn-outline text-xs"
          >
            <Download className="h-4 w-4" />
            Export Categories CSV
          </button>
          <button
            type="button"
            onClick={() =>
              exportRowsToCsv(
                'blanket-run-audit-logs.csv',
                data.audit_logs as unknown as Record<string, unknown>[]
              )
            }
            className="btn-secondary text-xs"
          >
            <Download className="h-4 w-4" />
            Export Audit Logs CSV
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h2 className="text-base font-bold text-navy-900">Donation Share by Category</h2>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  dataKey="donated"
                  nameKey="category"
                  cx="50%"
                  cy="50%"
                  outerRadius={95}
                  label
                >
                  {pieData.map((entry, idx) => (
                    <Cell key={entry.category} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="text-base font-bold text-navy-900">Volunteer Delivery Performance</h2>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.volunteer_performance}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="total_assignments" name="Total Claimed" fill="#1D3557" radius={[6, 6, 0, 0]} />
                <Bar dataKey="completed_deliveries" name="Completed" fill="#EA580C" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card space-y-3">
          <div className="flex items-center gap-2">
            <Mail className="h-5 w-5 text-warm-600" />
            <h2 className="text-base font-bold text-navy-900">
              Contact Inquiries ({data.contact_messages.length})
            </h2>
          </div>
          {data.contact_messages.length === 0 ? (
            <p className="text-xs text-slate-500">No contact inquiries yet.</p>
          ) : (
            <div className="space-y-2.5">
              {data.contact_messages.map((msg) => (
                <div key={msg.message_id} className="rounded-xl border border-slate-200 p-3.5 text-xs">
                  <div className="flex justify-between font-bold text-navy-900">
                    <span>{msg.subject}</span>
                    <span className="text-slate-400">{formatDateTime(msg.created_at)}</span>
                  </div>
                  <p className="mt-1 text-slate-700">{msg.message}</p>
                  <p className="mt-1 text-slate-500">From: {msg.name} ({msg.email})</p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card space-y-3">
          <h2 className="text-base font-bold text-navy-900">Admin Audit Trail ({data.audit_logs.length})</h2>
          {data.audit_logs.length === 0 ? (
            <p className="text-xs text-slate-500">No audit records logged yet.</p>
          ) : (
            <div className="max-h-80 space-y-2 overflow-y-auto">
              {data.audit_logs.map((log) => (
                <div key={log.log_id} className="rounded-xl bg-slate-50 p-3 text-xs">
                  <div className="flex justify-between font-bold text-navy-900">
                    <span>{log.action} · {log.target_type}</span>
                    <span className="text-slate-400">{formatDateTime(log.created_at)}</span>
                  </div>
                  <p className="mt-0.5 text-slate-600">{log.details}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
