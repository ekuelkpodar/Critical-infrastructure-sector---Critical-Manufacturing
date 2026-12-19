import Link from "next/link";
import type { Metadata } from "next";
import type { Kpi, Observation } from "@atlas/types";
import { Badge, Callout, Card, CardTitle, NotAvailableCard, SourceList, StatCard, formatValue } from "@atlas/ui";
import { BarChart, LineChart, TreemapChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { Tour } from "@/components/Tour";
import { api } from "@/lib/api";
import { getObs, sourceLine, toSeries } from "@/lib/series";

export const metadata: Metadata = { title: "National Overview", description: "Executive dashboard for the U.S. Critical Manufacturing Sector (Sector 04): establishments, employment, payroll, industrial production, capacity utilization and environmental reporting for primary metals, machinery, electrical equipment and transportation equipment, each with its source." };

const GROUPS = ["Economy", "Subsectors", "Production", "Trade", "Environment"];
export const SUBSECTOR_SHORT: Record<string, string> = { "naics:331": "Primary metals", "naics:333": "Machinery", "naics:335": "Electrical equipment", "naics:336": "Transportation equipment" };
const SUBS = Object.keys(SUBSECTOR_SHORT);

export default async function Overview() {
  const [o, ind, ip, cu, cbpEmp, tri] = await Promise.all([
    api<{ sector: any; kpis: Kpi[]; comparison: Observation[]; not_available: { label: string; reason: string }[]; coverage: any; datasets: any[] }>("/overview"),
    api<{ industries: any[]; establishments_period: string; establishments_provenance: any }>("/industries"),
    getObs("metric=industrial-production-index&region=US&limit=5000"),
    getObs("metric=capacity-utilization&region=US&limit=5000"),
    getObs("metric=employment&region=US&dataset=census-cbp-critical-manufacturing&limit=1000"),
    getObs("entity=sector:critical-manufacturing&region=US&dataset=epa-tri-critical-manufacturing&limit=500"),
  ]);
  const groups = ind.industries.filter((i) => i.level === 4 && i.establishments != null);
  const ipSubs = ip.rows.filter((r) => SUBS.includes(r.entity_key));
  const cuSubs = cu.rows.filter((r) => SUBS.includes(r.entity_key));
  const empYears = Array.from(new Set(cbpEmp.rows.map((r) => r.period))).sort();
  const triWaste = ["tri-waste-recycled", "tri-waste-energy-recovery", "tri-waste-treated", "tri-waste-released"];
  const triYears = Array.from(new Set(tri.rows.map((r) => r.period))).sort();
  const triName: Record<string, string> = { "tri-waste-recycled": "Recycled", "tri-waste-energy-recovery": "Energy recovery", "tri-waste-treated": "Treated", "tri-waste-released": "Disposed of or released" };
  const g17 = ip.provenance["frb-g17-critical-manufacturing"];

  return (
    <div className="space-y-6">
      <PageHeader title="National Overview" crumbs={crumbsFor("/overview")}
        description={<>The U.S. Critical Manufacturing Sector at a glance. Every figure is a dated observation from a named public source; open <em>Definition and source</em> on any card to see how it was measured and what it does not cover.</>}
        badges={<><Badge tone="accent">Sector 04 of 16</Badge><Badge>{o.coverage.observations.toLocaleString()} observations · {o.coverage.first_year}–{o.coverage.last_year}</Badge><Badge>{o.coverage.datasets_loaded} of {o.coverage.datasets_registered} registered datasets loaded</Badge></>} />
      <Tour />

      <Card id="tour-sector">
        <div className="grid gap-4 lg:grid-cols-[1fr_auto]">
          <div>
            <h2 className="text-base font-semibold">What is the Critical Manufacturing Sector?</h2>
            <p className="mt-1 max-w-[80ch] text-[0.95rem]">{o.sector.description}</p>
            <p className="mt-2 text-sm text-muted">Sector Risk Management Agency: {o.sector.srma}</p>
            <ul className="mt-3 flex flex-wrap gap-2">
              {(o.sector.subsectors ?? []).map((s: any) => <li key={s.slug}><Link href={s.route} className="inline-flex items-center gap-1.5 rounded-md border border-line bg-surface px-2.5 py-1 text-sm hover:border-accent"><span className="num text-xs text-muted">NAICS {s.naics}</span>{s.name}</Link></li>)}
            </ul>
          </div>
          <dl className="grid grid-cols-3 gap-4 self-start text-center lg:w-80">
            {[[o.coverage.industry_categories, "NAICS categories"], [o.coverage.products_profiled, "products profiled"], [16, "infrastructure sectors"]].map(([v, l]) => (
              <div key={l as string} className="rounded-md bg-surface-2 px-2 py-3"><dd className="num text-xl font-semibold">{v}</dd><dt className="text-xs text-muted">{l}</dt></div>
            ))}
          </dl>
        </div>
      </Card>

      {GROUPS.map((g) => {
        const ks = o.kpis.filter((k) => k.group === g);
        if (!ks.length) return null;
        return (
          <section key={g} aria-labelledby={`g-${g}`} id={g === "Economy" ? "tour-kpis" : undefined}>
            <h2 id={`g-${g}`} className="mb-2 text-lg font-semibold">{g}</h2>
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{ks.map((k) => <StatCard key={k.id} kpi={k} />)}</div>
          </section>
        );
      })}

      <Callout tone="caution" title="Different programs, different questions">
        County Business Patterns counts establishments, mid-March employees and payroll once a year. The Federal Reserve&apos;s G.17 indexes measure monthly real output relative to 2017. TRI covers only facilities above reporting thresholds. The Atlas shows each with its own period and source and never splices them into one series.
      </Callout>

      <div className="grid gap-5 xl:grid-cols-2" id="tour-charts">
        <Card>
          <CardTitle sub="Industrial production index, 2017 = 100, seasonally adjusted, monthly (Federal Reserve G.17). Compare changes over time, not levels between lines.">Output since 2000, by subsector</CardTitle>
          <LineChart title="Industrial production by critical manufacturing subsector" unit="index" series={toSeries(ipSubs, "entity_key", SUBSECTOR_SHORT, SUBS)} source={sourceLine(g17)}
            markX={[{ x: "2008-09", label: "2008 financial crisis" }, { x: "2020-04", label: "COVID-19 shutdowns" }]} />
        </Card>
        <Card>
          <CardTitle sub="Output as a percent of estimated capacity, seasonally adjusted, monthly (Federal Reserve G.17)">Capacity utilization</CardTitle>
          <LineChart title="Capacity utilization by critical manufacturing subsector" unit="percent of capacity" series={toSeries(cuSubs, "entity_key", SUBSECTOR_SHORT, SUBS)} source={sourceLine(cu.provenance["frb-g17-critical-manufacturing"])} />
        </Card>
        <Card>
          <CardTitle sub="Paid employees in the pay period including March 12, by subsector (County Business Patterns). Values carry Census noise infusion." action={<Link className="link text-sm" href="/economy">Economic Intelligence</Link>}>Employment by subsector</CardTitle>
          <BarChart title="Critical manufacturing employment by subsector" unit="employees" stacked categories={empYears}
            series={SUBS.map((k, i) => ({ name: SUBSECTOR_SHORT[k], slot: i, data: empYears.map((y) => cbpEmp.rows.find((r) => r.entity_key === k && r.period === y)?.value ?? null) }))}
            source={sourceLine(cbpEmp.provenance["census-cbp-critical-manufacturing"])} />
        </Card>
        <Card>
          <CardTitle sub={`Establishments with paid employees by industry group, ${ind.establishments_period}. Select a tile to open the industry.`}>Where the establishments are, by industry group</CardTitle>
          <TreemapChart title={`Critical manufacturing establishments by industry group, ${ind.establishments_period}`} unit="establishments" height={340}
            data={groups.map((i, n) => ({ name: i.title, value: i.establishments, slot: n % 8, href: `/industries/${i.code}` }))} source={sourceLine(ind.establishments_provenance)} />
        </Card>
        {triYears.length > 0 && (
          <Card>
            <CardTitle sub="Production-related waste managed by TRI-reporting facilities in NAICS 331, 333, 335 and 336, pounds" action={<Link className="link text-sm" href="/environment">Environmental Intelligence</Link>}>How reported waste is managed</CardTitle>
            <BarChart title="Production-related waste managed by method, critical manufacturing" unit="pounds" stacked categories={triYears}
              series={triWaste.map((mt, i) => ({ name: triName[mt], slot: [2, 3, 0, 7][i], data: triYears.map((y) => tri.rows.find((r) => r.metric === mt && r.period === y)?.value ?? null) }))} source={sourceLine(tri.provenance["epa-tri-critical-manufacturing"])} />
            <p className="mt-2 text-xs text-muted">A reported quantity is not a measure of exposure, toxicity, environmental harm or regulatory violation.</p>
          </Card>
        )}
        <Card>
          <CardTitle sub="Open a subsector for its products, value chain, statistics and security considerations">Explore the four subsectors</CardTitle>
          <ul className="grid gap-2 sm:grid-cols-2">
            {(o.sector.subsectors ?? []).map((s: any) => {
              const emp = o.comparison.find((c) => c.entity.key === `naics:${s.naics}` && c.metric.slug === "employment");
              return (
                <li key={s.slug}><Link href={s.route} className="block rounded-lg border border-line p-3 hover:border-accent">
                  <span className="block text-sm font-semibold">{s.name}</span>
                  <span className="num block text-xs text-muted">NAICS {s.naics}{emp ? ` · ${formatValue(emp.value, emp.unit, { compact: true })} employees (${emp.period})` : ""}</span>
                </Link></li>
              );
            })}
          </ul>
          <p className="mt-3 text-sm"><Link className="link" href="/subsectors">Compare the subsectors side by side</Link></p>
        </Card>
      </div>

      <section aria-labelledby="na">
        <h2 id="na" className="mb-1 text-lg font-semibold">Not yet available</h2>
        <p className="mb-3 text-sm text-muted">These indicators are part of the dashboard design but have no verified data loaded. They are shown as missing, never as zero.</p>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{o.not_available.map((n) => <NotAvailableCard key={n.label} label={n.label} reason={n.reason} />)}</div>
      </section>

      <Card>
        <CardTitle sub="Which datasets feed this dashboard" action={<Link className="link text-sm" href="/data">Data and methodology</Link>}>Data coverage</CardTitle>
        <ul className="grid grid-cols-1 gap-x-6 gap-y-1.5 text-sm sm:grid-cols-2">
          {o.datasets.map((d) => (
            <li key={d.slug} className="flex min-w-0 flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-line/60 py-1">
              <span className="min-w-0 truncate">{d.name}</span>
              {d.loaded ? <Badge tone="positive">{formatValue(d.row_count, undefined, { compact: false })} rows · {d.retrieved_at}</Badge> : <Badge tone="caution">Not loaded</Badge>}
            </li>
          ))}
        </ul>
        <div className="mt-4"><SourceList sources={o.sector.sources} title="Sector definition sources" /></div>
      </Card>
    </div>
  );
}
