import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Raw and Critical Materials", description: "The ores, scrap, metals, critical minerals and advanced materials critical manufacturing depends on, where supply is concentrated, and what each becomes." };

export default async function Page() {
  const list = await getList("materials");
  return (
    <div>
      <PageHeader title="Raw and Critical Materials" crumbs={crumbsFor("/raw-materials")} badges={<Badge>{list.count} materials</Badge>} description="The ores, scrap, metals, critical minerals and advanced materials critical manufacturing depends on, where supply is concentrated, and what each becomes." />
      
      <ContentBrowser items={list.items} noun="raw materials" />
    </div>
  );
}
