import React from 'react';

export function BrandMark({ size = 40 }) {
  return <svg width={size} height={size} viewBox="0 0 48 48" aria-hidden="true" className="brand-mark">
    <rect width="48" height="48" rx="11" fill="currentColor" />
    <g fill="none" stroke="var(--on-accent, #171910)" strokeWidth="2.7" strokeLinecap="round" strokeLinejoin="round">
      <path d="M9 23 24 10l15 13M14 20v17h20V20M21 37V25h6v12" />
    </g>
  </svg>;
}

export function Brand({ logo, name = 'Haven' }) {
  return <span className="brand">{logo ? <img className="property-brand-logo" src={logo} alt="" /> : <BrandMark />}
    <span className="brand-text"><strong>{name}</strong><small>PG MANAGEMENT</small></span></span>;
}
