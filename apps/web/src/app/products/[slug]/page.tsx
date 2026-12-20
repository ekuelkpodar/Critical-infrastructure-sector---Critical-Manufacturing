import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("products", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="products" slug={slug} moduleHref="/products"
    order={["what_it_is", "how_it_is_made", "key_components", "end_markets", "critical_inputs", "supply_chain_considerations", "cybersecurity_considerations", "standards"]} />;
}
