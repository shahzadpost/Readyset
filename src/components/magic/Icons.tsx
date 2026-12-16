import type { BadgeIcon } from '@/lib/engine/rewards';
import type { DomainId } from '@/lib/types';

const BADGE: Record<BadgeIcon, React.ReactNode> = {
  rocket: <path d="M12 2c3 2 5 6 4 11l-2 3h-4l-2-3C7 8 9 4 12 2zM10 16l-3 4 4-1M14 16l3 4-4-1M12 8.5a1.5 1.5 0 1 0 0 .01" />,
  bolt: <path d="M13 2 5 13h6l-1 9 8-11h-6z" />,
  flag: <path d="M5 21V4M5 4h11l-2 4 2 4H5" />,
  target: <path d="M12 3a9 9 0 1 0 .01 0M12 7a5 5 0 1 0 .01 0M12 11a1 1 0 1 0 .01 0" />,
  moon: <path d="M20 14A8 8 0 1 1 10 4a6 6 0 0 0 10 10z" />,
  flame: <path d="M12 22c-4 0-7-3-7-7 0-4 4-6 4-11 3 2 5 4 5 7 1-1 2-2 2-4 2 2 3 5 3 8 0 4-3 7-7 7z" />,
  gem: <path d="M6 3h12l4 6-10 12L2 9zM2 9h20M9 3l3 18M15 3l-3 18" />,
  crown: <path d="M3 18h18M4 16 3 7l5 4 4-6 4 6 5-4-1 9z" />,
  up: <path d="M4 18 10 12l4 4 6-8M14 8h6v6" />,
  compass: <path d="M12 3a9 9 0 1 0 .01 0M15.5 8.5 13.5 13.5 8.5 15.5 10.5 10.5z" />,
  star: <path d="M12 3l2.7 5.6 6.3.9-4.5 4.4 1 6.1-5.5-2.9L6.5 20l1-6.1L3 9.5l6.3-.9z" />,
  trophy: <path d="M7 4h10v5a5 5 0 0 1-10 0zM7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4M12 14v4M8 21h8" />,
};

export function BadgeGlyph({ icon, size = 30 }: { icon: BadgeIcon; size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {BADGE[icon]}
    </svg>
  );
}

const DOMAIN: Record<DomainId, React.ReactNode> = {
  numeracy: (
    <>
      <path d="M8 4v8M4 8h8" />
      <path d="M15 16l5 5M20 16l-5 5" />
      <path d="M14 7h7" />
      <path d="M4 18h8" />
    </>
  ),
  conventions: <path d="M4 19 9 5l5 14M6 14h6M15 9h5a2 2 0 0 1 0 4h-5V9zm0 4h5.5a2.5 2.5 0 0 1 0 5H15z" />,
  reading: <path d="M3 5c3-1 6-1 9 1 3-2 6-2 9-1v14c-3-1-6-1-9 1-3-2-6-2-9-1zM12 6v14" />,
  writing: <path d="M4 20l4-1L19 8l-3-3L5 16zM14 7l3 3M4 20h16" />,
};

export function DomainGlyph({ id, size = 34 }: { id: DomainId; size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {DOMAIN[id]}
    </svg>
  );
}

export const StarIcon = ({ size = 18 }: { size?: number }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
    <path d="M12 2.5l2.9 6 6.6.8-4.9 4.6 1.3 6.6L12 17.2l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z" fill="#ffc83d" stroke="#e8a300" strokeWidth="1" strokeLinejoin="round" />
  </svg>
);
