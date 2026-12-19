import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, MapPin } from 'lucide-react';
import { api } from '../../services/api';
import { ShelterRequest } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';
import { ITEM_CATEGORIES } from '../../utils/formatters';

export const AvailableRequestsPage: React.FC = () => {
  const [requests, setRequests] = useState<ShelterRequest[]>([]);
  const [category, setCategory] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const qs = category ? `?category=${encodeURIComponent(category)}` : '';
    api
      .openRequests(qs)
      .then((res) => setRequests(res.items))
      .finally(() => setLoading(false));
  }, [category]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-navy-900">Available Shelter Requests</h1>
          <p className="text-sm text-slate-600">
            Browse verified shelters needing winter supplies and pledge directly.
          </p>
        </div>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="input-field w-auto"
        >
          <option value="">All Categories</option>
          {ITEM_CATEGORIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : requests.length === 0 ? (
        <EmptyState
          title="No open requests right now"
          description="All shelter requests in this category have been matched!"
        />
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {requests.map((r) => (
            <div key={r.request_id} className="card flex flex-col justify-between gap-4">
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <h3 className="text-base font-bold text-navy-900">{r.shelter_name}</h3>
                    {r.shelter_verification_status && (
                      <StatusBadge value={r.shelter_verification_status} />
                    )}
                  </div>
                  <StatusBadge value={r.urgency} />
                </div>

                <div className="mt-3 rounded-xl bg-ice-50 p-3.5">
                  <p className="text-sm font-bold text-navy-900">
                    Needs {r.remaining_quantity} {r.category}
                  </p>
                  <p className="mt-0.5 text-xs text-slate-600">
                    Total requested: {r.requested_quantity} · Status: {r.status}
                  </p>
                </div>

                {r.notes && <p className="mt-3 text-xs text-slate-600">{r.notes}</p>}
                <p className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-slate-500">
                  <MapPin className="h-3.5 w-3.5 text-warm-600" />
                  Delivery Area: {r.delivery_area}
                </p>
              </div>

              <Link
                to={`/donor/donate?requestId=${r.request_id}&category=${encodeURIComponent(r.category)}`}
                className="btn-primary w-full"
              >
                Donate to This Request
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
