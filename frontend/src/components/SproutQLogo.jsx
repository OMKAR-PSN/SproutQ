import React from 'react';

/**
 * SproutQ Quantum Leaf Logo Component
 * Recreates the quantum circuit leaf with node gradients and official SproutQ wordmark.
 */
export function SproutQIcon({ size = 38, className = '' }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 120 140"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
    >
      {/* Central Stem Line */}
      <path
        d="M60 125 V25"
        stroke="#162044"
        strokeWidth="3.5"
        strokeLinecap="round"
      />

      {/* Outer Leaf Contour */}
      <path
        d="M60 125 
           C 40 115, 25 95, 25 70 
           C 25 45, 42 32, 60 15 
           C 78 32, 95 45, 95 70 
           C 95 95, 80 115, 60 125 Z"
        stroke="#162044"
        strokeWidth="3.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        fill="none"
      />

      {/* Internal Circuit Traces */}
      {/* Left side branches */}
      <path d="M60 110 L42 98 L32 98" stroke="#162044" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M60 90 L45 78 L38 78" stroke="#162044" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M60 70 L48 58 L45 42" stroke="#162044" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M60 50 L52 42 L52 32" stroke="#162044" strokeWidth="2.5" strokeLinecap="round" />

      {/* Right side branches */}
      <path d="M60 100 L75 88 L84 88" stroke="#162044" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M60 80 L78 68 L80 54" stroke="#162044" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M60 60 L72 48 L72 38" stroke="#162044" strokeWidth="2.5" strokeLinecap="round" />

      {/* Circuit Nodes (Dots) - Gradient from Green (bottom) to Red (top) */}
      {/* Bottom root node (Green) */}
      <circle cx="60" cy="125" r="4.5" fill="#388e3c" stroke="#162044" strokeWidth="2" />

      {/* Lower nodes (Light Green & Gold) */}
      <circle cx="32" cy="98" r="3.5" fill="#689f38" stroke="#162044" strokeWidth="2" />
      <circle cx="42" cy="85" r="3.5" fill="#8cba27" stroke="#162044" strokeWidth="2" />
      <circle cx="28" cy="78" r="3.5" fill="#fbc02d" stroke="#162044" strokeWidth="2" />
      <circle cx="84" cy="88" r="3.5" fill="#7cb342" stroke="#162044" strokeWidth="2" />
      <circle cx="75" cy="74" r="3.5" fill="#c0ca33" stroke="#162044" strokeWidth="2" />

      {/* Mid nodes (Yellow & Amber) */}
      <circle cx="38" cy="78" r="3.5" fill="#fbc02d" stroke="#162044" strokeWidth="2" />
      <circle cx="26" cy="60" r="3.5" fill="#ffa726" stroke="#162044" strokeWidth="2" />
      <circle cx="80" cy="54" r="3.5" fill="#f57c00" stroke="#162044" strokeWidth="2" />
      <circle cx="88" cy="65" r="3.5" fill="#f57c00" stroke="#162044" strokeWidth="2" />
      <circle cx="45" cy="42" r="3.5" fill="#fb8c00" stroke="#162044" strokeWidth="2" />

      {/* Upper nodes (Orange & Red) */}
      <circle cx="52" cy="32" r="3.5" fill="#e65100" stroke="#162044" strokeWidth="2" />
      <circle cx="32" cy="42" r="3.5" fill="#f4511e" stroke="#162044" strokeWidth="2" />
      <circle cx="72" cy="38" r="3.5" fill="#f4511e" stroke="#162044" strokeWidth="2" />
      <circle cx="80" cy="42" r="3.5" fill="#e53935" stroke="#162044" strokeWidth="2" />
      <circle cx="68" cy="24" r="3.5" fill="#e53935" stroke="#162044" strokeWidth="2" />

      {/* Top Apex Node (Crimson Red) */}
      <circle cx="60" cy="15" r="4.5" fill="#d32f2f" stroke="#162044" strokeWidth="2" />
    </svg>
  );
}

export default function SproutQLogo({ size = 'medium', showSubtitle = true, layout = 'horizontal' }) {
  const iconSize = size === 'large' ? 64 : size === 'small' ? 28 : 38;
  const titleSize = size === 'large' ? 28 : size === 'small' ? 16 : 20;
  const subSize = size === 'large' ? 11 : size === 'small' ? 9 : 10;

  if (layout === 'vertical') {
    return (
      <div className="flex flex-col items-center justify-center text-center">
        <SproutQIcon size={84} />
        <div style={{ marginTop: 12 }}>
          <div style={{
            fontFamily: "'Plus Jakarta Sans', 'Inter', sans-serif",
            fontWeight: 800,
            fontSize: 32,
            letterSpacing: '-0.03em',
            lineHeight: 1.1,
          }}>
            <span style={{ color: '#162044' }}>Sprout</span>
            <span style={{ color: '#d94e28' }}>Q</span>
          </div>
          {showSubtitle && (
            <div style={{
              fontSize: 11,
              fontWeight: 800,
              color: '#546e7a',
              letterSpacing: '0.12em',
              textTransform: 'uppercase',
              marginTop: 6,
            }}>
              Quantum-Assisted Food Redistribution
            </div>
          )}
        </div>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: size === 'large' ? 14 : 10 }}>
      <SproutQIcon size={iconSize} />
      <div>
        <div style={{
          fontFamily: "'Plus Jakarta Sans', 'Inter', sans-serif",
          fontWeight: 800,
          fontSize: titleSize,
          letterSpacing: '-0.03em',
          lineHeight: 1.1,
        }}>
          <span style={{ color: '#162044' }}>Sprout</span>
          <span style={{ color: '#d94e28' }}>Q</span>
        </div>
        {showSubtitle && (
          <div style={{
            fontSize: subSize,
            fontWeight: 700,
            color: '#64748b',
            letterSpacing: '0.04em',
            marginTop: 2,
          }}>
            Quantum Food Redistribution &bull; Pune
          </div>
        )}
      </div>
    </div>
  );
}
