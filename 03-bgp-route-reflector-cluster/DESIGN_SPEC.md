# LAB 3: BGP Route Reflector (Cisco IOS Version)

## Objectives
Upon completion of this task, you will be able to:
- Configure BGP Route Reflectors (RRs).
- Observe the transmission of routes through Route Reflectors.
- Understand how RRs solve the IBGP split-horizon rule.

## Networking Topology
The topology consists of 4 routers in a single AS:
- **AS 64511**: R1, R2, R3, R4
- R1 is an RR client of R2.
- R2 is an RR client of R3.
- R3 is an RR client of R4.
- All routers run OSPF in Area 0 to provide reachability within the AS.
- BGP peer relationships are established via directly connected physical interfaces (not loopbacks) as per the specific requirements of this lab.

### IP Address Plan
- **R1**: Ethernet0/0 (`10.0.12.1/24`), Loopback0 (`10.0.1.1/32`), Loopback1 (`10.1.1.1/24`)
- **R2**: Ethernet0/0 (`10.0.12.2/24`), Ethernet0/1 (`10.0.23.2/24`), Ethernet0/2 (`10.0.24.2/24`), Loopback0 (`10.0.2.2/32`)
- **R3**: Ethernet0/0 (`10.0.23.3/24`), Ethernet0/1 (`10.0.34.3/24`), Loopback0 (`10.0.3.3/32`)
- **R4**: Ethernet0/0 (`10.0.34.4/24`), Ethernet0/1 (`10.0.24.4/24`), Loopback0 (`10.0.4.4/32`)

## Configuration Procedure

### Step 1: Basic IP Configuration and IGP (OSPF)
Configure IP addresses on all routers and OSPF to ensure IGP reachability.
```ios
! Example for R2
interface Ethernet0/0
 ip address 10.0.12.2 255.255.255.0
 no shut
interface Ethernet0/1
 ip address 10.0.23.2 255.255.255.0
 no shut
interface Ethernet0/2
 ip address 10.0.24.2 255.255.255.0
 no shut

router ospf 1
 router-id 10.0.2.2
 network 10.0.2.2 0.0.0.0 area 0
 network 10.0.12.2 0.0.0.0 area 0
 network 10.0.23.2 0.0.0.0 area 0
 network 10.0.24.2 0.0.0.0 area 0
```

### Step 2: Configure BGP Peer Relationships and Route Reflectors
Establish the BGP sessions and configure the route reflectors according to the lab requirements.
*Note: In Cisco IOS, a router is made a route reflector by designating its peers as route-reflector clients.*

```ios
! On R1 (RR Client of R2)
router bgp 64511
 bgp router-id 10.0.1.1
 neighbor 10.0.12.2 remote-as 64511
 network 10.1.1.0 mask 255.255.255.0

! On R2 (RR for R1, RR Client of R3)
router bgp 64511
 bgp router-id 10.0.2.2
 neighbor 10.0.12.1 remote-as 64511
 neighbor 10.0.12.1 route-reflector-client
 neighbor 10.0.23.3 remote-as 64511
 neighbor 10.0.24.4 remote-as 64511

! On R3 (RR for R2, RR Client of R4)
router bgp 64511
 bgp router-id 10.0.3.3
 neighbor 10.0.23.2 remote-as 64511
 neighbor 10.0.23.2 route-reflector-client
 neighbor 10.0.34.4 remote-as 64511

! On R4 (RR for R3)
router bgp 64511
 bgp router-id 10.0.4.4
 neighbor 10.0.24.2 remote-as 64511
 neighbor 10.0.34.3 remote-as 64511
 neighbor 10.0.34.3 route-reflector-client
```

### Step 3: Verification
Verify that the `10.1.1.0/24` network advertised by R1 is successfully learned by all routers in the AS without the need for a full-mesh IBGP topology.

```ios
! On R3
R3# show ip bgp
! You should see `10.1.1.0/24` learned via `10.0.23.2` (R2).

! On R4
R4# show ip bgp
! You should see `10.1.1.0/24` learned. Because R2 and R4 also peer directly, R4 might learn it from R2 directly and also reflected by R3.
```
