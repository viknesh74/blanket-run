import React from 'react';
import { LucideIcon } from 'lucide-react';

interface StatCardProps {
  label: string;
  value: string | number;
  sublabel?: string;
  icon: LucideIcon;
  accent?: 'navy' | 'orange' | 'ice' | 'emerald';
}

const ACCENT_MAP = {
  navy: 'bg-navy-900 text-white',
  orange: 'bg-warm-600 text-white',
  ice: 'bg-ice-100 text-navy-800',
  emerald: 'bg-emerald-600 text-white',
};

export const StatCard: React.FC<StatCardProps> = ({
  label,
  value,
  sublabel,
  icon: Icon,
  accent = 'ice',
}) => {
  return (
    <div className="card flex items-start justify-between gap-4 p-5 transition-shadow hover:shadow-elevated">
      <div>
        <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">{label}</p>
        <p className="mt-1.5 text-2xl font-extrabold text-navy-900 sm:text-3xl">{value}</p>
        {sublabel && <p className="mt-1 text-xs text-slate-500">{sublabel}</p>}
      </div>
      <div className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${ACCENT_MAP[accent]}`}>
        <Icon className="h-5 w-5" />
      </div>
    </div>
  );
};
