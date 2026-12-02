# Enterprise Inter-Domain BGP Architecture & Traffic Engineering Suite

![Architecture](https://img.shields.io/badge/Architecture-RFC%204271%20Inter--Domain%20BGP4%20Suite-0284c7?style=flat-square)
![Traffic Engineering](https://img.shields.io/badge/Traffic%20Engineering-Local--Pref%20%7C%20AS--Path%20%7C%20MED%20%7C%20Weight-0ea5e9?style=flat-square)
![Scale](https://img.shields.io/badge/Scale-CIDR%20Aggregation%20(AS--Set)%20%2B%20Route%20Reflection-6366f1?style=flat-square)
![Multi-Vendor](https://img.shields.io/badge/Multi--Vendor-Cisco%20IOS%20%7C%20Huawei%20VRP-f97316?style=flat-square)
![Automation](https://img.shields.io/badge/Automation-Python%20Zero--Touch%20API-22c55e?style=flat-square)

---

## 1. Executive Business Case & Architectural Overview

Multi-homed enterprise autonomous systems and transit providers depend on **Border Gateway Protocol (`BGP-4`, RFC 4271)** to steer outbound and inbound WAN traffic deterministically across primary/backup ISP circuits, compress Internet/WAN routing tables safely without introducing routing loops, and scale internal prefix propagation cleanly.

This repository delivers a four-module **Enterprise BGP Engineering & Traffic Control Suite**:

1. **[`01-ebgp-ibgp-peering-architecture`](01-ebgp-ibgp-peering-architecture/) — Multi-AS EBGP & Loopback-Anchored IBGP (`next-hop-self`):**
   - Establishes resilient loopback-sourced IBGP sessions over an IGP underlay paired with single-hop/multi-hop EBGP interconnections, demonstrating why `next-hop-self` (`peer next-hop-local`) and IGP synchronization avoidance are foundational to transit AS packet forwarding.
2. **[`02-bgp-route-aggregation`](02-bgp-route-aggregation/) — CIDR Supernet Summarization (`summary-only` & `as-set`):**
   - Reduces downstream RIB/FIB footprint and isolates local link flaps via explicit `aggregate-address` supernetting while preserving origin AS lineage inside `AS_SET` attributes to prevent inter-AS routing loops.
3. **[`03-bgp-route-reflector-cluster`](03-bgp-route-reflector-cluster/) — IBGP Split-Horizon Scaling via Route Reflection (`RFC 4456`):**
   - Replaces $N(N-1)/2$ IBGP full-mesh sessions with redundant Route Reflector peering (`ORIGINATOR_ID` & `CLUSTER_LIST` loop prevention).
4. **[`04-bgp-best-path-traffic-engineering`](04-bgp-best-path-traffic-engineering/) — Deterministic 13-Step Best-Path Selection & Asymmetric/Symmetric Traffic Engineering:**
   - Engineers **outbound traffic** via AS-wide `LOCAL_PREF` (and node-local `Weight` / `PrefVal`) and **inbound return traffic** via `AS_PATH` prepending and `MED` (`Multi-Exit Discriminator`).

---

## 2. Production GNS3 Topologies Across All Four Modules

### Module 1: Multi-AS EBGP & Loopback IBGP (`Next-Hop-Self`) Architecture
![EBGP & IBGP Peering Topology](01-ebgp-ibgp-peering-architecture/docs/topology.png)

### Module 2: BGP CIDR Route Aggregation & `AS_SET` Loop Prevention
![BGP Route Aggregation Topology](02-bgp-route-aggregation/docs/topology.png)

### Module 3: Scalable IBGP Route Reflector Control Plane
![BGP Route Reflector Topology](03-bgp-route-reflector-cluster/docs/topology.png)

### Module 4: BGP Best-Path Attribute Traffic Engineering (`Local_Pref`, `AS_Path`, `MED`)
![BGP Traffic Engineering Topology](04-bgp-best-path-traffic-engineering/docs/topology.png)

---

## 3. BGP Best-Path Decision & Traffic Engineering Pipeline

```mermaid
flowchart LR
    A["Valid Next-Hop?"] --> B["1. Weight / PrefVal<br/>(Router-Local Outbound)"]
    B --> C["2. LOCAL_PREF<br/>(AS-Wide Outbound Primary)"]
    C --> D["3. Locally Originated"]
    D --> E["4. Shortest AS_PATH<br/>(Inbound/Outbound TE)"]
    E --> F["5. Origin (i > e > ?)"]
    F --> G["6. Lowest MED<br/>(Inbound Dual-Homed ISP TE)"]
    G --> H["7. EBGP > IBGP"]
    H --> I["8. Lowest IGP Metric to NH"]
```

---

## 4. Multi-Vendor Implementation Reference (Cisco IOS ↔ Huawei VRP)

| BGP Traffic Engineering Lever | Cisco IOS (`15.x`) | Huawei VRP (`AR / NE-Series`) |
| :--- | :--- | :--- |
| **Loopback IBGP + Next-Hop-Self** | `neighbor 10.0.2.2 update-source Loopback0`<br>`neighbor 10.0.2.2 next-hop-self` | `peer 10.0.2.2 connect-interface LoopBack0`<br>`peer 10.0.2.2 next-hop-local` |
| **Manual Aggregate + AS-Set** | `aggregate-address 172.16.0.0 255.255.252.0 as-set summary-only` | `aggregate 172.16.0.0 255.255.252.0 as-set detail-suppressed` |
| **Node-Local Preference** | `set weight 200` *(Route-Map)* | `apply preferred-value 200` *(Route-Policy)* |
| **AS-Wide Outbound TE** | `set local-preference 200` | `apply local-preference 200` |
| **Inbound AS-Path Prepend** | `set as-path prepend 65001 65001` | `apply as-path 65001 65001 additive` |
| **Inbound MED Engineering** | `set metric 50` | `apply cost 50` |

---

## 5. Repository Structure

```text
enterprise-bgp-traffic-engineering-suite/
├── README.md
├── 01-ebgp-ibgp-peering-architecture/
│   ├── DESIGN_SPEC.md | docs/topology.png | topology/ | configs/ | automation/
├── 02-bgp-route-aggregation/
│   ├── DESIGN_SPEC.md | docs/topology.png | topology/ | configs/ | automation/
├── 03-bgp-route-reflector-cluster/
│   ├── DESIGN_SPEC.md | docs/topology.png | topology/ | configs/ | automation/
└── 04-bgp-best-path-traffic-engineering/
    ├── DESIGN_SPEC.md | docs/topology.png | topology/ | configs/ | automation/
```
