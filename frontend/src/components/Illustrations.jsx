// Consistent flat-vector illustration style used across JanMitra AI pages.
// All art is inline SVG so it scales crisply and needs no external files.

export function LogoMark({ size = 46 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-label="JanMitra AI robot logo" role="img">
      <defs>
        <clipPath id="jmBadge">
          <circle cx="32" cy="32" r="31" />
        </clipPath>
      </defs>
      <circle cx="32" cy="32" r="30.5" fill="#073F32" stroke="#0F7653" strokeWidth="1.5" />
      <g clipPath="url(#jmBadge)">
        {/* antenna */}
        <rect x="31" y="8" width="2" height="7" rx="1" fill="#F7FAF8" />
        <circle cx="32" cy="7" r="3.3" fill="#F28C28" />
        {/* side ears */}
        <rect x="8" y="23" width="7" height="14" rx="3.5" fill="#F7FAF8" />
        <rect x="49" y="23" width="7" height="14" rx="3.5" fill="#F7FAF8" />
        {/* head */}
        <rect x="13" y="15" width="38" height="27" rx="12" fill="#F7FAF8" />
        {/* visor */}
        <rect x="17" y="19" width="30" height="18" rx="8" fill="#073F32" />
        <path d="M23 29q3.5-4.5 7 0" fill="none" stroke="#F7FAF8" strokeWidth="2.8" strokeLinecap="round" />
        <path d="M34 29q3.5-4.5 7 0" fill="none" stroke="#F7FAF8" strokeWidth="2.8" strokeLinecap="round" />
        <path d="M27.5 33q4.5 4.5 9 0" fill="none" stroke="#F7FAF8" strokeWidth="2.8" strokeLinecap="round" />
        {/* body */}
        <path d="M17 43q15-7 30 0v13H17Z" fill="#F7FAF8" />
        {/* Ashoka Chakra */}
        <circle cx="32" cy="49" r="3.4" fill="none" stroke="#1B4F9C" strokeWidth="0.9" />
        <g stroke="#1B4F9C" strokeWidth="0.6">
          <path d="M32 45.6v6.8M28.6 49h6.8M29.6 46.6l4.8 4.8M34.4 46.6l-4.8 4.8" />
        </g>
        {/* tricolour ribbon */}
        <path d="M8 52q22-11 48-4-16 11-48 10Z" fill="#F28C28" />
        <path d="M8 56q24-10 48-3-18 10-48 8Z" fill="#F7FAF8" />
        <path d="M8 60q24-9 48-2-19 8-48 6Z" fill="#0F7653" />
      </g>
    </svg>
  );
}

export function ParliamentArt() {
  return (
    <svg viewBox="0 0 640 260" className="parliament-art" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Illustration of the Indian Parliament building with the national flag and a tricolour ribbon">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#DDEDF6" />
          <stop offset="100%" stopColor="#F3FAF6" />
        </linearGradient>
        <linearGradient id="ribbonG" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#F28C28" />
          <stop offset="50%" stopColor="#F7FAF8" />
          <stop offset="100%" stopColor="#0F7653" />
        </linearGradient>
      </defs>
      <rect width="640" height="260" fill="url(#sky)" />
      <circle cx="535" cy="52" r="30" fill="#FFF4D6" opacity="0.85" />
      <path d="M0 210c60-30 120-26 180-6s120 20 180-4 160-24 280 6v54H0Z" fill="#CFE8D8" />
      {/* tricolour ribbon */}
      <path d="M430 18c60-26 130-30 210-2v34c-74-26-142-22-198 6Z" fill="url(#ribbonG)" opacity="0.95" />
      <path d="M430 52c68-28 138-30 210-2" fill="none" stroke="#152B28" strokeOpacity="0.08" strokeWidth="2" />
      {/* flag */}
      <rect x="404" y="18" width="3" height="92" fill="#152B28" />
      <path d="M407 20h74v24h-74z" fill="#F28C28" />
      <path d="M407 44h74v24h-74z" fill="#F7FAF8" />
      <path d="M407 68h74v24h-74z" fill="#0F7653" />
      <circle cx="444" cy="56" r="6" fill="none" stroke="#152B28" strokeWidth="1.4" />
      <path d="M438 56h12M444 50v12" stroke="#152B28" strokeWidth="1" />
      {/* parliament dome and building */}
      <ellipse cx="300" cy="116" rx="104" ry="18" fill="#E8B77A" />
      <path d="M198 116q102-58 204 0Z" fill="#F2CE9E" />
      <path d="M220 112q80-42 160 0Z" fill="#F8DDBA" />
      {[224, 252, 280, 308, 336, 364].map((x) => (
        <g key={x}>
          <rect x={x} y="122" width="10" height="46" rx="2" fill="#EBC08E" />
          <rect x={x + 2} y="126" width="6" height="8" rx="1" fill="#9A6A3E" opacity="0.6" />
        </g>
      ))}
      <path d="M190 168h220v10H190z" fill="#D9A870" />
      <path d="M176 178h248v10H176z" fill="#F2CE9E" />
      <rect x="150" y="188" width="300" height="44" rx="4" fill="#EFD2A9" />
      {[166, 196, 226, 256, 286, 316, 346, 376, 406].map((x) => (
        <rect key={x} x={x} y="196" width="14" height="28" rx="7" fill="#C99462" />
      ))}
      <path d="M140 232h320v8H140z" fill="#B98757" />
      {/* trees */}
      {[[90, 208], [128, 216], [540, 212], [578, 218]].map(([x, y], i) => (
        <g key={i}>
          <circle cx={x} cy={y} r="16" fill="#5C9E73" />
          <circle cx={x + 10} cy={y + 4} r="12" fill="#79B58C" />
          <rect x={x - 1} y={y + 12} width="3" height="14" fill="#6B5136" />
        </g>
      ))}
    </svg>
  );
}

export function RobotLaptop() {
  return (
    <svg viewBox="0 0 300 220" className="feature-art" role="img" aria-label="Friendly robot with a laptop">
      <defs>
        <linearGradient id="bot" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#FFFFFF" />
          <stop offset="100%" stopColor="#DDE9E4" />
        </linearGradient>
      </defs>
      <ellipse cx="150" cy="204" rx="92" ry="12" fill="#BFD9CC" opacity="0.6" />
      <rect x="98" y="60" width="104" height="82" rx="28" fill="url(#bot)" stroke="#8FBBA6" strokeWidth="2" />
      <rect x="112" y="78" width="76" height="44" rx="18" fill="#173B35" />
      <circle cx="134" cy="98" r="6" fill="#7BE0AC" />
      <circle cx="166" cy="98" r="6" fill="#7BE0AC" />
      <path d="M136 112q14 12 28 0" fill="none" stroke="#7BE0AC" strokeWidth="3" strokeLinecap="round" />
      <rect x="140" y="44" width="20" height="12" rx="5" fill="#0F7653" />
      <circle cx="150" cy="42" r="5" fill="#F28C28" />
      <path d="M96 88q-16 4-10 20" fill="none" stroke="#8FBBA6" strokeWidth="5" strokeLinecap="round" />
      <path d="M204 88q16 4 10 20" fill="none" stroke="#8FBBA6" strokeWidth="5" strokeLinecap="round" />
      <rect x="126" y="142" width="48" height="34" rx="12" fill="url(#bot)" stroke="#8FBBA6" strokeWidth="2" />
      <path d="M108 176h84l18 28H90Z" fill="#2C4A44" />
      <rect x="74" y="196" width="152" height="8" rx="4" fill="#173B35" />
      <rect x="180" y="150" width="74" height="48" rx="4" fill="#EAF3EE" stroke="#0F7653" strokeWidth="2" />
      <rect x="188" y="158" width="58" height="32" rx="2" fill="#F7FAF8" />
      <path d="M196 168h34M196 176h24" stroke="#0F7653" strokeWidth="2" strokeLinecap="round" />
      <rect x="170" y="196" width="94" height="5" rx="2" fill="#173B35" />
      <g>
        <rect x="222" y="48" width="52" height="34" rx="12" fill="#D9F2E3" stroke="#0F7653" strokeWidth="1.5" />
        <path d="M232 70l6-10 8 14 6-8 8 4" fill="none" stroke="#0F7653" strokeWidth="2" strokeLinecap="round" />
      </g>
    </svg>
  );
}

export function MicWave() {
  return (
    <svg viewBox="0 0 300 220" className="feature-art" role="img" aria-label="Microphone with an audio waveform">
      <defs>
        <linearGradient id="mic" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#8B5CF6" />
          <stop offset="100%" stopColor="#5B21B6" />
        </linearGradient>
      </defs>
      <ellipse cx="150" cy="204" rx="86" ry="10" fill="#D8CBF6" opacity="0.7" />
      {[26, 42, 58, 74, 226, 242, 258, 274].map((x, i) => (
        <rect key={x} x={x} y={102 - (i % 4) * 12} width="6" height={36 + (i % 4) * 24} rx="3" fill="#A78BFA" opacity="0.8" />
      ))}
      <rect x="126" y="42" width="48" height="94" rx="24" fill="url(#mic)" />
      <path d="M108 108a42 42 0 0 0 84 0" fill="none" stroke="url(#mic)" strokeWidth="10" strokeLinecap="round" />
      <rect x="146" y="148" width="8" height="30" rx="4" fill="#5B21B6" />
      <rect x="120" y="176" width="60" height="8" rx="4" fill="#5B21B6" />
    </svg>
  );
}

export function FarmerArt() {
  return (
    <svg viewBox="0 0 240 180" className="scheme-art" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Indian farmer standing confidently in a green field">
      <defs>
        <linearGradient id="fmSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#D9EEF7" /><stop offset="100%" stopColor="#F1F8EE" />
        </linearGradient>
        <linearGradient id="fmField" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#A8D68E" /><stop offset="100%" stopColor="#4F9A5C" />
        </linearGradient>
        <linearGradient id="fmShirt" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FFFFFF" /><stop offset="100%" stopColor="#D3E1DD" />
        </linearGradient>
        <linearGradient id="fmSkin" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#F2C79B" /><stop offset="100%" stopColor="#C98858" />
        </linearGradient>
        <linearGradient id="fmTurban" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#F8C266" /><stop offset="100%" stopColor="#D9761E" />
        </linearGradient>
        <filter id="fmSoft"><feGaussianBlur stdDeviation="3" /></filter>
      </defs>
      <rect width="240" height="180" fill="url(#fmSky)" />
      <circle cx="202" cy="34" r="17" fill="#FFF1C9" opacity="0.9" />
      <path d="M0 104q60-26 120-6t120-12v94H0Z" fill="url(#fmField)" />
      <path d="M0 132q60-22 120-4t120-10" fill="none" stroke="#7FC06C" strokeWidth="6" opacity="0.45" />
      <path d="M0 152q60-20 120-2t120-8" fill="none" stroke="#3E8449" strokeWidth="7" opacity="0.5" />
      {[26, 44, 196, 214].map((x, i) => (
        <g key={x}>
          <path d={`M${x} 168q-8-24 0-42 9 18 0 42`} fill="#3E8A4B" />
          <path d={`M${x + 9} 172q-9-22-2-40 10 18 2 40`} fill="#6BB573" />
          <circle cx={x + 2} cy={128 - i} r="4" fill="#E7B95C" />
        </g>
      ))}
      <ellipse cx="120" cy="164" rx="54" ry="9" fill="#265C34" opacity="0.28" filter="url(#fmSoft)" />
      {/* farmer */}
      <path d="M93 164q4-36 27-36t27 36Z" fill="url(#fmShirt)" stroke="#B9CFC5" strokeWidth="1.5" />
      <path d="M120 130v34" stroke="#C4D6CE" strokeWidth="2" />
      <rect x="114" y="98" width="12" height="12" rx="4" fill="url(#fmSkin)" />
      <circle cx="120" cy="78" r="22" fill="url(#fmSkin)" />
      <circle cx="99" cy="80" r="4" fill="#C98858" /><circle cx="141" cy="80" r="4" fill="#C98858" />
      <path d="M106 72q5-4 10 0M125 72q5-4 10 0" fill="none" stroke="#4A3324" strokeWidth="2.2" strokeLinecap="round" />
      <circle cx="112" cy="78" r="2" fill="#2E2118" /><circle cx="131" cy="78" r="2" fill="#2E2118" />
      <path d="M114 90q6 6 12 0" fill="none" stroke="#8A4A32" strokeWidth="2.2" strokeLinecap="round" />
      <path d="M108 86q5-4 11 0 5-4 12 0-6 5-12 2-6 3-11-2Z" fill="#5A3A2A" opacity="0.85" />
      {/* turban */}
      <path d="M96 66q2-28 24-28t24 28q-24-10-48 0Z" fill="url(#fmTurban)" />
      <path d="M100 60q20-9 40 0M103 52q17-8 34 0" fill="none" stroke="#B85F16" strokeWidth="2.5" opacity="0.65" />
      <path d="M117 38q3-10 6 0" fill="none" stroke="#C9681A" strokeWidth="4" strokeLinecap="round" />
      {/* crossed arms */}
      <path d="M96 114q22-12 44 2 6 4 3 10-3 5-9 3-20-10-37-3-7 2-8-4-1-5 7-8Z" fill="url(#fmShirt)" stroke="#B9CFC5" strokeWidth="1.4" />
      <path d="M144 112q-22-10-43 4-5 4-2 10 3 5 9 3 20-11 35-4 7 2 8-4 1-5-7-9Z" fill="#E8F0EC" stroke="#B9CFC5" strokeWidth="1.4" />
      <ellipse cx="137" cy="128" rx="9" ry="6" fill="url(#fmSkin)" transform="rotate(12 137 128)" />
      <ellipse cx="104" cy="128" rx="9" ry="6" fill="url(#fmSkin)" transform="rotate(-12 104 128)" />
    </svg>
  );
}

export function HealthArt() {
  return (
    <svg viewBox="0 0 240 180" className="scheme-art" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Doctor with healthcare shield">
      <defs>
        <linearGradient id="hBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#D8ECFA" /><stop offset="100%" stopColor="#EFF7FC" />
        </linearGradient>
        <linearGradient id="hCoat" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FFFFFF" /><stop offset="100%" stopColor="#D7E3E9" />
        </linearGradient>
        <linearGradient id="hShield" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#3E9BE0" /><stop offset="100%" stopColor="#1565A8" />
        </linearGradient>
        <linearGradient id="hSkin" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#F0C49A" /><stop offset="100%" stopColor="#C48757" />
        </linearGradient>
        <filter id="hSoft"><feGaussianBlur stdDeviation="3" /></filter>
      </defs>
      <rect width="240" height="180" fill="url(#hBg)" />
      <circle cx="188" cy="46" r="42" fill="#C9E5F7" opacity="0.55" />
      <circle cx="48" cy="140" r="34" fill="#C9E5F7" opacity="0.4" />
      <ellipse cx="124" cy="166" rx="56" ry="8" fill="#6FA5C4" opacity="0.3" filter="url(#hSoft)" />
      {/* shield */}
      <g transform="translate(38 78)">
        <path d="M30 0 58 10v30q0 26-28 42Q2 66 2 40V10Z" fill="url(#hShield)" stroke="#0E548C" strokeWidth="2" />
        <path d="M22 25h16v-9h10v9h9v10h-9v9H38v-9H22Z" fill="#FFFFFF" opacity="0.96" />
      </g>
      {/* body */}
      <path d="M92 164q2-40 32-42 30 2 32 42Z" fill="url(#hCoat)" stroke="#B7CCD5" strokeWidth="1.5" />
      <path d="M120 124v40M104 126l16 16-14 18M136 126l-16 16 14 18" fill="none" stroke="#B7CCD5" strokeWidth="1.6" />
      <rect x="114" y="104" width="12" height="14" rx="4" fill="url(#hSkin)" />
      <circle cx="120" cy="82" r="21" fill="url(#hSkin)" />
      <path d="M99 76q3-25 21-25t21 25q-21-10-42 0Z" fill="#263B46" />
      <rect x="104" y="78" width="13" height="10" rx="3" fill="none" stroke="#344B57" strokeWidth="2" />
      <rect x="124" y="78" width="13" height="10" rx="3" fill="none" stroke="#344B57" strokeWidth="2" />
      <path d="M117 81h7" stroke="#344B57" strokeWidth="2" />
      <path d="M111 92q4 3 8 0M123 92q4 3 8 0" fill="none" stroke="#2E2118" strokeWidth="1.8" strokeLinecap="round" />
      <path d="M114 99q6 5 12 0" fill="none" stroke="#8A4A32" strokeWidth="2" strokeLinecap="round" />
      {/* stethoscope */}
      <path d="M105 130q-4 24 10 26 14 2 14-12" fill="none" stroke="#37474F" strokeWidth="3.2" strokeLinecap="round" />
      <circle cx="130" cy="145" r="6" fill="#607D8B" stroke="#37474F" strokeWidth="2" />
    </svg>
  );
}

export function CylinderArt() {
  return (
    <svg viewBox="0 0 240 180" className="scheme-art" preserveAspectRatio="xMidYMid slice" role="img" aria-label="LPG gas cylinder with flame symbol">
      <defs>
        <linearGradient id="cBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#FCE7D0" /><stop offset="100%" stopColor="#FDF4E9" />
        </linearGradient>
        <linearGradient id="cBody" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#A9321A" /><stop offset="28%" stopColor="#E35B32" />
          <stop offset="55%" stopColor="#F07A45" /><stop offset="100%" stopColor="#9E2C16" />
        </linearGradient>
        <linearGradient id="cCap" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#7A2412" /><stop offset="50%" stopColor="#B84425" /><stop offset="100%" stopColor="#7A2412" />
        </linearGradient>
        <filter id="cSoft"><feGaussianBlur stdDeviation="3" /></filter>
      </defs>
      <rect width="240" height="180" fill="url(#cBg)" />
      <circle cx="196" cy="40" r="26" fill="#F8D6B4" opacity="0.6" />
      <ellipse cx="120" cy="165" rx="60" ry="9" fill="#B77C55" opacity="0.35" filter="url(#cSoft)" />
      {/* wheat stalk */}
      <path d="M202 160V116" stroke="#8A9A3B" strokeWidth="3" strokeLinecap="round" />
      {[0, 1, 2, 3].map((i) => (
        <g key={i}>
          <ellipse cx="196" cy={122 + i * 10} rx="5" ry="9" fill="#D8A94F" transform={`rotate(-32 196 ${122 + i * 10})`} />
          <ellipse cx="208" cy={126 + i * 10} rx="5" ry="9" fill="#E6BC60" transform={`rotate(32 208 ${126 + i * 10})`} />
        </g>
      ))}
      {/* cylinder */}
      <path d="M86 62q34-16 68 0v92q-34 16-68 0Z" fill="url(#cBody)" stroke="#8F2A15" strokeWidth="1.5" />
      <path d="M86 62q34-16 68 0" fill="none" stroke="#8F2A15" strokeWidth="3" />
      <path d="M101 68q-4 40-2 78" fill="none" stroke="#FFD8BD" strokeWidth="4" opacity="0.45" strokeLinecap="round" />
      <rect x="106" y="40" width="28" height="22" rx="4" fill="url(#cCap)" />
      <rect x="112" y="28" width="16" height="14" rx="3" fill="#2E3B36" />
      <rect x="114" y="24" width="12" height="5" rx="2" fill="#54655D" />
      <path d="M92 146q28 12 56 0" fill="none" stroke="#8F2A15" strokeWidth="3" opacity="0.7" />
      {/* flame emblem */}
      <circle cx="120" cy="100" r="22" fill="#FBE7D2" opacity="0.95" />
      <path d="M120 84q11 12 11 20a11 11 0 0 1-22 0q0-8 11-20Z" fill="#F28C28" />
      <path d="M120 95q5 6 5 10a5 5 0 0 1-10 0q0-4 5-10Z" fill="#FFF3D6" />
    </svg>
  );
}

export function HouseArt() {
  return (
    <svg viewBox="0 0 240 180" className="scheme-art" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Rural house with a red roof">
      <defs>
        <linearGradient id="hsBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#EDE8FA" /><stop offset="100%" stopColor="#F8F5FD" />
        </linearGradient>
        <linearGradient id="hsRoof" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#D96045" /><stop offset="100%" stopColor="#A63B2B" />
        </linearGradient>
        <linearGradient id="hsWall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#FFFFFF" /><stop offset="100%" stopColor="#E4E9E5" />
        </linearGradient>
        <filter id="hsSoft"><feGaussianBlur stdDeviation="3" /></filter>
      </defs>
      <rect width="240" height="180" fill="url(#hsBg)" />
      <circle cx="186" cy="40" r="18" fill="#FFF0C9" opacity="0.8" />
      <path d="M0 126q60-22 120-6t120-10v70H0Z" fill="#B5DDA4" />
      <path d="M0 148q60-18 120-4t120-8" fill="none" stroke="#8CC474" strokeWidth="7" opacity="0.55" />
      <ellipse cx="120" cy="160" rx="82" ry="8" fill="#4E7C45" opacity="0.3" filter="url(#hsSoft)" />
      {/* trees */}
      <g>
        <rect x="34" y="106" width="6" height="30" fill="#6B5136" />
        <circle cx="37" cy="100" r="20" fill="#5C9E73" />
        <circle cx="49" cy="106" r="14" fill="#79B58C" />
        <rect x="200" y="112" width="6" height="26" fill="#6B5136" />
        <circle cx="203" cy="106" r="17" fill="#5C9E73" />
        <circle cx="192" cy="112" r="12" fill="#79B58C" />
      </g>
      {/* house */}
      <rect x="72" y="98" width="96" height="58" fill="url(#hsWall)" stroke="#C9D6CB" strokeWidth="1.5" />
      <path d="M60 100 120 54l60 46Z" fill="url(#hsRoof)" stroke="#8E3124" strokeWidth="2" />
      <path d="M66 100 120 60l54 40" fill="none" stroke="#F0A08A" strokeWidth="2.5" opacity="0.65" />
      <rect x="110" y="118" width="22" height="38" rx="2" fill="#A97551" stroke="#7E543A" strokeWidth="1.5" />
      <circle cx="127" cy="138" r="2" fill="#F3D08A" />
      <rect x="80" y="110" width="22" height="20" rx="2" fill="#BFE0EE" stroke="#7FA8B8" strokeWidth="1.5" />
      <rect x="138" y="110" width="22" height="20" rx="2" fill="#BFE0EE" stroke="#7FA8B8" strokeWidth="1.5" />
      <path d="M91 110v20M80 120h22M149 110v20M138 120h22" stroke="#7FA8B8" strokeWidth="1.2" />
      <path d="M74 156h92" stroke="#88A890" strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
}

export function CitizensArt() {
  return (
    <svg viewBox="0 0 300 200" className="about-art" role="img" aria-label="Indian citizens using digital services">
      <rect y="160" width="300" height="40" fill="#DCEFE2" />
      <circle cx="72" cy="78" r="20" fill="#E8B68B" />
      <path d="M48 74q6-24 24-24t24 24Z" fill="#E8902E" />
      <path d="M52 104q20-12 40 0l8 56H44Z" fill="#F28C28" />
      <circle cx="160" cy="68" r="18" fill="#E8B68B" />
      <path d="M138 66q4-22 22-22t22 22Z" fill="#173B35" />
      <path d="M140 92q20-10 40 0l8 68h-56Z" fill="#0F7653" />
      <circle cx="238" cy="82" r="18" fill="#E8B68B" />
      <path d="M216 80q4-22 22-22t22 22Z" fill="#6B4A2F" />
      <path d="M218 106q20-10 40 0l8 54h-56Z" fill="#2E86C1" />
      <rect x="126" y="112" width="34" height="46" rx="5" fill="#173B35" />
      <rect x="130" y="118" width="26" height="34" rx="2" fill="#BFE6D1" />
      <path d="M136 154h14" stroke="#F7FAF8" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function ArchitectureDiagram() {
  return (
    <div className="arch-diagram" role="img" aria-label="Architecture: Citizen to Website or WhatsApp to FastAPI to RAG Pipeline to Response">
      <div className="arch-node"><span>👤</span><strong>Citizen</strong><small>Web / WhatsApp</small></div>
      <span className="arch-arrow">→</span>
      <div className="arch-node"><span>🖥️</span><strong>Frontend</strong><small>React + Vite</small></div>
      <span className="arch-arrow">→</span>
      <div className="arch-node"><span>⚙️</span><strong>FastAPI</strong><small>Backend service</small></div>
      <span className="arch-arrow">→</span>
      <div className="arch-node arch-highlight"><span>🧠</span><strong>RAG Pipeline</strong><small>LangChain · FAISS · FLAN-T5</small></div>
      <span className="arch-arrow">→</span>
      <div className="arch-node"><span>📄</span><strong>Scheme PDFs</strong><small>Official documents</small></div>
      <span className="arch-arrow">→</span>
      <div className="arch-node"><span>💬</span><strong>Response</strong><small>Text + sources</small></div>
    </div>
  );
}

export const schemeArt = {
  farmer: FarmerArt,
  health: HealthArt,
  cylinder: CylinderArt,
  house: HouseArt,
};
