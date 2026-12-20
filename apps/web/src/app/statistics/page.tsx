import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

export const metadata: Metadata = { title: "Production Statistics", description: "Monthly industrial production and capacity utilization for primary metals, machinery, electrical equipment, transportation equipment and selected industries, from the Federal Reserve's G.17 release." };

export default function Page() {
  return (
    <div>
      <PageHeader title="Production Statistics" crumbs={crumbsFor("/statistics")} badges={<><Badge tone="accent">Federal Reserve G.17</Badge><Badge>Monthly since 2000</Badge></>}
        description="How much the critical manufacturing industries produce, and how hard their capacity is working. Industrial production indexes measure real output relative to 2017; capacity utilization compares output with estimated capacity." />
      <div className="mb-5"><Callout title="What is and is not here">Loaded: Federal Reserve G.17 industrial production indexes and capacity utilization rates for the four subsectors and fourteen industries (seasonally adjusted, monthly). Not loaded: physical production volumes (for example tons of steel or numbers of vehicles), USGS mineral commodity data and Census product shipments. An index is never presented as a quantity. See <Link className="link" href="/data">Data and methodology</Link>.</Callout></div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["production"]} defaultMetric="industrial-production-index" /></Suspense>
    </div>
  );
}
