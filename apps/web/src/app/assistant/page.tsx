import type { Metadata } from "next";
import { PageHeader } from "@/components/PageHeader";
import { Assistant } from "./Assistant";

export const metadata: Metadata = { title: "Critical Manufacturing Assistant", description: "Ask questions about the Critical Manufacturing sector and get answers grounded in, and cited to, published Atlas content." };
export default function Page() {
  return (
    <div>
      <PageHeader title="Critical Manufacturing Assistant" crumbs={[{ href: "/", label: "Home" }, { label: "Assistant" }]} actions={false}
        description="Ask a question in plain language. Answers come only from published Atlas content and show the passages and sources they rely on." />
      <Assistant />
    </div>
  );
}
