/* ==========================================================================
   গৃহস্থী ওএস Co-Living — Curated Houses, Roommates, Commons & Safeguards
   ========================================================================== */

window.GRIHOSTI_DATA = {
  houses: [
    {
      id: "dhanmondi-lakeview",
      hub: "Dhanmondi",
      hubBn: "ধানমন্ডি",
      name: "Grihosti Dhanmondi Lakeview Sanctuary",
      nameBn: "গৃহস্থী ধানমন্ডি লেকভিউ স্যাংচুয়ারি",
      vibe: "Quiet lakefront studios, rooftop hydroponics & acoustic reading lounge",
      vibeBn: "লেক সংলগ্ন শান্ত স্টুডিও, ছাদে হাইড্রোপনিক বাগান ও রিডিং লাউঞ্জ",
      type: "Studio",
      price: 16500,
      utilityCap: 1800,
      depositMode: "zero",
      bedsLeft: 3,
      ecoScore: 96,
      tags: ["Rooftop Farm", "1Gbps Fiber", "Solar UPS", "Zero-Deposit"],
      femaleWing: false,
      petFriendly: true,
      image: "../assets/rooms/studio-suite.jpg",
      mapPos: { x: 34, y: 58 },
      rooms: [
        { tier: "Shared Garden Pod", price: 11500, sqft: 165 },
        { tier: "Private En-Suite", price: 16500, sqft: 240 },
        { tier: "Lakeview Studio", price: 24500, sqft: 360 }
      ],
      harvestPerk: "2.5 kg weekly rooftop lettuce, basil & cherry tomatoes"
    },
    {
      id: "banani-maker-loft",
      hub: "Banani-Gulshan",
      hubBn: "বনানী-গুলশান",
      name: "Banani Founder & Maker Loft",
      nameBn: "বনানী ফাউন্ডার ও মেকার লফট",
      vibe: "24/7 coworking studio, espresso bar, podcast booth & bi-weekly demo nights",
      vibeBn: "২৪/৭ কো-ওয়ার্কিং স্টুডিও, এসপ্রেসো বার ও কমিউনিটি ডেমো নাইট",
      type: "En-Suite",
      price: 19500,
      utilityCap: 2200,
      depositMode: "escrow",
      bedsLeft: 2,
      ecoScore: 92,
      tags: ["Coworking 24/7", "1Gbps Fiber", "Zero-Broker", "Espresso Bar"],
      femaleWing: false,
      petFriendly: false,
      image: "../assets/rooms/coworking-commons.jpg",
      mapPos: { x: 64, y: 34 },
      rooms: [
        { tier: "Creator Pod", price: 14000, sqft: 180 },
        { tier: "Private En-Suite", price: 19500, sqft: 260 },
        { tier: "Corner Penthouse Studio", price: 29500, sqft: 410 }
      ],
      harvestPerk: "Microgreens & herbal tea bar included daily"
    },
    {
      id: "uttara-solar-villa",
      hub: "Uttara",
      hubBn: "উত্তরা",
      name: "Uttara Sector-11 Solar & Aquaponics Villa",
      nameBn: "উত্তরা সোলার ও অ্যাকুয়াপনিক্স ভিলা",
      vibe: "MRT-walkable eco-villa with rooftop tilapia aquaponics & rainwater garden",
      vibeBn: "মেট্রোরেল সংলগ্ন ইকো-ভিলা, ছাদে অ্যাকুয়াপনিক্স ও বৃষ্টির পানি সংরক্ষণ",
      type: "Shared",
      price: 9200,
      utilityCap: 1200,
      depositMode: "zero",
      bedsLeft: 5,
      ecoScore: 98,
      tags: ["MRT 6-Min", "Aquaponics", "Solar Microgrid", "Zero-Deposit"],
      femaleWing: true,
      petFriendly: true,
      image: "../assets/rooms/hero-sanctuary.jpg",
      mapPos: { x: 46, y: 14 },
      rooms: [
        { tier: "Twin Eco-Pod", price: 9200, sqft: 190 },
        { tier: "Private Garden Room", price: 13800, sqft: 230 },
        { tier: "Family / Elder Wing", price: 22000, sqft: 450 }
      ],
      harvestPerk: "Weekly fresh aquaponics greens + organic fish share"
    },
    {
      id: "bashundhara-scholars",
      hub: "Bashundhara",
      hubBn: "বসুন্ধরা",
      name: "Bashundhara Scholar & Researcher Commons",
      nameBn: "বসুন্ধরা স্কলার ও রিসার্চার কমন্স",
      vibe: "Steps from NSU/IUB with silent study pods, tiffin kitchen & female-only floor",
      vibeBn: "বিশ্ববিদ্যালয় সংলগ্ন নীরব স্টাডি পড, টিফিন কিচেন ও নারীদের জন্য আলাদা ফ্লোর",
      type: "Shared",
      price: 8500,
      utilityCap: 1100,
      depositMode: "zero",
      bedsLeft: 6,
      ecoScore: 91,
      tags: ["Female Wing", "Study Pods", "Meal Plan Opt", "Zero-Deposit"],
      femaleWing: true,
      petFriendly: false,
      image: "../assets/rooms/shared.jpg",
      mapPos: { x: 78, y: 26 },
      rooms: [
        { tier: "Scholar Twin Pod", price: 8500, sqft: 170 },
        { tier: "Single Study Room", price: 12500, sqft: 210 },
        { tier: "Thesis Studio", price: 16800, sqft: 290 }
      ],
      harvestPerk: "Subsidized farm-to-table community tiffin credits"
    },
    {
      id: "mirpur-botanical",
      hub: "Mirpur",
      hubBn: "মিরপুর",
      name: "Mirpur DOHS Botanical Courtyard",
      nameBn: "মিরপুর ডিওএইচএস বোটানিক্যাল কোর্টইয়ার্ড",
      vibe: "Tree-lined courtyard, cycling dock, EV/e-bike charging & family-friendly suites",
      vibeBn: "সবুজ আঙিনা, সাইকেল ডক, ই-বাইক চার্জিং ও ফ্যামিলি স্যুইট",
      type: "Family",
      price: 12800,
      utilityCap: 1500,
      depositMode: "escrow",
      bedsLeft: 4,
      ecoScore: 94,
      tags: ["Family Suite", "MRT Nearby", "Pet-Friendly", "Solar UPS"],
      femaleWing: false,
      petFriendly: true,
      image: "../assets/rooms/double.jpg",
      mapPos: { x: 26, y: 28 },
      rooms: [
        { tier: "Shared Loft Bed", price: 8900, sqft: 160 },
        { tier: "Double Balcony Room", price: 12800, sqft: 245 },
        { tier: "2BR Family Sanctuary", price: 24000, sqft: 620 }
      ],
      harvestPerk: "Compost-to-balcony herb starter kit for every resident"
    },
    {
      id: "gazipur-permaculture",
      hub: "Gazipur Retreat",
      hubBn: "গাজীপুর রিট্রিট",
      name: "Grihosti Gazipur Permaculture & Workation",
      nameBn: "গাজীপুর পার্মাকালচার ও ওয়ার্কএশন রিট্রিট",
      vibe: "Weekend or monthly remote-work retreat with Boro paddy views, pond & fiber",
      vibeBn: "সবুজ ধানের মাঠ ও পুকুরের পাশে রিমোট-ওয়ার্ক ও পার্মাকালচার রিট্রিট",
      type: "Studio",
      price: 10500,
      utilityCap: 900,
      depositMode: "zero",
      bedsLeft: 7,
      ecoScore: 99,
      tags: ["Permaculture", "Fishery Pond", "Pet-Friendly", "1Gbps Fiber"],
      femaleWing: false,
      petFriendly: true,
      image: "assets/utopia/agriculture.png",
      mapPos: { x: 60, y: 8 },
      rooms: [
        { tier: "Bamboo Eco-Cabin", price: 10500, sqft: 250 },
        { tier: "Pondfront Studio", price: 14800, sqft: 340 },
        { tier: "Group Retreat Villa", price: 32000, sqft: 900 }
      ],
      harvestPerk: "Full organic farm basket + weekend harvest workshops"
    },
    {
      id: "lalmatia-heritage",
      hub: "Dhanmondi",
      hubBn: "লালমাটিয়া",
      name: "Lalmatia Red-Brick Heritage House",
      nameBn: "লালমাটিয়া হেরিটেজ রেড-ব্রিক হাউস",
      vibe: "Warm terracotta architecture, community art studio, rooftop cinema & herb deck",
      vibeBn: "লাল ইটের স্থাপত্য, আর্ট স্টুডিও, ছাদে সিনেমা ও ভেষজ বাগান",
      type: "En-Suite",
      price: 15200,
      utilityCap: 1700,
      depositMode: "escrow",
      bedsLeft: 2,
      ecoScore: 93,
      tags: ["Art Studio", "Rooftop Cinema", "Elder-Friendly", "Zero-Broker"],
      femaleWing: true,
      petFriendly: false,
      image: "assets/utopia/property.png",
      mapPos: { x: 30, y: 48 },
      rooms: [
        { tier: "Courtyard Single", price: 15200, sqft: 225 },
        { tier: "Terrace Studio", price: 21000, sqft: 330 }
      ],
      harvestPerk: "Weekly community dinner using rooftop herbs & veggies"
    },
    {
      id: "mohakhali-transit",
      hub: "Banani-Gulshan",
      hubBn: "মহাখালী",
      name: "Mohakhali Express Transit Pods",
      nameBn: "মহাখালী এক্সপ্রেস ট্রানজিট পডস",
      vibe: "Ultra-efficient smart pods for consultants & commuters with laundry & coworking",
      vibeBn: "কর্পোরেট ও কনসালট্যান্টদের জন্য স্মার্ট পড, লন্ড্রি ও কো-ওয়ার্কিং",
      type: "Shared",
      price: 7800,
      utilityCap: 1000,
      depositMode: "zero",
      bedsLeft: 8,
      ecoScore: 89,
      tags: ["Smart Lock", "Zero-Deposit", "1Gbps Fiber", "Housekeeping"],
      femaleWing: false,
      petFriendly: false,
      image: "assets/utopia/feature.png",
      mapPos: { x: 56, y: 44 },
      rooms: [
        { tier: "Acoustic Capsule Pod", price: 7800, sqft: 110 },
        { tier: "Private Compact Room", price: 12900, sqft: 185 }
      ],
      harvestPerk: "Daily cold-pressed greens shot at the lobby bar"
    }
  ],

  roommates: [
    {
      name: "Nafisa Rahman",
      role: "UX Researcher • Remote",
      house: "Dhanmondi Lakeview Sanctuary",
      bio: "Early riser, loves rooftop herb gardening, quiet weekday evenings.",
      vector: [20, 25, 45, 25, 20] // [sleep, work, social, food, tidy]
    },
    {
      name: "Tariqul Islam",
      role: "Full-Stack Engineer • SaaS",
      house: "Banani Founder & Maker Loft",
      bio: "Night-owl builder, espresso enthusiast, hosts Friday demo nights.",
      vector: [80, 30, 75, 55, 40]
    },
    {
      name: "Meheruba Chowdhury",
      role: "Architect & Urbanist",
      house: "Lalmatia Red-Brick Heritage House",
      bio: "Plant-forward co-cooker, Sunday sketching, zero-waste advocate.",
      vector: [35, 50, 65, 15, 25]
    },
    {
      name: "Farhan Sadik",
      role: "Agri-Tech Analyst • Gazipur",
      house: "Uttara Solar & Aquaponics Villa",
      bio: "Balances hybrid office days with weekend aquaponics & cycling.",
      vector: [30, 60, 55, 30, 35]
    }
  ],

  commonsPillars: {
    hydroponics: {
      title: "Rooftop Hydroponics & Aquaponics",
      titleBn: "ছাদে হাইড্রোপনিক্স ও অ্যাকুয়াপনিক্স",
      desc: "Every Grihosti roof turns unused concrete into a productive food canopy. Residents receive weekly fresh greens, herbs, and aquaponic produce credits included in their stay.",
      image: "assets/utopia/fisheries.png",
      metrics: [
        { val: "142 kg/mo", lbl: "Organic Greens Harvested" },
        { val: "90% Less", lbl: "Water vs Soil Farming" },
        { val: "৳1,400/mo", lbl: "Avg Resident Produce Value" },
        { val: "0 km", lbl: "Food-Mile Carbon Footprint" }
      ]
    },
    solar: {
      title: "Solar Micro-Grid & Rainwater Loop",
      titleBn: "সোলার মাইক্রো-গ্রিড ও বৃষ্টির পানি সংরক্ষণ",
      desc: "Hybrid solar + LiFePO4 battery banks keep 1Gbps fiber, work desks, and fans running seamlessly during grid dips, while rainwater harvesting feeds gardens and cooling.",
      image: "../assets/rooms/hero-sanctuary.jpg",
      metrics: [
        { val: "99.9%", lbl: "Power & Fiber Uptime" },
        { val: "48,000 L", lbl: "Monsoon Rainwater Captured" },
        { val: "38%", lbl: "Lower Grid Electricity Draw" },
        { val: "100%", lbl: "DPDC/DESCO Exact-Tariff Billing" }
      ]
    },
    coworking: {
      title: "Deep-Focus Coworking & Maker Commons",
      titleBn: "কো-ওয়ার্কিং লাউঞ্জ ও মেকার কমন্স",
      desc: "Ergonomic timber desks, acoustic call booths, dual-ISP fiber, and a shared community kitchen designed for spontaneous dinners and lifelong friendships.",
      image: "../assets/rooms/coworking-commons.jpg",
      metrics: [
        { val: "1 Gbps", lbl: "Dual-ISP Symmetrical Fiber" },
        { val: "24/7", lbl: "Smart-Lock Commons Access" },
        { val: "18+", lbl: "Monthly Community Events" },
        { val: "100%", lbl: "Verified Resident Community" }
      ]
    }
  },

  events: [
    {
      id: "ev-1",
      date: "FRI • 7:00 PM",
      title: "Rooftop Harvest-to-Table Dinner",
      hub: "Dhanmondi Lakeview Sanctuary",
      spots: "14 / 20 joined"
    },
    {
      id: "ev-2",
      date: "SAT • 10:30 AM",
      title: "Urban Aquaponics & Composting Workshop",
      hub: "Uttara Solar Villa",
      spots: "18 / 25 joined"
    },
    {
      id: "ev-3",
      date: "SUN • 6:00 PM",
      title: "Dhaka Founders & Creators Demo Night",
      hub: "Banani Maker Loft",
      spots: "22 / 30 joined"
    },
    {
      id: "ev-4",
      date: "WED • 8:00 PM",
      title: "Acoustic Courtyard & Tea Circle",
      hub: "Lalmatia Heritage House",
      spots: "11 / 18 joined"
    }
  ],

  safeguards: [
    {
      code: "NO-01 • TARIFF LOCK",
      title: "Zero Arbitrary Utility Markups",
      desc: "Electricity & water bills are passed through at exact DPDC, DESCO, and WASA residential slabs — never inflated."
    },
    {
      code: "NO-02 • 24H NOTICE",
      title: "Mandatory 24-Hour Entry Notice",
      desc: "No unannounced landlord or staff entry. Every maintenance visit requires verifiable 24-hour digital notice."
    },
    {
      code: "NO-03 • NO LOCKOUTS",
      title: "Statutory 30-Day Notice Protection",
      desc: "Self-help lockouts are strictly prohibited. All tenancies follow Bangladesh Premise Rent Control Act 1991."
    },
    {
      code: "NO-04 • DEPOSIT ESCROW",
      title: "1–2 Month Capped Escrow Deposit",
      desc: "Deposits never mix with revenue. Held in escrow with photo check-in checklists and 14-day statutory refund."
    }
  ]
};
