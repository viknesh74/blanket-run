import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertTriangle, CheckCircle2, ClipboardList, PackageCheck, PlusCircle, ShieldCheck, Truck } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { api } from '../../services/api';
import { MatchRecord, ShelterRequest } from '../../types';
import { StatCard } from '../../components/StatCard';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';

export const ShelterDashboard: React.FC = () => {
  const { user } = useAuth();
  const [requests, setRequests] = useState<ShelterRequest[]>([]);
  const [matches, setMatches] = useState<MatchRecord[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.myRequests('?limit=25'), api.shelterMatches()])
      .then(([rRes, mRes]) => {
        setRequests(rRes.items);
        setMatches(mRes.items);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner message="Loading shelter dashboard..." />;

  const activeReqs = requests.filter((r) => r.status !== 'Cancelled');
  const awaitingConfirm = matches.filter(
    (m) => (m.status === 'Delivered' || m.status === 'In Transit') && !m.shelter_confirmed
  );
  const unitsReceived = matches
    .filter((m) => m.shelter_confirmed)
    .reduce((acc, m) => acc + m.allocated_quantity, 0);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">
            {user?.shelter_name || 'Shelter Dashboard'}
          </h1>
          <p className="text-sm text-slate-600">Request winter supplies and confirm incoming deliveries.</p>
        </div>
        <Link to="/shelter/requests/new" className="btn-primary">
          <PlusCircle className="h-4 w-4" />
          Request Winter Supplies
        </Link>
      </div>

      {user?.verification_status === 'pending' && (
        <div className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
          <div>
            <p className="font-bold">Shelter Verification Pending</p>
            <p className="mt-0.5 text-xs text-amber-800">
              You can submit winter supply requests right away. Once an administrator verifies your NGO credentials,
              your shelter receives priority Verified NGO matching status.
            </p>
          </div>
        </div>
      )}

      {user?.verification_status === 'verified' && (
        <div className="flex items-center gap-2 rounded-2xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs font-semibold text-emerald-800">
          <ShieldCheck className="h-4 w-4" />
          Verified Partner Shelter — your urgent requests receive priority matching.
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Active Requests" value={activeReqs.length} icon={ClipboardList} accent="navy" />
        <StatCard label="Incoming Matches" value={matches.length} icon={Truck} accent="ice" />
        <StatCard label="Pending Confirmations" value={awaitingConfirm.length} icon={PackageCheck} accent="orange" />
        <StatCard label="Confirmed Units" value={unitsReceived} icon={CheckCircle2} accent="emerald" />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-navy-900">Recent Supply Requests</h2>
            <Link to="/shelter/requests" className="text-xs font-bold text-warm-600 hover:underline">
              Manage all →
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {requests.length === 0 ? (
              <EmptyState
                title="No requests created yet"
                description="Publish your shelter's winter supply requirements so donors can match with you."
                action={<Link to="/shelter/requests/new" className="btn-primary">Create Request</Link>}
              />
            ) : (
              requests.slice(0, 5).map((r) => (
                <div key={r.request_id} className="flex items-center justify-between rounded-xl border border-slate-200 p-3.5">
                  <div>
                    <p className="text-sm font-bold text-navy-900">
                      {r.requested_quantity} {r.category}
                    </p>
                    <p className="text-xs text-slate-500">
                      Remaining needed: {r.remaining_quantity}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <StatusBadge value={r.urgency} />
                    <StatusBadge value={r.status} />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-navy-900">Deliveries Awaiting Confirmation</h2>
            <Link to="/shelter/confirmations" className="text-xs font-bold text-warm-600 hover:underline">
              Confirmations →
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {awaitingConfirm.length === 0 ? (
              <p className="py-8 text-center text-sm text-slate-500">
                No incoming deliveries waiting for confirmation right now.
              </p>
            ) : (
              awaitingConfirm.map((m) => (
                <div key={m.match_id} className="flex items-center justify-between rounded-xl border border-warm-500/30 bg-warm-50/40 p-3.5">
                  <div>
                    <p className="text-sm font-bold text-navy-900">
                      {m.allocated_quantity} {m.category}
                    </p>
                    <p className="text-xs text-slate-600">
                      Volunteer: {m.volunteer_name || 'Assigned Driver'}
                    </p>
                  </div>
                  <Link to="/shelter/confirmations" className="btn-primary px-3 py-1.5 text-xs">
                    Review &amp; Confirm
                  </Link>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
