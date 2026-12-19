import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, Layers, PackagePlus, Sparkles, ArrowRight } from 'lucide-react';
import { api } from '../../services/api';
import { Donation, ShelterRequest } from '../../types';
import { StatCard } from '../../components/StatCard';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDate } from '../../utils/formatters';

export const DonorDashboard: React.FC = () => {
  const [donations, setDonations] = useState<Donation[]>([]);
  const [openRequests, setOpenRequests] = useState<ShelterRequest[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.myDonations('?limit=20'), api.openRequests('?limit=5')])
      .then(([dRes, rRes]) => {
        setDonations(dRes.items);
        setOpenRequests(rRes.items);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner message="Loading donor dashboard..." />;

  const active = donations.filter((d) => d.status !== 'Cancelled');
  const totalUnits = active.reduce((acc, d) => acc + d.quantity, 0);
  const matchedUnits = active.reduce((acc, d) => acc + (d.quantity - d.available_quantity), 0);
  const completedCount = active.filter((d) => d.status === 'Delivered').length;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">Donor Dashboard</h1>
          <p className="text-sm text-slate-600">Track your winter donations, shelter matches, and deliveries.</p>
        </div>
        <Link to="/donor/donate" className="btn-primary">
          <PackagePlus className="h-4 w-4" />
          Donate Winter Supplies
        </Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="My Donations" value={active.length} icon={Layers} accent="navy" />
        <StatCard label="Total Units Pledged" value={totalUnits} icon={PackagePlus} accent="ice" />
        <StatCard label="Matched Units" value={matchedUnits} icon={Sparkles} accent="orange" />
        <StatCard label="Delivered Batches" value={completedCount} icon={CheckCircle2} accent="emerald" />
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="card lg:col-span-7">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-navy-900">Recent Donations</h2>
            <Link to="/donor/donations" className="text-xs font-bold text-warm-600 hover:underline">
              View all →
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {donations.length === 0 ? (
              <EmptyState
                title="No donations yet"
                description="Register blankets, jackets, or sweaters to automatically match with nearby shelters."
                action={<Link to="/donor/donate" className="btn-primary">Create First Donation</Link>}
              />
            ) : (
              donations.slice(0, 5).map((d) => (
                <Link
                  key={d.donation_id}
                  to={`/donor/donations/${d.donation_id}`}
                  className="flex items-center justify-between rounded-xl border border-slate-200 p-3.5 transition-colors hover:bg-ice-50/50"
                >
                  <div>
                    <p className="text-sm font-bold text-navy-900">
                      {d.quantity} {d.category} <span className="font-normal text-slate-500">({d.condition})</span>
                    </p>
                    <p className="mt-0.5 text-xs text-slate-500">
                      {d.available_quantity} remaining · {formatDate(d.created_at)}
                    </p>
                  </div>
                  <StatusBadge value={d.status} />
                </Link>
              ))
            )}
          </div>
        </div>

        <div className="card lg:col-span-5">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-navy-900">Urgent Shelter Needs</h2>
            <Link to="/donor/requests" className="text-xs font-bold text-warm-600 hover:underline">
              Browse all →
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {openRequests.length === 0 ? (
              <p className="py-6 text-center text-sm text-slate-500">All current requests are fulfilled!</p>
            ) : (
              openRequests.map((r) => (
                <div key={r.request_id} className="rounded-xl border border-slate-200 p-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="text-sm font-bold text-navy-900">{r.shelter_name}</p>
                      <p className="text-xs text-slate-500">
                        Needs {r.remaining_quantity} {r.category} · {r.delivery_area}
                      </p>
                    </div>
                    <StatusBadge value={r.urgency} />
                  </div>
                  <Link
                    to={`/donor/donate?requestId=${r.request_id}&category=${encodeURIComponent(r.category)}`}
                    className="mt-3 inline-flex items-center gap-1 text-xs font-bold text-warm-600 hover:text-warm-700"
                  >
                    Donate toward this request <ArrowRight className="h-3.5 w-3.5" />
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
