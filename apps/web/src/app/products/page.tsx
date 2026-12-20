import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Products and Components", description: "Educational profiles of the metals, machinery, electrical equipment and transportation equipment that other critical infrastructure sectors depend on: how each is made, its critical inputs and its supply chain considerations." };

export default async function Products({ searchParams }: { searchParams: Promise<{ category?: string }> }) {
  const [{ category }, list] = await Promise.all([searchParams, getList("products")]);
  const cats = [...new Set(list.items.map((i) => i.category).filter(Boolean))] as string[];
  return (
    <div>
      <PageHeader title="Products and Components" crumbs={crumbsFor("/products")} badges={<><Badge>{list.count} products</Badge><Badge tone="accent">Four subsectors</Badge></>}
        description="What the Critical Manufacturing Sector makes and why other sectors depend on it: from steel plate and castings to power transformers, turbines, batteries, vehicles and aircraft engines. Each profile lists critical inputs, end markets and supply chain considerations." />
      <div className="mb-4"><Callout title="Educational scope">Profiles describe product families in general terms. They name no plants, capacities or customers, and contain no production volumes; statistics live in the Intelligence modules with their sources.</Callout></div>
      <ContentBrowser items={list.items} noun="products" initial={category ? { category } : {}}
        facets={[{ key: "category", label: "Subsector", values: cats.sort().map((c) => ({ value: c, label: c })) }]}
        metaKeys={[{ key: "naics", label: "NAICS", tone: "neutral" }]} />
    </div>
  );
}
