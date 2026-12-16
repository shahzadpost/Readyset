// Simple line icons for the test player. Our own drawings, not copied from any other test player.
type P = { size?: number };
const s = (size = 30) => ({ width: size, height: size, 'aria-hidden': true as const, focusable: false as const });

export const Zoom = ({ size }: P) => (
  <svg viewBox="0 0 32 32" {...s(size)}>
    <circle cx="13" cy="13" r="10" fill="#fff" />
    <path d="M13 8v10M8 13h10" stroke="#0b5d5c" strokeWidth="3" strokeLinecap="round" />
    <path d="M21 21l8 8" stroke="#fff" strokeWidth="4" strokeLinecap="round" />
  </svg>
);

export const GridIcon = ({ size }: P) => (
  <svg viewBox="0 0 32 24" {...s(size)} height={(size ?? 30) * 0.75}>
    {[0, 1, 2].map((r) =>
      [0, 1, 2, 3].map((c) => <rect key={`${r}${c}`} x={c * 8 + 1} y={r * 8 + 1} width="6" height="6" rx="1" fill="currentColor" />),
    )}
  </svg>
);

export const Speaker = ({ size, muted }: P & { muted?: boolean }) => (
  <svg viewBox="0 0 32 32" {...s(size)}>
    <path d="M4 12h6l8-7v22l-8-7H4z" fill="currentColor" />
    {muted ? (
      <path d="M22 11l8 10M30 11l-8 10" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    ) : (
      <>
        <path d="M22 11a7 7 0 0 1 0 10" stroke="currentColor" strokeWidth="2.5" fill="none" strokeLinecap="round" />
        <path d="M25 7a12 12 0 0 1 0 18" stroke="currentColor" strokeWidth="2.5" fill="none" strokeLinecap="round" />
      </>
    )}
  </svg>
);

export const Play = ({ size, playing }: P & { playing?: boolean }) => (
  <svg viewBox="0 0 32 32" {...s(size)}>
    {playing ? (
      <>
        <rect x="8" y="6" width="5" height="20" rx="1" fill="currentColor" />
        <rect x="19" y="6" width="5" height="20" rx="1" fill="currentColor" />
      </>
    ) : (
      <path d="M9 5l18 11-18 11z" fill="currentColor" />
    )}
  </svg>
);

export const RulerIcon = ({ size }: P) => (
  <svg viewBox="0 0 40 24" {...s(size)} width={(size ?? 30) * 1.4}>
    <rect x="2" y="7" width="36" height="11" rx="2" fill="currentColor" />
    {Array.from({ length: 9 }, (_, i) => (
      <rect key={i} x={5 + i * 3.8} y="7" width="1.4" height={i % 2 ? 3 : 5} fill="#0b5d5c" />
    ))}
  </svg>
);

export const CalcIcon = ({ size }: P) => (
  <svg viewBox="0 0 24 30" {...s(size)} width={(size ?? 30) * 0.8}>
    <rect x="2" y="2" width="20" height="26" rx="3" fill="none" stroke="currentColor" strokeWidth="2.5" />
    <rect x="5.5" y="5.5" width="13" height="6" rx="1" fill="currentColor" />
    {[0, 1, 2].flatMap((r) => [0, 1, 2].map((c) => <circle key={`${r}${c}`} cx={7 + c * 5} cy={16 + r * 4.5} r="1.6" fill="currentColor" />))}
  </svg>
);

export const ProtractorIcon = ({ size }: P) => (
  <svg viewBox="0 0 36 24" {...s(size)} width={(size ?? 30) * 1.3}>
    <path d="M3 20a15 15 0 0 1 30 0z" fill="none" stroke="currentColor" strokeWidth="3" />
    <path d="M10 20a8 8 0 0 1 16 0" fill="none" stroke="currentColor" strokeWidth="2" />
    <path d="M18 20V6" stroke="currentColor" strokeWidth="2" />
  </svg>
);

export const FlagIcon = ({ size, on }: P & { on?: boolean }) => (
  <svg viewBox="0 0 32 32" {...s(size)}>
    <path d="M7 4v25" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    <path d="M8 5h18l-5 7 5 7H8z" fill={on ? '#f6c445' : 'none'} stroke="currentColor" strokeWidth="2.5" strokeLinejoin="round" />
  </svg>
);

export const Arrow = ({ size, left }: P & { left?: boolean }) => (
  <svg viewBox="0 0 20 32" {...s(size)} width={(size ?? 30) * 0.6}>
    <path d={left ? 'M16 4L4 16l12 12z' : 'M4 4l12 12L4 28z'} fill="currentColor" opacity=".85" />
  </svg>
);

export const Lock = () => (
  <svg viewBox="0 0 40 48" width="44" height="52" aria-hidden="true">
    <path d="M10 22v-8a10 10 0 0 1 20 0v8" fill="none" stroke="#0b5d5c" strokeWidth="5" />
    <rect x="4" y="21" width="32" height="24" rx="4" fill="#0b5d5c" />
  </svg>
);

export const StopSign = () => (
  <svg viewBox="0 0 120 120" width="140" height="140" aria-hidden="true">
    <polygon points="35,4 85,4 116,35 116,85 85,116 35,116 4,85 4,35" fill="#c8402f" stroke="#fff" strokeWidth="4" />
    {/* raised hand */}
    <g fill="#fff">
      <rect x="42" y="28" width="8" height="30" rx="4" />
      <rect x="51" y="22" width="8" height="34" rx="4" />
      <rect x="60" y="24" width="8" height="32" rx="4" />
      <rect x="69" y="30" width="8" height="28" rx="4" />
      <path d="M42 50h35v8c0 9-7 16-17 16s-18-6-18-14z" />
      <rect x="30" y="46" width="8" height="20" rx="4" transform="rotate(-35 34 56)" />
    </g>
    <text x="60" y="100" textAnchor="middle" fontSize="20" fontWeight="700" fill="#fff" fontFamily="Lexend, Arial, sans-serif">
      Stop
    </text>
  </svg>
);
