# Synthetic data

Everything in this directory is **fictional**. It exists only to drive the Simulation Laboratory of the
Critical Manufacturing Intelligence Atlas (Sector 04). No file here describes a real facility, company, supplier,
network, product or location, and all quantities are abstract units.
Records loaded from this directory are classified `synthetic` and are labelled as such in the UI.

`simulation_models.content.yaml` (table `simulation_models`) describes the four models implemented in
`services/simulation/atlas_simulation/models.py`. The slugs and parameters are shared with the other sector atlases
so the future unified platform and Network Dynamics Engine can run the same engine; only the fictional scenario
framing is sector-specific:

| slug | method | fictional manufacturing scenario |
|---|---|---|
| `supply-disruption` | Monte Carlo | A fictional tier-1 component supplier feeding a fictional assembly plant loses part of its output; buffer stock, a qualified second source, surge capacity and recovery planning are compared. |
| `inventory-dynamics` | System dynamics | A fictional replacement-parts distributor facing a demand step and delivery delays (the bullwhip effect). |
| `network-redundancy` | Network science | A randomly generated multi-tier network: suppliers → component plants → assembly plants → dealers (labelled Supplier / Plant / Hub / Customer in the engine). Random link failures only; nothing is ranked or targeted. |
| `recovery-queue` | Discrete-event (SimPy) | A fictional machining and assembly line clearing an order backlog after an abstract outage. |

The self-assessment template is not synthetic data; it lives in `data/seeds/content/assessment_templates.yaml`.
