import React from 'react';
import { CheckCircle2, PackageCheck, Truck, UserCheck, Clock, Sparkles, XCircle } from 'lucide-react';

const STEPS = [
  { key: 'Pending', label: 'Pending', icon: Clock },
  { key: 'Matched', label: 'Matched', icon: Sparkles },
  { key: 'Pickup Assigned', label: 'Pickup Assigned', icon: UserCheck },
  { key: 'Collected', label: 'Collected', icon: PackageCheck },
  { key: 'In Transit', label: 'In Transit', icon: Truck },
  { key: 'Delivered', label: 'Delivered', icon: CheckCircle2 },
];

export const TrackingTimeline: React.FC<{
  status: string;
  shelterConfirmed?: boolean;
}> = ({ status, shelterConfirmed = false }) => {
  if (status === 'Cancelled') {
    return (
      <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-semibold text-rose-700">
        <XCircle className="h-4 w-4" />
        Cancelled
      </div>
    );
  }

  const currentIdx = Math.max(
    0,
    STEPS.findIndex((s) => s.key === status)
  );

  return (
    <div className="space-y-3">
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-6">
        {STEPS.map((step, idx) => {
          const Icon = step.icon;
          const reached = idx <= currentIdx;
          const isCurrent = idx === currentIdx;
          return (
            <div
              key={step.key}
              className={`flex flex-col items-center rounded-xl border p-2.5 text-center transition-colors ${
                reached
                  ? isCurrent
                    ? 'border-warm-500 bg-warm-50 text-warm-700'
                    : 'border-navy-700/20 bg-ice-100 text-navy-900'
                  : 'border-slate-200 bg-slate-50 text-slate-400'
              }`}
            >
              <Icon className={`h-4 w-4 ${reached ? (isCurrent ? 'text-warm-600' : 'text-navy-800') : 'text-slate-400'}`} />
              <span className="mt-1.5 text-[11px] font-semibold leading-tight">{step.label}</span>
            </div>
          );
        })}
      </div>
      {shelterConfirmed && (
        <div className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-800">
          <CheckCircle2 className="h-3.5 w-3.5" />
          Receipt Confirmed by Shelter
        </div>
      )}
    </div>
  );
};
