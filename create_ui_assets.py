import os
from pathlib import Path

images_dir = Path("static/images")
images_dir.mkdir(parents=True, exist_ok=True)

# 1. Dashboard Banner - Pastoral Farm Scene
dashboard_banner = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 280" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="dbSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#EBF7EE"/>
      <stop offset="45%" stop-color="#FEF9E7"/>
      <stop offset="100%" stop-color="#D8F3DC"/>
    </linearGradient>
    <linearGradient id="dbSun" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFF3B0"/>
      <stop offset="100%" stop-color="#E9C46A"/>
    </linearGradient>
    <linearGradient id="hillBack" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#95D5B2"/>
      <stop offset="100%" stop-color="#52B788"/>
    </linearGradient>
    <linearGradient id="hillMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#74C69D"/>
      <stop offset="100%" stop-color="#2D6A4F"/>
    </linearGradient>
    <linearGradient id="hillFront" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#52B788"/>
      <stop offset="100%" stop-color="#1B4332"/>
    </linearGradient>
    <linearGradient id="barnRoof" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#D64545"/>
      <stop offset="100%" stop-color="#9C2C2C"/>
    </linearGradient>
  </defs>

  <!-- Sky -->
  <rect width="1000" height="280" fill="url(#dbSky)"/>

  <!-- Morning Sun -->
  <circle cx="780" cy="90" r="50" fill="url(#dbSun)" opacity="0.9"/>
  <circle cx="780" cy="90" r="75" fill="#FFEAA7" opacity="0.35"/>

  <!-- Distant mountain ridges -->
  <path d="M0 160 Q180 120 380 155 T800 135 T1000 145 L1000 280 L0 280 Z" fill="url(#hillBack)" opacity="0.6"/>

  <!-- Soft clouds -->
  <g fill="#FFFFFF" opacity="0.75">
    <ellipse cx="220" cy="65" rx="55" ry="18"/>
    <ellipse cx="250" cy="55" rx="35" ry="22"/>
    <ellipse cx="190" cy="68" rx="30" ry="14"/>
    
    <ellipse cx="620" cy="80" rx="45" ry="15"/>
    <ellipse cx="645" cy="72" rx="28" ry="18"/>
  </g>

  <!-- Mid rolling hills -->
  <path d="M0 190 Q220 150 480 185 T900 165 T1050 180 L1050 280 L0 280 Z" fill="url(#hillMid)" opacity="0.85"/>

  <!-- Farm Barn & Silo on hill -->
  <g transform="translate(680, 125)">
    <!-- Silo -->
    <rect x="-30" y="10" width="18" height="42" rx="2" fill="#E2E8F0"/>
    <path d="M-30 10 Q-21 0 -12 10 Z" fill="#94A3B8"/>
    <!-- Barn Base -->
    <rect x="0" y="18" width="56" height="34" rx="2" fill="#E76F51"/>
    <!-- Barn Door -->
    <rect x="20" y="32" width="16" height="20" fill="#FFFFFF"/>
    <path d="M22 34 L34 50 M34 34 L22 50" stroke="#D64545" stroke-width="1.5"/>
    <!-- Roof -->
    <polygon points="-4,18 28,0 60,18" fill="url(#barnRoof)"/>
    <!-- Window -->
    <circle cx="28" cy="11" r="4" fill="#FFFFFF"/>
    <!-- Small Trees beside barn -->
    <circle cx="72" cy="38" r="14" fill="#2D6A4F"/>
    <rect x="70" y="48" width="4" height="12" fill="#78350F"/>
    <circle cx="86" cy="42" r="10" fill="#40916C"/>
    <rect x="85" y="50" width="3" height="8" fill="#78350F"/>
  </g>

  <!-- Tractor silhouette -->
  <g transform="translate(540, 182) scale(0.65)">
    <circle cx="8" cy="18" r="8" fill="#1B4332"/>
    <circle cx="28" cy="14" r="14" fill="#1B4332"/>
    <circle cx="28" cy="14" r="7" fill="#E9C46A"/>
    <rect x="10" y="4" width="16" height="10" fill="#2D6A4F" rx="2"/>
    <rect x="4" y="8" width="12" height="6" fill="#52B788"/>
  </g>

  <!-- Front foreground rolling fields -->
  <path d="M-50 230 Q220 180 520 220 T1050 200 L1050 280 L-50 280 Z" fill="url(#hillFront)"/>

  <!-- Crop rows / furrows -->
  <path d="M120 235 Q300 250 500 240 M220 248 Q420 262 700 248 M50 265 Q350 275 850 260" stroke="#74C69D" stroke-width="2.5" fill="none" opacity="0.65" stroke-dasharray="10 8"/>

  <!-- Left tree cluster -->
  <g transform="translate(40, 150)">
    <circle cx="45" cy="45" r="28" fill="#1B4332"/>
    <circle cx="30" cy="50" r="22" fill="#2D6A4F"/>
    <circle cx="65" cy="55" r="20" fill="#40916C"/>
    <rect x="42" y="70" width="8" height="25" fill="#78350F" rx="2"/>
  </g>
</svg>"""

# 2. Login Farmer Hero Graphic - Smiling Indian Farmer in Field
farmer_login = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 700" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="flSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1B4332"/>
      <stop offset="40%" stop-color="#2D6A4F"/>
      <stop offset="100%" stop-color="#52B788"/>
    </linearGradient>
    <linearGradient id="sunRay" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFF3B0" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#52B788" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="turbanGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E9C46A"/>
      <stop offset="100%" stop-color="#D4A373"/>
    </linearGradient>
    <linearGradient id="kurtaGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#E2E8F0"/>
      <stop offset="100%" stop-color="#CBD5E1"/>
    </linearGradient>
    <linearGradient id="vestGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1B4332"/>
      <stop offset="100%" stop-color="#0F241C"/>
    </linearGradient>
  </defs>

  <!-- Background Environment -->
  <rect width="600" height="700" fill="url(#flSky)"/>

  <!-- Sun Glow in Corner -->
  <circle cx="480" cy="120" r="120" fill="#FFEAA7" opacity="0.3"/>
  <circle cx="480" cy="120" r="70" fill="#FFF3B0" opacity="0.6"/>

  <!-- Distant Trees & Crop Field Backdrop -->
  <path d="M0 400 Q150 340 350 370 T600 350 L600 700 L0 700 Z" fill="#2D6A4F" opacity="0.9"/>
  <path d="M0 450 Q200 410 450 430 T600 420 L600 700 L0 700 Z" fill="#1B4332"/>

  <!-- Lush Crop Leaves in foreground/midground -->
  <g fill="#52B788" opacity="0.7">
    <ellipse cx="60" cy="560" rx="40" ry="120" transform="rotate(-25 60 560)"/>
    <ellipse cx="120" cy="580" rx="35" ry="140" transform="rotate(-15 120 580)"/>
    <ellipse cx="520" cy="560" rx="45" ry="130" transform="rotate(20 520 560)"/>
    <ellipse cx="460" cy="590" rx="40" ry="140" transform="rotate(10 460 590)"/>
  </g>

  <!-- Farmer Figure Center-Right -->
  <g transform="translate(300, 240)">
    <!-- Turban Wrap -->
    <ellipse cx="0" cy="-60" rx="65" ry="45" fill="url(#turbanGrad)"/>
    <path d="M-60 -55 Q0 -85 60 -55 Q40 -35 0 -40 Q-40 -35 -60 -55 Z" fill="#D4A373"/>
    <path d="M-55 -40 Q0 -60 55 -40" stroke="#C69460" stroke-width="4" fill="none"/>
    <path d="M-48 -25 Q0 -45 48 -25" stroke="#C69460" stroke-width="3" fill="none"/>

    <!-- Head & Neck -->
    <rect x="-18" y="20" width="36" height="35" rx="6" fill="#D49B6A"/>
    <ellipse cx="0" cy="-10" rx="44" ry="50" fill="#E0A97B"/>

    <!-- Ears -->
    <ellipse cx="-44" cy="-8" rx="8" ry="14" fill="#D49B6A"/>
    <ellipse cx="44" cy="-8" rx="8" ry="14" fill="#D49B6A"/>

    <!-- Eyes, Eyebrows & Glasses/Smile -->
    <path d="M-28 -24 Q-18 -30 -8 -25" stroke="#4A3425" stroke-width="3.5" fill="none" stroke-linecap="round"/>
    <path d="M8 -25 Q18 -30 28 -24" stroke="#4A3425" stroke-width="3.5" fill="none" stroke-linecap="round"/>
    
    <!-- Warm Smiling Eyes -->
    <path d="M-26 -14 Q-18 -20 -10 -14" stroke="#2D1F16" stroke-width="3.5" fill="none" stroke-linecap="round"/>
    <path d="M10 -14 Q18 -20 26 -14" stroke="#2D1F16" stroke-width="3.5" fill="none" stroke-linecap="round"/>
    
    <!-- Nose -->
    <path d="M0 -15 L-3 5 Q0 10 5 7" stroke="#B87A4C" stroke-width="3" fill="none" stroke-linecap="round"/>

    <!-- Friendly Mustache & Smile -->
    <path d="M-26 14 Q-8 8 0 15 Q8 8 26 14 Q18 24 0 20 Q-18 24 -26 14 Z" fill="#3D2E24"/>
    <path d="M-14 24 Q0 36 14 24" stroke="#801C1C" stroke-width="3" fill="#FFFFFF" stroke-linecap="round"/>

    <!-- Cheerful beard stubble / laugh lines -->
    <path d="M-30 -8 Q-24 2 -26 12" stroke="#B87A4C" stroke-width="1.5" fill="none" opacity="0.6"/>
    <path d="M30 -8 Q24 2 26 12" stroke="#B87A4C" stroke-width="1.5" fill="none" opacity="0.6"/>

    <!-- Kurta Body / Shoulders -->
    <path d="M-80 50 Q0 30 80 50 L120 260 L-120 260 Z" fill="url(#kurtaGrad)"/>

    <!-- Traditional Nehru Vest -->
    <path d="M-70 55 L-30 65 L-25 240 L-75 240 Z" fill="url(#vestGrad)"/>
    <path d="M70 55 L30 65 L25 240 L75 240 Z" fill="url(#vestGrad)"/>
    
    <!-- Golden button details -->
    <circle cx="0" cy="90" r="3" fill="#E9C46A"/>
    <circle cx="0" cy="130" r="3" fill="#E9C46A"/>
    <circle cx="0" cy="170" r="3" fill="#E9C46A"/>

    <!-- Arms holding fresh bundle of green crops -->
    <path d="M-90 100 Q-50 160 0 160 Q50 160 90 100" stroke="#CBD5E1" stroke-width="28" fill="none" stroke-linecap="round"/>

    <!-- Hands -->
    <ellipse cx="-20" cy="165" rx="14" ry="12" fill="#D49B6A"/>
    <ellipse cx="20" cy="165" rx="14" ry="12" fill="#D49B6A"/>

    <!-- Crop Bundle in Hands (Leaves, Wheat stalks, Healthy crops) -->
    <g transform="translate(0, 140)">
      <!-- Golden grain stalks -->
      <path d="M-20 10 L-40 -60 M0 10 L0 -75 M20 10 L40 -60" stroke="#E9C46A" stroke-width="3"/>
      <ellipse cx="-40" cy="-65" rx="8" ry="18" fill="#F4A261" transform="rotate(-20 -40 -65)"/>
      <ellipse cx="0" cy="-80" rx="9" ry="22" fill="#E9C46A"/>
      <ellipse cx="40" cy="-65" rx="8" ry="18" fill="#F4A261" transform="rotate(20 40 -65)"/>
      <!-- Vibrant Green Leaves -->
      <path d="M-10 20 C-30 -20 -60 -40 -70 -10 C-40 20 -20 25 -10 20 Z" fill="#52B788"/>
      <path d="M10 20 C30 -20 60 -40 70 -10 C40 20 20 25 10 20 Z" fill="#74C69D"/>
      <path d="M0 20 C-15 -30 0 -60 15 -30 C10 0 5 15 0 20 Z" fill="#2D6A4F"/>
    </g>
  </g>

  <!-- Big Foreground Botanical Leaves Frame -->
  <g fill="#1B4332">
    <path d="M0 640 Q80 580 180 620 Q90 680 0 700 Z"/>
    <path d="M600 640 Q520 580 420 620 Q510 680 600 700 Z"/>
    <path d="M0 700 L600 700 L600 670 Q300 660 0 670 Z"/>
  </g>
</svg>"""

# 3. Mobile Farmer Avatar / Header Art
farmer_mobile = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160" width="100%" height="100%">
  <defs>
    <linearGradient id="mbBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#D8F3DC"/>
      <stop offset="100%" stop-color="#95D5B2"/>
    </linearGradient>
  </defs>
  <circle cx="80" cy="80" r="76" fill="url(#mbBg)"/>
  <circle cx="80" cy="80" r="72" fill="#FFFFFF"/>
  <g transform="translate(80, 85)">
    <!-- Hat / Pagri -->
    <ellipse cx="0" cy="-35" rx="36" ry="18" fill="#E9C46A"/>
    <path d="M-36 -35 Q0 -55 36 -35 Q25 -20 0 -22 Q-25 -20 -36 -35 Z" fill="#D4A373"/>
    <!-- Face -->
    <ellipse cx="0" cy="-10" rx="26" ry="28" fill="#E0A97B"/>
    <!-- Eyes -->
    <circle cx="-10" cy="-14" r="3" fill="#2D1F16"/>
    <circle cx="10" cy="-14" r="3" fill="#2D1F16"/>
    <!-- Mustache & Smile -->
    <path d="M-14 3 Q0 1 14 3 Q8 10 0 7 Q-8 10 -14 3 Z" fill="#3D2E24"/>
    <path d="M-7 10 Q0 16 7 10" stroke="#FFFFFF" stroke-width="2" fill="none"/>
    <!-- Green Shirt -->
    <path d="M-45 35 Q0 22 45 35 L40 75 L-40 75 Z" fill="#2D6A4F"/>
    <!-- Smartphone in Hand -->
    <g transform="translate(24, 15) rotate(-15)">
      <rect x="0" y="0" width="18" height="32" rx="4" fill="#1B4332"/>
      <rect x="2" y="3" width="14" height="26" rx="2" fill="#52B788"/>
      <circle cx="9" cy="16" r="4" fill="#FFFFFF"/>
    </g>
  </g>
</svg>"""

# 4. Crop Visuals (Cards)
crops = {
  "crop-rice.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 150" width="100%" height="100%">
    <rect width="200" height="150" rx="12" fill="#EBF7EE"/>
    <path d="M0 90 Q100 70 200 85 L200 150 L0 150 Z" fill="#95D5B2"/>
    <path d="M0 110 Q100 95 200 105 L200 150 L0 150 Z" fill="#52B788"/>
    <!-- Rice panicles -->
    <g transform="translate(100, 110)">
      <path d="M-40 40 Q-20 -40 -10 -70" stroke="#2D6A4F" stroke-width="3" fill="none"/>
      <g fill="#E9C46A" stroke="#D4A373" stroke-width="0.5">
        <ellipse cx="-12" cy="-65" rx="5" ry="10" transform="rotate(30 -12 -65)"/>
        <ellipse cx="-18" cy="-55" rx="5" ry="10" transform="rotate(25 -18 -55)"/>
        <ellipse cx="-24" cy="-45" rx="5" ry="10" transform="rotate(20 -24 -45)"/>
        <ellipse cx="-30" cy="-35" rx="5" ry="10" transform="rotate(15 -30 -35)"/>
      </g>
      <path d="M0 40 Q10 -30 20 -75" stroke="#2D6A4F" stroke-width="3" fill="none"/>
      <g fill="#E9C46A" stroke="#D4A373" stroke-width="0.5">
        <ellipse cx="20" cy="-70" rx="5" ry="11" transform="rotate(-25 20 -70)"/>
        <ellipse cx="16" cy="-58" rx="5" ry="10" transform="rotate(-20 16 -58)"/>
        <ellipse cx="12" cy="-46" rx="5" ry="10" transform="rotate(-15 12 -46)"/>
        <ellipse cx="8" cy="-34" rx="5" ry="10" transform="rotate(-10 8 -34)"/>
      </g>
    </g>
  </svg>""",

  "crop-wheat.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 150" width="100%" height="100%">
    <rect width="200" height="150" rx="12" fill="#FEF9E7"/>
    <path d="M0 95 Q100 80 200 90 L200 150 L0 150 Z" fill="#FDE68A"/>
    <path d="M0 115 Q100 105 200 110 L200 150 L0 150 Z" fill="#F59E0B"/>
    <!-- Golden Wheat Heads -->
    <g transform="translate(100, 115)">
      <!-- Main stalk -->
      <path d="M0 35 L0 -75" stroke="#B45309" stroke-width="3"/>
      <!-- Wheat Grains / Spikelets -->
      <g fill="#FBBF24" stroke="#D97706" stroke-width="1">
        <ellipse cx="-8" cy="-70" rx="6" ry="10" transform="rotate(-25 -8 -70)"/>
        <ellipse cx="8" cy="-65" rx="6" ry="10" transform="rotate(25 8 -65)"/>
        <ellipse cx="-8" cy="-55" rx="6" ry="10" transform="rotate(-25 -8 -55)"/>
        <ellipse cx="8" cy="-50" rx="6" ry="10" transform="rotate(25 8 -50)"/>
        <ellipse cx="-8" cy="-40" rx="6" ry="10" transform="rotate(-25 -8 -40)"/>
        <ellipse cx="8" cy="-35" rx="6" ry="10" transform="rotate(25 8 -35)"/>
        <ellipse cx="-8" cy="-25" rx="6" ry="10" transform="rotate(-25 -8 -25)"/>
        <ellipse cx="8" cy="-20" rx="6" ry="10" transform="rotate(25 8 -20)"/>
      </g>
      <!-- Awns (bristles) -->
      <path d="M-10 -75 L-22 -95 M10 -70 L22 -90 M-10 -60 L-25 -75 M10 -55 L25 -70" stroke="#D97706" stroke-width="1.5"/>
    </g>
  </svg>""",

  "crop-tomato.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 150" width="100%" height="100%">
    <rect width="200" height="150" rx="12" fill="#FEE2E2"/>
    <path d="M0 90 Q100 75 200 85 L200 150 L0 150 Z" fill="#86EFAC"/>
    <path d="M0 115 Q100 100 200 110 L200 150 L0 150 Z" fill="#22C55E"/>
    <!-- Tomato Vine & Fruits -->
    <g transform="translate(100, 80)">
      <!-- Stems & Foliage -->
      <path d="M-35 -30 Q0 0 35 -20" stroke="#15803D" stroke-width="4" fill="none"/>
      <ellipse cx="-30" cy="-25" rx="14" ry="7" fill="#16A34A" transform="rotate(-30 -30 -25)"/>
      <ellipse cx="30" cy="-18" rx="14" ry="7" fill="#16A34A" transform="rotate(25 30 -18)"/>
      <!-- Big ripe tomato 1 -->
      <circle cx="-18" cy="18" r="28" fill="#DC2626"/>
      <circle cx="-24" cy="10" r="8" fill="#EF4444" opacity="0.6"/>
      <!-- Sepals (calyx) -->
      <path d="M-18 -10 L-24 -4 L-18 -7 L-12 -4 Z" fill="#15803D"/>
      <!-- Tomato 2 -->
      <circle cx="22" cy="12" r="24" fill="#EA580C"/>
      <circle cx="16" cy="6" r="6" fill="#F97316" opacity="0.6"/>
      <!-- Small green tomato -->
      <circle cx="0" cy="-10" r="14" fill="#65A30D"/>
    </g>
  </svg>""",

  "crop-cotton.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 150" width="100%" height="100%">
    <rect width="200" height="150" rx="12" fill="#F0FDF4"/>
    <path d="M0 95 Q100 80 200 90 L200 150 L0 150 Z" fill="#BBF7D0"/>
    <path d="M0 120 Q100 105 200 115 L200 150 L0 150 Z" fill="#4ADE80"/>
    <!-- Cotton Stalk & Boll -->
    <g transform="translate(100, 75)">
      <!-- Brown stem & dry bracts -->
      <path d="M0 55 L0 -20" stroke="#78350F" stroke-width="4"/>
      <path d="M-25 10 Q0 -5 25 10" stroke="#78350F" stroke-width="3" fill="none"/>
      <!-- Bracts -->
      <path d="M-26 -15 L-20 5 L-5 2 L-15 -18 Z" fill="#92400E"/>
      <path d="M26 -15 L20 5 L5 2 L15 -18 Z" fill="#92400E"/>
      <!-- White fluffy cotton puffs -->
      <circle cx="-14" cy="-6" r="16" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5"/>
      <circle cx="14" cy="-6" r="16" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5"/>
      <circle cx="0" cy="-20" r="16" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5"/>
      <circle cx="0" cy="4" r="15" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5"/>
    </g>
  </svg>""",

  "crop-sugarcane.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 150" width="100%" height="100%">
    <rect width="200" height="150" rx="12" fill="#F7FEE7"/>
    <path d="M0 100 Q100 85 200 95 L200 150 L0 150 Z" fill="#D9F99D"/>
    <!-- Stalks -->
    <g transform="translate(100, 75)">
      <!-- Main cane -->
      <rect x="-18" y="-55" width="14" height="110" rx="4" fill="#84CC16"/>
      <!-- Nodes / Joints -->
      <line x1="-19" y1="-30" x2="-3" y2="-30" stroke="#4D7C0F" stroke-width="3"/>
      <line x1="-19" y1="-5" x2="-3" y2="-5" stroke="#4D7C0F" stroke-width="3"/>
      <line x1="-19" y1="20" x2="-3" y2="20" stroke="#4D7C0F" stroke-width="3"/>
      <!-- Cane 2 -->
      <rect x="4" y="-45" width="14" height="100" rx="4" fill="#65A30D"/>
      <line x1="3" y1="-20" x2="19" y2="-20" stroke="#365314" stroke-width="3"/>
      <line x1="3" y1="5" x2="19" y2="5" stroke="#365314" stroke-width="3"/>
      <line x1="3" y1="30" x2="19" y2="30" stroke="#365314" stroke-width="3"/>
      <!-- Long arching ribbon leaves -->
      <path d="M-10 -40 Q-50 -70 -70 -50" stroke="#4D7C0F" stroke-width="4" fill="none" stroke-linecap="round"/>
      <path d="M10 -30 Q50 -60 70 -40" stroke="#4D7C0F" stroke-width="4" fill="none" stroke-linecap="round"/>
    </g>
  </svg>""",

  "crop-other.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 150" width="100%" height="100%">
    <rect width="200" height="150" rx="12" fill="#F1F5F9"/>
    <g transform="translate(100, 75)">
      <circle cx="0" cy="0" r="42" fill="#E2E8F0"/>
      <!-- Sprout & Question symbol -->
      <path d="M-15 15 C-25 -10 0 -25 0 -25 C0 -25 25 -10 15 15 Z" fill="#22C55E"/>
      <path d="M0 15 L0 -25" stroke="#15803D" stroke-width="2"/>
      <circle cx="20" cy="-20" r="14" fill="#2D6A4F"/>
      <text x="20" y="-14" font-family="sans-serif" font-size="16" font-weight="bold" fill="#FFFFFF" text-anchor="middle">+</text>
    </g>
  </svg>"""
}

# 5. Symptom Icons
symptoms = {
  "symptom-yellow-leaves.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="100%" height="100%">
    <circle cx="40" cy="40" r="38" fill="#FEF9E7"/>
    <path d="M22 58 C16 40 28 20 54 22 C56 48 38 62 22 58 Z" fill="#E9C46A" stroke="#D4A373" stroke-width="1.5"/>
    <path d="M26 54 Q38 38 52 24" stroke="#B45309" stroke-width="2" fill="none"/>
    <path d="M34 44 Q44 48 48 52 M38 34 Q46 32 50 30" stroke="#B45309" stroke-width="1.5" fill="none"/>
  </svg>""",

  "symptom-spots.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="100%" height="100%">
    <circle cx="40" cy="40" r="38" fill="#FEE2E2"/>
    <path d="M22 58 C16 40 28 20 54 22 C56 48 38 62 22 58 Z" fill="#86EFAC"/>
    <!-- Spots -->
    <circle cx="34" cy="36" r="5" fill="#78350F"/>
    <circle cx="44" cy="44" r="6" fill="#78350F"/>
    <circle cx="38" cy="48" r="3" fill="#991B1B"/>
    <circle cx="46" cy="30" r="4" fill="#78350F"/>
  </svg>""",

  "symptom-insects.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="100%" height="100%">
    <circle cx="40" cy="40" r="38" fill="#F1F5F9"/>
    <!-- Bug -->
    <ellipse cx="40" cy="44" rx="12" ry="16" fill="#991B1B"/>
    <circle cx="40" cy="26" r="8" fill="#1F2937"/>
    <!-- Legs -->
    <path d="M28 36 L20 32 M28 44 L18 44 M28 52 L20 58" stroke="#1F2937" stroke-width="2.5" stroke-linecap="round"/>
    <path d="M52 36 L60 32 M52 44 L62 44 M52 52 L60 58" stroke="#1F2937" stroke-width="2.5" stroke-linecap="round"/>
    <!-- Antennae -->
    <path d="M36 20 Q30 14 26 16 M44 20 Q50 14 54 16" stroke="#1F2937" stroke-width="2" stroke-linecap="round" fill="none"/>
    <circle cx="36" cy="42" r="3" fill="#000000"/>
    <circle cx="44" cy="42" r="3" fill="#000000"/>
    <circle cx="40" cy="50" r="2" fill="#000000"/>
  </svg>""",

  "symptom-drying.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="100%" height="100%">
    <circle cx="40" cy="40" r="38" fill="#FFFBEB"/>
    <!-- Wilting brown curled leaf -->
    <path d="M24 60 C20 40 32 25 48 30 C55 35 45 50 35 52 C28 55 35 62 24 60 Z" fill="#B45309"/>
    <path d="M26 58 Q36 44 46 32" stroke="#78350F" stroke-width="2" fill="none"/>
  </svg>""",

  "symptom-slow-growth.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="100%" height="100%">
    <circle cx="40" cy="40" r="38" fill="#ECFDF5"/>
    <!-- Small stunted sprout -->
    <path d="M40 60 L40 40" stroke="#15803D" stroke-width="3"/>
    <path d="M40 46 C32 42 30 34 38 34 C38 38 40 44 40 46 Z" fill="#22C55E"/>
    <path d="M40 42 C48 38 50 30 42 30 C42 34 40 40 40 42 Z" fill="#4ADE80"/>
    <!-- Measure ruler mark indicating small -->
    <path d="M22 30 L22 60 M20 30 L24 30 M20 45 L24 45 M20 60 L24 60" stroke="#94A3B8" stroke-width="2"/>
  </svg>""",

  "symptom-other.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="100%" height="100%">
    <circle cx="40" cy="40" r="38" fill="#F8FAFC"/>
    <circle cx="40" cy="40" r="24" fill="#E2E8F0"/>
    <text x="40" y="49" font-family="sans-serif" font-size="28" font-weight="bold" fill="#2D6A4F" text-anchor="middle">?</text>
  </svg>"""
}

# 6. Diseased Tomato Leaf for Query Details Page
tomato_diseased = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="bgLeaf" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1B4332"/>
      <stop offset="100%" stop-color="#0F241C"/>
    </linearGradient>
    <linearGradient id="leafGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#84CC16"/>
      <stop offset="50%" stop-color="#EAB308"/>
      <stop offset="100%" stop-color="#65A30D"/>
    </linearGradient>
  </defs>
  <rect width="800" height="450" fill="url(#bgLeaf)"/>

  <!-- Tomato Branch Structure -->
  <g transform="translate(400, 220)">
    <!-- Main stem -->
    <path d="M-300 180 Q-100 80 0 -20 Q120 -120 300 -180" stroke="#4D7C0F" stroke-width="14" fill="none" stroke-linecap="round"/>

    <!-- Large diseased leaf 1 (center-left) with chlorosis and necrotic spots -->
    <g transform="translate(-80, -20) rotate(-25)">
      <path d="M0 0 C-120 -80 -180 40 -80 120 C-40 80 0 20 0 0 Z" fill="url(#leafGrad)"/>
      <path d="M0 0 Q-80 40 -120 80" stroke="#3F6212" stroke-width="3" fill="none"/>
      <!-- Concentric brown Early Blight spots (Target Spots) -->
      <circle cx="-70" cy="40" r="18" fill="#78350F" opacity="0.85"/>
      <circle cx="-70" cy="40" r="12" fill="#451A03"/>
      <circle cx="-70" cy="40" r="6" fill="#78350F"/>
      
      <circle cx="-110" cy="65" r="14" fill="#78350F" opacity="0.8"/>
      <circle cx="-110" cy="65" r="8" fill="#451A03"/>

      <circle cx="-40" cy="60" r="10" fill="#991B1B" opacity="0.75"/>
    </g>

    <!-- Large diseased leaf 2 (center-right) -->
    <g transform="translate(60, -70) rotate(20)">
      <path d="M0 0 C120 -70 190 50 90 130 C40 80 0 20 0 0 Z" fill="url(#leafGrad)"/>
      <path d="M0 0 Q80 40 130 90" stroke="#3F6212" stroke-width="3" fill="none"/>
      <!-- Blight spots -->
      <circle cx="80" cy="50" r="22" fill="#78350F" opacity="0.9"/>
      <circle cx="80" cy="50" r="15" fill="#451A03"/>
      <circle cx="80" cy="50" r="8" fill="#78350F"/>

      <circle cx="120" cy="80" r="12" fill="#78350F" opacity="0.8"/>
      <circle cx="40" cy="70" r="14" fill="#991B1B" opacity="0.75"/>
    </g>

    <!-- Hanging Tomato fruit on right -->
    <g transform="translate(180, 40)">
      <circle cx="0" cy="0" r="55" fill="#DC2626"/>
      <circle cx="-15" cy="-15" r="18" fill="#EF4444" opacity="0.6"/>
      <path d="M-5 -55 L-12 -42 L0 -48 L12 -42 L5 -55 Z" fill="#15803D"/>
    </g>
  </g>

  <!-- Tag overlay -->
  <g transform="translate(40, 40)">
    <rect x="0" y="0" width="220" height="38" rx="8" fill="rgba(27, 67, 50, 0.85)"/>
    <text x="16" y="24" font-family="sans-serif" font-size="14" font-weight="600" fill="#D8F3DC">📷 High-Res Field Sample</text>
  </g>
</svg>"""

# 7. Success State Farm Illustration
success_farm = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 180" width="100%" height="100%">
  <defs>
    <linearGradient id="scGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#D8F3DC"/>
      <stop offset="100%" stop-color="#52B788"/>
    </linearGradient>
  </defs>
  <rect width="400" height="180" rx="16" fill="#F8FAF5"/>
  <path d="M0 120 Q100 90 200 115 T400 100 L400 180 L0 180 Z" fill="url(#scGrad)" opacity="0.4"/>
  <path d="M-20 140 Q120 110 260 135 T420 120 L420 180 L-20 180 Z" fill="#52B788" opacity="0.7"/>
  <path d="M0 160 Q150 140 400 155 L400 180 L0 180 Z" fill="#1B4332"/>
  <!-- Happy Sprout in center -->
  <g transform="translate(200, 140)">
    <circle cx="0" cy="0" r="28" fill="#FFFFFF" filter="drop-shadow(0 4px 6px rgba(0,0,0,0.1))"/>
    <path d="M-10 6 C-18 -10 0 -20 0 -20 C0 -20 18 -10 10 6 Z" fill="#22C55E"/>
    <path d="M0 6 L0 -20" stroke="#15803D" stroke-width="2"/>
  </g>
</svg>"""

# Write all files
files_to_write = {
  "dashboard-banner.svg": dashboard_banner,
  "farmer-login.svg": farmer_login,
  "farmer-mobile.svg": farmer_mobile,
  "tomato-diseased.svg": tomato_diseased,
  "success-farm.svg": success_farm,
  **crops,
  **symptoms
}

for filename, content in files_to_write.items():
    file_path = images_dir / filename
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content.strip())
    print(f"Generated: {filename} ({len(content)} bytes)")

print("All visual assets generated successfully!")
