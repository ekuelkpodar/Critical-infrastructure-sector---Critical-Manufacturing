import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";
import { BowTie, HierarchyOfControls, ProtectionLayers, SwissCheese } from "@/components/SafetyDiagrams";

export const metadata: Metadata = { title: "Industrial Safety", description: "How manufacturers prevent serious injuries, fires and explosions: hazardous energy control, machine guarding, combustible metal dust, molten metal, robotics, electrical safety and safety management." };
export default function Page() {
  return <Library href="/industrial-safety" table="safety_controls" title="Industrial Safety" noun="topics"
    description="Metal mills, foundries, machine shops and assembly plants share a set of serious hazards: stored energy in machines, moving parts, molten metal, combustible metal dust, electrical energy and heavy loads. Start with four ideas that explain how layered defences prevent harm, then explore each topic."
    notice={<Callout title="Prevention-focused">This module explains how injuries and accidents are prevented. It contains no information on how to defeat guards, interlocks, lockout devices or other safeguards.</Callout>}
    before={() => <section aria-label="Core concepts" className="grid gap-5 lg:grid-cols-2"><SwissCheese /><BowTie /><ProtectionLayers /><HierarchyOfControls /></section>} />;
}
