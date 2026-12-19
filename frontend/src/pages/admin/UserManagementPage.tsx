import React, { useEffect, useState } from 'react';
import { Ban, CheckCircle } from 'lucide-react';
import { api } from '../../services/api';
import { User } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDate } from '../../utils/formatters';

export const UserManagementPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [roleFilter, setRoleFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [feedback, setFeedback] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const qs = roleFilter ? `?role=${encodeURIComponent(roleFilter)}&limit=100` : '?limit=100';
      const res = await api.adminUsers(qs);
      setUsers(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [roleFilter]);

  const toggleSuspend = async (u: User) => {
    setFeedback(null);
    const nextStatus = u.account_status === 'active' ? 'suspended' : 'active';
    try {
      await api.adminUpdateUser(u.user_id, {
        account_status: nextStatus,
        reason: nextStatus === 'suspended' ? 'Suspended by admin review' : 'Reactivated by admin',
      });
      setFeedback(`${u.name} is now ${nextStatus}.`);
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'Unable to update user');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">User Management</h1>
          <p className="text-sm text-slate-600">Manage donors, shelters, volunteers, and account safety.</p>
        </div>
        <select
          value={roleFilter}
          onChange={(e) => setRoleFilter(e.target.value)}
          className="input-field w-auto"
        >
          <option value="">All Roles</option>
          <option value="donor">Donors</option>
          <option value="shelter">Shelters</option>
          <option value="volunteer">Volunteers</option>
          <option value="admin">Admins</option>
        </select>
      </div>

      {feedback && (
        <div className="rounded-xl border border-ice-300 bg-ice-50 px-4 py-3 text-sm font-semibold text-navy-900">
          {feedback}
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : (
        <div className="card overflow-x-auto p-0">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs font-bold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-5 py-3.5">User</th>
                <th className="px-5 py-3.5">Role</th>
                <th className="px-5 py-3.5">City</th>
                <th className="px-5 py-3.5">Status</th>
                <th className="px-5 py-3.5">Joined</th>
                <th className="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {users.map((u) => (
                <tr key={u.user_id} className="hover:bg-slate-50/70">
                  <td className="px-5 py-3.5">
                    <p className="font-bold text-navy-900">{u.shelter_name || u.name}</p>
                    <p className="text-xs text-slate-500">{u.email} · {u.phone}</p>
                  </td>
                  <td className="px-5 py-3.5 capitalize font-semibold text-navy-800">{u.role}</td>
                  <td className="px-5 py-3.5 text-slate-600">{u.city || '—'}</td>
                  <td className="px-5 py-3.5">
                    <div className="flex flex-wrap gap-1.5">
                      <StatusBadge value={u.account_status} />
                      {u.role === 'shelter' && u.verification_status && (
                        <StatusBadge value={u.verification_status} />
                      )}
                    </div>
                  </td>
                  <td className="px-5 py-3.5 text-xs text-slate-500">{formatDate(u.created_at)}</td>
                  <td className="px-5 py-3.5 text-right">
                    {u.role !== 'admin' && (
                      <button
                        type="button"
                        onClick={() => toggleSuspend(u)}
                        className={`inline-flex items-center gap-1 rounded-xl border px-3 py-1.5 text-xs font-semibold ${
                          u.account_status === 'active'
                            ? 'border-rose-200 text-rose-700 hover:bg-rose-50'
                            : 'border-emerald-200 text-emerald-700 hover:bg-emerald-50'
                        }`}
                      >
                        {u.account_status === 'active' ? (
                          <>
                            <Ban className="h-3.5 w-3.5" />
                            Suspend
                          </>
                        ) : (
                          <>
                            <CheckCircle className="h-3.5 w-3.5" />
                            Reactivate
                          </>
                        )}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
