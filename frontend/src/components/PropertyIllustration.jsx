import React from 'react';

export function PropertyIllustration() {
  return <svg className="building-illustration" viewBox="0 0 600 400" role="img" aria-label="Architectural illustration of a three-storey PG building">
    <g stroke="#9a9275" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M24 295c56-15 98-17 157-13 92 6 178 13 262-5 49-10 90-14 133-8" fill="none" />
      <path d="M20 316c84-19 148-19 228-5 91 16 197 13 328-24" fill="none" />
      <path d="m72 338 172 40 281-87-169-36z" fill="#ded8c4" stroke="none" />
      <path d="m91 297 161 39 265-87-158-37z" fill="#e5dfca" />
      <path d="m114 151 251 61v126l-251-61z" fill="#d3cbb0" />
      <path d="m365 212 124-61v126l-124 61z" fill="#b9af90" />
      <path d="m114 151 124-61 251 61-124 61z" fill="#e2dac2" />
      <path d="m108 147 129-63 258 62-130 66-257-62z" fill="#eae3cc" />
      <path d="m108 150 257 62 130-66v7l-130 66-257-62z" fill="#b0a686" />
      <path d="m128 145 111-54 232 56-108 55z" fill="#c7bd9e" />
      <path d="m114 193 251 61 124-61m-375 42 251 61 124-61" fill="none" stroke="#a49a7a" />
      <g transform="matrix(1 .243 0 1 114 151)">
        {[0, 1, 2].map(floor => <g key={floor}>
          {[0, 1, 2, 3, 4, 5].map(bay => <g key={bay} transform={`translate(${12 + bay * 39} ${10 + floor * 42})`}>
            <rect width="25" height="25" fill="#777b5c" stroke="#82795d" />
            <path d="M12.5 0v25M0 13h25" fill="none" stroke="#b7b092" />
            <path d="M-2 27h29" fill="none" stroke="#8d8264" />
          </g>)}
        </g>)}
      </g>
      <g transform="matrix(1 -.49 0 1 365 212)">
        {[0, 1, 2].map(floor => <g key={floor}>
          {[0, 1, 2].map(bay => <g key={bay} transform={`translate(${12 + bay * 37} ${10 + floor * 42})`}>
            <rect width="24" height="25" fill="#77785a" stroke="#8c8265" />
            <path d="M12 0v25M0 13h24" fill="none" stroke="#a69d7f" />
          </g>)}
        </g>)}
      </g>
      <path d="m166 307 84 20 36-12-84-19z" fill="#c8bea0" />
      <path d="M61 290v-50m-15 24c-9-16 1-35 15-44 14 11 24 29 15 44-7 12-22 13-30 0z" fill="#a2a17c" />
      <path d="M531 279v-60m-19 26c-11-20 1-42 19-54 17 13 29 35 18 54-9 15-28 15-37 0z" fill="#a2a17c" />
      <path d="M61 245v43m470-71v60M36 304l25-5m474-12 30-8" fill="none" />
    </g>
  </svg>;
}
