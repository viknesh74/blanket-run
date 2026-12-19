import React, { useEffect, useState } from 'react';
import { ShieldCheck, XCircle } from 'lucide-react';
import { api } from '../../services/api';
import { User } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';

export const ShelterVerificationPage: React.FC = () => {
  const [shelters, setShelters] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [feedback, setFeedback] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.adminUsers('?role=shelter&limit=100');
      setShelters(res.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const updateVerification = async (u: User, status: 'verified' | 'rejected') => {
    setFeedback(null);
    await api.adminUpdateUser(u.user_id, {
      verification_status: status,
      reason: status === 'verified' ? 'NGO registration verified' : 'Verification declined',
    });
    setFeedback(`${u.shelter_name || u.name} marked as ${status}.`);
    await load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Shelter Verification</h1>
        <p className="text-sm text-slate-600">Review and approve NGO/shelter accounts for priority matching.</p>
      </div>

      {feedback && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-semibold text-emerald-800">
          {feedback}
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : shelters.length === 0 ? (
        <EmptyState title="No shelter accounts" description="Registered shelters will appear here for review." />
      ) : (
        <div className="grid gap-4">
          {shelters.map((s) => (
            <div key={s.user_id} className="card flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="text-base font-bold text-navy-900">{s.shelter_name || s.name}</h3>
                  <StatusBadge value={s.verification_status || 'pending'} />
                  <StatusBadge value={s.account_status} />
                </div>
                <p className="text-xs text-slate-600">
                  Contact: {s.name} ({s.email} · {s.phone})
                </p>
                <p className="text-xs text-slate-500">
                  Address: {s.address} · NGO Reg ID: {s.registration_number || 'Not provided'}
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                {s.verification_status !== 'verified' && (
                  <button
                    type="button"
                    onClick={() => updateVerification(s, 'verified')}
                    className="btn-primary px-3.5 py-2 text-xs"
                  >
                    <ShieldCheck className="h-4 w-4" />
                    Verify Shelter
                  </button>
                )}
                {s.verification_status !== 'rejected' && (
                  <button
                    type="button"
                    onClick={() => updateVerification(s, 'rejected')}
                    className="rounded-xl border border-rose-200 px-3.5 py-2 text-xs font-semibold text-rose-700 hover:bg-rose-50"
                  >
                    <XCircle className="mr-1 inline h-4 w-4" />
                    Reject
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
