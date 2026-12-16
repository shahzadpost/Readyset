import { RANKS } from '@/lib/engine/rewards';

/**
 * The child's companion. It grows with their stars: Stardust, Spark, Comet, Shooting star, Supernova, Galaxy.
 * Pure SVG and CSS (no images, no canvas) so it is light on older tablets. Years 3 and 5 get a friendly face.
 */
export function Companion({ rank, size = 120, face = true }: { rank: number; size?: number; face?: boolean }) {
  const star5 = 'M50 24 L57 41 L76 42 L61 54 L66 73 L50 62 L34 73 L39 54 L24 42 L43 41 Z';
  return (
    <svg
      className={`comp r${rank}`}
      width={size}
      height={size}
      viewBox="0 0 100 100"
      role="img"
      aria-label={`Companion: ${RANKS[rank].name}`}
    >
      <defs>
        <radialGradient id="cg-core" cx="40%" cy="35%" r="70%">
          <stop offset="0" stopColor="#fffbe8" />
          <stop offset=".45" stopColor="#ffd75e" />
          <stop offset="1" stopColor="#f59e0b" />
        </radialGradient>
        <radialGradient id="cg-glow">
          <stop offset="0" stopColor="#ffe28a" stopOpacity=".75" />
          <stop offset="1" stopColor="#ffe28a" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="cg-tail" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#7de3dc" stopOpacity="0" />
          <stop offset="1" stopColor="#7de3dc" stopOpacity=".85" />
        </linearGradient>
        <linearGradient id="cg-arm" x1="0" x2="1">
          <stop offset="0" stopColor="#a78bfa" stopOpacity=".9" />
          <stop offset="1" stopColor="#5eead4" stopOpacity="0" />
        </linearGradient>
      </defs>
      <g className="comp-float">
        <circle className="comp-glow" cx="50" cy="50" r={30 + rank * 3} fill="url(#cg-glow)" />
        {rank === 5 && (
          <g className="comp-spin">
            <path d="M50 50 C 70 30, 92 44, 86 62" stroke="url(#cg-arm)" strokeWidth="7" fill="none" strokeLinecap="round" />
            <path d="M50 50 C 30 70, 8 56, 14 38" stroke="url(#cg-arm)" strokeWidth="7" fill="none" strokeLinecap="round" />
          </g>
        )}
        {(rank === 2 || rank === 3) && <path d="M8 8 L42 44 L36 50 Z" fill="url(#cg-tail)" />}
        {rank >= 4 && (
          <g className="comp-rays">
            {Array.from({ length: 12 }, (_, i) => (
              <line
                key={i}
                x1="50"
                y1={rank === 5 ? 12 : 14}
                x2="50"
                y2="22"
                stroke="#ffe08a"
                strokeWidth="2.4"
                strokeLinecap="round"
                transform={`rotate(${i * 30} 50 50)`}
              />
            ))}
          </g>
        )}
        {rank >= 3 ? (
          <path d={star5} fill="url(#cg-core)" stroke="#f8b400" strokeWidth="1.5" strokeLinejoin="round" />
        ) : (
          <circle cx="50" cy="50" r={14 + rank * 3} fill="url(#cg-core)" />
        )}
        {face && (
          <g className="comp-face" fill="#5b3a00">
            <ellipse className="comp-eye" cx="45" cy="49" rx="2.2" ry="3" />
            <ellipse className="comp-eye" cx="55" cy="49" rx="2.2" ry="3" />
            <path d="M46 55 Q50 58.5 54 55" stroke="#5b3a00" strokeWidth="1.8" fill="none" strokeLinecap="round" />
            <circle cx="41" cy="54" r="2" fill="#ff9f8a" opacity=".7" />
            <circle cx="59" cy="54" r="2" fill="#ff9f8a" opacity=".7" />
          </g>
        )}
        {rank >= 1 && (
          <g className="comp-orbit">
            <path d="M82 30 l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z" fill="#fff6cf" />
            {rank >= 2 && <circle cx="18" cy="70" r="2.2" fill="#c4b5fd" />}
            {rank >= 4 && <circle cx="80" cy="78" r="1.8" fill="#99f6e4" />}
          </g>
        )}
      </g>
    </svg>
  );
}
