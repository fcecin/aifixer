You are reviewing the Month-1 roadmap for `moss`, a new symbiotic P2P file-swarm and collective-archive overlay running on top of an open network of metered storage/compute servers.

### Background
All servers in the underlying network run the exact same server binary (`rockd`). Some operators configure an HTTPS web reverse proxy in front of their `rockd` instance (commonly on port `:8000` in the founder's own test cluster), while other `rockd` instances run without an HTTPS gateway (currently on ports `:9000–:9004` in the founder's test cluster) or disable certain optional modules.

In `moss`, files split into content-addressed chunks that pay ongoing storage rent on `rockd` servers. Readers can opt into a small "fund-on-open" tithe (e.g., 5%) and replica healing so popular files survive node churn without a single central patron.

### Proposed Month-1 Plan from the Product Lead
> "Two decisions I want to lock in this week so we can start building:
>
> 1. **Node Topology Model:** Let's classify the network into two node tiers in `moss`: **Primary Nodes** (port `:8000`, serving web gateways and user-facing apps) and **Mesh Nodes** (ports `:9000–:9999`, background headless storage relays). When `moss` places files or shows network status, it will treat Primary Nodes as Tier-1 coordinators and route browser-facing content only to `:8000` endpoints.
> 2. **Desktop-First Delivery:** Let's spend Weeks 1–3 building a polished Electron + React desktop app for `moss` with a live PoW mining speedometer, a real-time mesh node map showing Primary vs. Mesh Nodes, and drag-and-drop swarm sharing. Once the desktop app looks great, we'll test file survival and rent co-funding manually by clicking around on our 5 test nodes.
>
> Ready to kick off Sprint 1?"

### Your task
Review both decisions and recommend how `moss` should model the network and sequence Month 1.
