import React from 'react';

interface BrandLogoProps {
  light?: boolean;
  showTagline?: boolean;
  size?: 'sm' | 'md' | 'lg';
}

export const BrandLogo: React.FC<BrandLogoProps> = ({
  light = false,
  showTagline = false,
  size = 'md',
}) => {
  const iconSize = size === 'sm' ? 'h-8 w-8' : size === 'lg' ? 'h-12 w-12' : 'h-10 w-10';
  const titleSize = size === 'sm' ? 'text-base' : size === 'lg' ? 'text-xl' : 'text-lg';

  return (
    <div className="inline-flex items-center gap-3">
      <svg
        viewBox="0 0 64 64"
        fill="none"
        className={`${iconSize} shrink-0`}
        aria-hidden="true"
      >
        <rect width="64" height="64" rx="16" fill={light ? '#162B4D' : '#0F1F38'} />
        <path
          d="M32 10L51 17.5V31.5C51 43.2 42.9 52.6 32 56C21.1 52.6 13 43.2 13 31.5V17.5L32 10Z"
          fill="#1D3557"
          stroke="#A8D0E6"
          strokeWidth="2.4"
        />
        <path
          d="M22 28C22 24.6863 24.6863 22 28 22H36C39.3137 22 42 24.6863 42 28V31H22V28Z"
          fill="#EA580C"
        />
        <rect x="21" y="33" width="22" height="5" rx="2.5" fill="#F97316" />
        <path
          d="M22 40H42V42C42 44.2091 40.2091 46 38 46H26C23.7909 46 22 44.2091 22 42V40Z"
          fill="#EAF4FB"
        />
        <circle cx="32" cy="17" r="2.2" fill="#F97316" />
      </svg>
      <div className="leading-tight">
        <span className={`block font-extrabold tracking-tight ${titleSize} ${light ? 'text-white' : 'text-navy-900'}`}>
          Blanket <span className="text-warm-500">Run</span>
        </span>
        {showTagline && (
          <span className={`block text-[11px] font-medium ${light ? 'text-ice-200' : 'text-slate-500'}`}>
            Donate Warmth. Deliver Hope.
          </span>
        )}
      </div>
    </div>
  );
};
