import type { Metadata } from "next";
import Link from "next/link";
import { Badge, Callout, Card, CardTitle } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";

export const metadata: Metadata = { title: "Trade Intelligence", description: "Imports and exports of metals, machinery, electrical equipment and transportation equipment. Trade by NAICS is ready to load once a Census API key is configured; until then this page explains what is pending and why." };

export default async function Page() {
  const m = await api<{ metrics: { slug: string; name: string; observations: number }[] }>("/metrics");
  const trade = m.metrics.filter((x) => x.slug.startsWith("trade-"));
  const loaded = trade.some((x) => x.observations > 0);
  return (
    <div className="space-y-5">
      <PageHeader title="Trade Intelligence" crumbs={crumbsFor("/trade")} badges={<><Badge tone="accent">Public statistics</Badge><Badge tone={loaded ? "positive" : "caution"}>{loaded ? "Loaded" : "Not loaded"}</Badge></>}
        description="Critical manufacturing goods cross borders at every tier: ores and scrap, semi-finished metals, components, machinery and finished vehicles and aircraft. Trade statistics show where the sector depends on imports and where it serves world markets." />
      {!loaded && <Callout tone="caution" title="Trade by NAICS is not loaded">The adapter for U.S. Census Bureau international trade statistics (NAICS 331, 333, 335 and 336) is implemented and unit-tested but has not been run, because the Census Data API requires a free key. Set <code>ATLAS_CENSUS_API_KEY</code> and run <code>atlas ingest trade</code>; the result enters the review queue before publication. Nothing on this page is estimated in the meantime.</Callout>}
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardTitle sub="Indicators registered in the data dictionary">Trade indicators</CardTitle>
          <ul className="space-y-1.5 text-sm">{trade.map((t) => <li key={t.slug} className="flex justify-between gap-3 border-b border-line/60 py-1"><span>{t.name}</span><span className="num text-muted">{t.observations ? `${t.observations} observations` : "—"}</span></li>)}</ul>
          {loaded && <p className="mt-3 text-sm"><Link className="link" href="/economy">Open the statistics explorer</Link></p>}
        </Card>
        <Card>
          <CardTitle sub="Qualitative context while statistics are pending">Where trade matters for resilience</CardTitle>
          <ul className="list-disc space-y-1 pl-5 text-sm">
            <li>Critical minerals and processed materials — see <Link className="link" href="/raw-materials">Raw and Critical Materials</Link>.</li>
            <li>Long-lead grid equipment such as large power transformers — see <Link className="link" href="/products/power-transformers">Power transformers</Link>.</li>
            <li>Steel and aluminum trade measures — see <Link className="link" href="/regulations/section-232-steel-aluminum">Section 232</Link>.</li>
            <li>Export controls on dual-use and defense items — see <Link className="link" href="/regulations/ear-export-administration-regulations">EAR</Link> and <Link className="link" href="/regulations/itar">ITAR</Link>.</li>
            <li>Logistics chokepoints — see the <Link className="link" href="/incidents/ever-given-suez-2021">Ever Given</Link> case study.</li>
          </ul>
        </Card>
      </div>
    </div>
  );
}
