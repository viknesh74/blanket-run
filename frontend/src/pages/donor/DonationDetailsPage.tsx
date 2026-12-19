import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, MapPin, Sparkles } from 'lucide-react';
import { api } from '../../services/api';
import { Donation, MatchRecord } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { TrackingTimeline } from '../../components/TrackingTimeline';
import { LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDate } from '../../utils/formatters';

export const DonationDetailsPage: React.FC = () => {
  const { donationId } = useParams<{ donationId: string }>();
  const [donation, setDonation] = useState<Donation | null>(null);
  const [matches, setMatches] = useState<MatchRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    if (!donationId) return;
    try {
      const res = await api.donationDetails(donationId);
      setDonation(res.donation);
      setMatches(res.matches);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to load donation');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [donationId]);

  const handleRunMatch = async () => {
    if (!donation) return;
    await api.runMatching({ donation_id: donation.donation_id });
    await load();
  };

  if (loading) return <LoadingSpinner />;
  if (error || !donation) {
    return (
      <div className="card text-center">
        <p className="text-sm text-rose-600">{error || 'Donation not found'}</p>
        <Link to="/donor/donations" className="btn-outline mt-4">Back to My Donations</Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Link to="/donor/donations" className="inline-flex items-center gap-1.5 text-sm font-semibold text-navy-800 hover:text-warm-600">
        <ArrowLeft className="h-4 w-4" />
        Back to My Donations
      </Link>

      <div className="card grid gap-6 md:grid-cols-12">
        <div className="space-y-3 md:col-span-8">
          <div className="flex flex-wrap items-center gap-3">
            <h1 className="text-2xl font-extrabold text-navy-900">
              {donation.quantity} {donation.category}
            </h1>
            <StatusBadge value={donation.status} />
          </div>
          <p className="text-sm text-slate-600">
            Condition: <strong>{donation.condition}</strong> · Available remaining:{' '}
            <strong>{donation.available_quantity}</strong> / {donation.quantity}
          </p>
          <p className="inline-flex items-center gap-1.5 text-sm text-slate-600">
            <MapPin className="h-4 w-4 text-warm-600" />
            {donation.pickup_location}
          </p>
          {donation.notes && (
            <p className="rounded-xl bg-slate-50 p-3 text-sm text-slate-700">{donation.notes}</p>
          )}
          <p className="text-xs text-slate-400">Created {formatDate(donation.created_at)}</p>

          {donation.available_quantity > 0 && donation.status !== 'Cancelled' && (
            <button type="button" onClick={handleRunMatch} className="btn-primary">
              <Sparkles className="h-4 w-4" />
              Run Matching Engine Now
            </button>
          )}
        </div>

        {donation.image_url && (
          <div className="md:col-span-4">
            <img
              src={donation.image_url}
              alt={donation.category}
              className="h-48 w-full rounded-xl border border-slate-200 object-cover"
            />
          </div>
        )}
      </div>

      <div className="space-y-4">
        <h2 className="text-lg font-extrabold text-navy-900">Allocated Shelter Matches ({matches.length})</h2>
        {matches.length === 0 ? (
          <div className="card text-sm text-slate-500">
            No matches allocated yet. Your donation is queued for automatic shelter matching.
          </div>
        ) : (
          matches.map((m) => (
            <div key={m.match_id} className="card space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-base font-bold text-navy-900">
                    {m.allocated_quantity} {m.category} → {m.shelter_name || 'Partner Shelter'}
                  </p>
                  <p className="text-xs text-slate-500">
                    Match ID: {m.match_id} · Delivery area: {m.delivery_area || 'Local'}
                  </p>
                </div>
                <StatusBadge value={m.status} />
              </div>

              <TrackingTimeline status={m.status} shelterConfirmed={m.shelter_confirmed} />

              {m.assignment?.proof_image_url && (
                <div>
                  <p className="mb-1.5 text-xs font-semibold text-slate-600">Volunteer Delivery Proof:</p>
                  <img
                    src={m.assignment.proof_image_url}
                    alt="Delivery proof"
                    className="h-36 rounded-xl border border-slate-200 object-cover"
                  />
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};
