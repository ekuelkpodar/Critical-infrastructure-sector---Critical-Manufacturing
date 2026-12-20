import type { Metadata } from "next";
import { Badge, Card, CardTitle, SourceList } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { IndustryTable } from "@/components/tables";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Manufacturing Industries", description: "The NAICS 331, 333, 335 and 336 taxonomy of the Critical Manufacturing Sector, from subsectors to six-digit industries, with establishment counts." };

export default async function Industries() {
  const d = await api<any>("/industries");
  const groups = d.industries.filter((i: any) => i.level === 4);
  return (
    <div className="space-y-6">
      <PageHeader title="Manufacturing Industries" crumbs={crumbsFor("/industries")} badges={<><Badge tone="accent">NAICS 2022 · Subsectors 331, 333, 335, 336</Badge><Badge>{d.industries.length} categories</Badge></>}
        description="The four NAICS subsectors CISA uses to define the Critical Manufacturing Sector: primary metals, machinery, electrical equipment and transportation equipment. Browse the official classification from subsector down to individual industries." />
      <Card>
        <CardTitle sub={`Establishments with paid employees, ${d.establishments_period}. Select a bar to open the industry group.`}>Industry groups compared</CardTitle>
        <BarChart title={`Establishments by critical manufacturing industry group, ${d.establishments_period}`} unit="establishments" horizontal labels categories={groups.map((g: any) => `${g.code} ${g.title.replace(/ Manufacturing$/, "")}`)}
          series={[{ name: "Establishments", data: groups.map((g: any) => g.establishments) }]} links={groups.map((g: any) => `/industries/${g.code}`)} source={sourceLine(d.establishments_provenance)} />
      </Card>
      <Card>
        <CardTitle sub="Sortable. A dash means the count is not in the loaded extract — it does not mean zero.">Full taxonomy</CardTitle>
        <IndustryTable rows={d.industries} period={d.establishments_period} />
      </Card>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
