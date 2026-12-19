import React, { useEffect, useState } from 'react';
import { api } from '../../services/api';
import { VolunteerAssignment } from '../../types';
import { StatusBadge } from '../../components/StatusBadge';
import { EmptyState, LoadingSpinner } from '../../components/LoadingSpinner';
import { formatDateTime } from '../../utils/formatters';

export const CompletedTasksPage: React.FC = () => {
  const [items, setItems] = useState<VolunteerAssignment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .volunteerAssignments()
      .then((res) =>
        setItems(res.items.filter((a) => ['delivered', 'confirmed'].includes(a.delivery_status)))
      )
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Completed Deliveries</h1>
        <p className="text-sm text-slate-600">Archive of your delivered winter relief packages.</p>
      </div>

      {items.length === 0 ? (
        <EmptyState
          title="No completed deliveries yet"
          description="Your completed and shelter-confirmed deliveries will appear here."
        />
      ) : (
        <div className="grid gap-4">
          {items.map((a) => (
            <div key={a.assignment_id} className="card flex flex-wrap items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <h3 className="text-base font-bold text-navy-900">
                    {a.allocated_quantity} {a.category} → {a.delivery_details.shelter_name}
                  </h3>
                  <StatusBadge value={a.delivery_status} />
                </div>
                <p className="text-xs text-slate-500">
                  Delivered: {formatDateTime(a.delivered_at)}
                  {a.completed_at ? ` · Confirmed: ${formatDateTime(a.completed_at)}` : ''}
                </p>
                {a.delivery_notes && <p className="text-xs text-slate-600">{a.delivery_notes}</p>}
              </div>

              {a.proof_image_url && (
                <img
                  src={a.proof_image_url}
                  alt="Proof"
                  className="h-20 w-32 rounded-lg border border-slate-200 object-cover"
                />
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
