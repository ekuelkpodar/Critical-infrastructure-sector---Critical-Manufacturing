// The 35 modules, organised into seven navigation groups. `n` is the module number in the specification.
export type Module = { n: number; href: string; title: string; purpose: string; icon: string };
export type NavGroup = { key: string; title: string; blurb: string; modules: Module[] };

export const NAV: NavGroup[] = [
  { key: "explore", title: "Explore", blurb: "Start here: the sector at a glance, on the map and as a network of ideas.", modules: [
    { n: 1, href: "/overview", title: "National Overview", purpose: "Executive critical manufacturing dashboard", icon: "LayoutDashboard" },
    { n: 2, href: "/ecosystem", title: "Industry Ecosystem", purpose: "Interactive industry structure", icon: "Network" },
    { n: 12, href: "/atlas", title: "Geographic Atlas", purpose: "Aggregated geographic industry statistics", icon: "Map" },
    { n: 20, href: "/graph", title: "Knowledge Graph", purpose: "Interactive semantic relationships", icon: "Share2" },
    { n: 19, href: "/cross-sector", title: "Cross-Sector Dependencies", purpose: "Connections to other infrastructure sectors", icon: "Waypoints" },
  ]},
  { key: "industry", title: "Industry", blurb: "The four subsectors, what they make, where it happens and who takes part.", modules: [
    { n: 3, href: "/subsectors", title: "Subsector Intelligence", purpose: "The four critical manufacturing subsectors compared", icon: "Layers" },
    { n: 4, href: "/segments/primary-metals", title: "Primary Metals", purpose: "Iron, steel, aluminum, nonferrous metals and foundries", icon: "Flame" },
    { n: 5, href: "/segments/machinery", title: "Machinery", purpose: "Agricultural, construction, industrial and power machinery", icon: "Cog" },
    { n: 6, href: "/segments/electrical-equipment", title: "Electrical Equipment", purpose: "Grid equipment, motors, batteries and appliances", icon: "Zap" },
    { n: 7, href: "/segments/transportation-equipment", title: "Transportation Equipment", purpose: "Vehicles, aerospace, rail and ships", icon: "Truck" },
    { n: 8, href: "/industries", title: "Manufacturing Industries", purpose: "NAICS 331, 333, 335 and 336 taxonomy", icon: "Factory" },
    { n: 9, href: "/products", title: "Products and Components", purpose: "Encyclopedia of critical manufactured products", icon: "Package" },
    { n: 11, href: "/facilities", title: "Industrial Facility Taxonomy", purpose: "Educational profiles of facility types", icon: "Building2" },
    { n: 13, href: "/organizations", title: "Corporate Ecosystem", purpose: "Public company and organization profiles", icon: "Landmark" },
  ]},
  { key: "intelligence", title: "Intelligence", blurb: "Statistics, supply chains, trade and the economy - each number with its source.", modules: [
    { n: 14, href: "/supply-chain", title: "Supply Chain Intelligence", purpose: "Multi-tier manufacturing value chains", icon: "GitBranch" },
    { n: 15, href: "/raw-materials", title: "Raw and Critical Materials", purpose: "Metals, minerals and material inputs", icon: "Mountain" },
    { n: 16, href: "/statistics", title: "Production Statistics", purpose: "Industrial production and capacity utilization", icon: "BarChart3" },
    { n: 17, href: "/trade", title: "Trade Intelligence", purpose: "Imports, exports and trade data status", icon: "Ship" },
    { n: 18, href: "/economy", title: "Economic Intelligence", purpose: "Establishments, employment and payroll", icon: "TrendingUp" },
    { n: 26, href: "/environment", title: "Environmental Intelligence", purpose: "Releases, waste and sustainability", icon: "Leaf" },
  ]},
  { key: "security", title: "Security and Safety", blurb: "How manufacturers protect people, production and the supply chain.", modules: [
    { n: 21, href: "/technology", title: "Industrial Technology", purpose: "IT, OT, automation and robotics education", icon: "Cpu" },
    { n: 22, href: "/cyber", title: "Cybersecurity Intelligence", purpose: "Manufacturing cyber threat categories", icon: "ShieldAlert" },
    { n: 23, href: "/cyber-defense", title: "Cyber Defense Center", purpose: "Defensive controls and implementation guidance", icon: "ShieldCheck" },
    { n: 24, href: "/physical-security", title: "Physical Security", purpose: "Protective security principles", icon: "Lock" },
    { n: 25, href: "/industrial-safety", title: "Industrial Safety", purpose: "Machine, energy, metals and workplace safety", icon: "HardHat" },
    { n: 27, href: "/incidents", title: "Incident Intelligence", purpose: "Cyber, safety and supply chain incident lessons", icon: "History" },
    { n: 28, href: "/regulations", title: "Regulatory Intelligence", purpose: "Laws, standards and guidance", icon: "Scale" },
    { n: 29, href: "/emergency", title: "Emergency Preparedness", purpose: "Preparedness and recovery education", icon: "Siren" },
    { n: 30, href: "/resilience", title: "Resilience Intelligence", purpose: "Business, supply chain and operational resilience", icon: "LifeBuoy" },
  ]},
  { key: "research", title: "Research and Simulation", blurb: "Experiment with fictional systems and follow the research.", modules: [
    { n: 31, href: "/simulation", title: "Simulation Laboratory", purpose: "Synthetic educational simulations", icon: "Activity" },
    { n: 32, href: "/research", title: "Research Intelligence", purpose: "Papers, reports and scientific developments", icon: "BookOpen" },
    { n: 33, href: "/emerging-tech", title: "Emerging Technologies", purpose: "Smart factories, additive manufacturing, AI", icon: "Rocket" },
  ]},
  { key: "learn", title: "Learn", blurb: "Courses, quizzes and things to share.", modules: [
    { n: 34, href: "/academy", title: "Learning Academy", purpose: "Interactive educational courses", icon: "GraduationCap" },
    { n: 35, href: "/reports", title: "Reports and Sharing", purpose: "Publish and export educational insights", icon: "FileText" },
  ]},
  { key: "data", title: "Data and Administration", blurb: "Where every number comes from, and how it is reviewed.", modules: [
    { n: 36, href: "/data", title: "Data and Methodology", purpose: "Dataset sources, definitions and limitations", icon: "Database" },
  ]},
];

export const EXTRA_LINKS = [
  { href: "/assistant", title: "Critical Manufacturing Assistant", purpose: "Ask questions answered from Atlas content", icon: "MessagesSquare" },
  { href: "/assessment", title: "Security Maturity Self-Assessment", purpose: "Private, voluntary organisational self-assessment", icon: "ClipboardCheck" },
];

export const ALL_MODULES: Module[] = NAV.flatMap((g) => g.modules);

export function findModule(pathname: string): { group: NavGroup; module: Module } | null {
  let best: { group: NavGroup; module: Module } | null = null;
  for (const group of NAV) for (const module of group.modules) {
    if (pathname === module.href || pathname.startsWith(module.href + "/")) {
      if (!best || module.href.length > best.module.href.length) best = { group, module };
    }
  }
  return best;
}
