import Link from "next/link";
import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList, StatCard } from "@atlas/ui";
import { LineChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";

export const metadata: Metadata = { title: "Subsector Intelligence", description: "The four Critical Manufacturing subsectors - Primary Metals, Machinery, Electrical Equipment and Transportation Equipment - compared on establishments, employment, payroll, industrial production, capacity utilization and reported releases." };

const IND: [string, string][] = [["establishments", "Establishments"], ["employment", "Employment (mid-March)"], ["annual_payroll", "Annual payroll"],
  ["industrial_production", "Industrial production"], ["capacity_utilization", "Capacity utilization"], ["tri_releases", "TRI reported releases"]];

export default async function Subsectors() {
  const d = await api<any>("/subsectors");
  const ipSeries = d.subsectors.filter((s: any) => s.ip_series.length).map((s: any, i: number) => ({ key: s.naics, slot: i, name: s.name, data: s.ip_series.map((p: any) => [p.period, p.value]) }));
  return (
    <div className="space-y-6">
      <PageHeader title="Subsector Intelligence" crumbs={crumbsFor("/subsectors")} badges={<><Badge tone="accent">Sector 04</Badge><Badge>4 subsectors</Badge></>}
        description="CISA defines the Critical Manufacturing Sector through four core subsectors. Each is a NAICS subsector, so official statistics describe them consistently. Compare them here, then open a subsector for its products, value chain and security considerations." />
      <Callout title="Reading this page">{d.note} An em dash means the value is not loaded or is withheld — never zero.</Callout>
      <div className="grid gap-5 xl:grid-cols-2">
        {d.subsectors.map((s: any) => (
          <Card key={s.slug}>
            <CardTitle sub={`NAICS ${s.naics}`} action={<Link className="link text-sm" href={s.route}>Open subsector</Link>}>{s.name}</CardTitle>
            {s.summary && <p className="mb-3 text-sm">{s.summary}</p>}
            <div className="grid gap-2 sm:grid-cols-2">
              {IND.map(([k, label]) => s.indicators[k]
                ? <StatCard key={k} kpi={{ id: `${s.naics}-${k}`, label, group: "", note: null, observation: s.indicators[k] }} />
                : <div key={k} className="rounded-lg border border-dashed border-line p-3 text-sm"><span className="block text-muted">{label}</span><span className="num text-lg">—</span><span className="block text-xs text-muted">Not loaded</span></div>)}
            </div>
            <details className="mt-3 text-sm"><summary className="cursor-pointer font-medium text-accent">Industry groups ({s.groups.length})</summary>
              <ul className="mt-2 grid gap-1 sm:grid-cols-2">{s.groups.map((g: any) => <li key={g.code}><Link className="link" href={`/industries/${g.code}`}><span className="num">{g.code}</span> {g.title}</Link></li>)}</ul>
            </details>
          </Card>
        ))}
      </div>
      {ipSeries.length > 0 && (
        <Card>
          <CardTitle sub="Industrial production index, 2017 = 100, seasonally adjusted (Federal Reserve G.17). Lines show change relative to each subsector's own 2017 level.">Output trends compared</CardTitle>
          <LineChart title="Industrial production by subsector" unit="index" series={ipSeries} source="Board of Governors of the Federal Reserve System, G.17 Industrial Production and Capacity Utilization" />
        </Card>
      )}
      <SourceList sources={d.sources} />
    </div>
  );
}
