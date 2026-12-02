# LAB 1: Basic BGP Configurations (Cisco IOS Version)

## Objectives
Upon completion of this task, you will be able to:
- Configure IBGP.
- Configure EBGP.
- Observe the BGP peer table.
- Specify the source interface for sending BGP messages.
- Configure EBGP multi-hop.
- Observe the changes in the next hops of IBGP and EBGP routes.

## Networking Topology
The topology consists of 5 routers in different ASes:
- **AS 64513**: R1
- **AS 64512**: R2, R3, R4
- **AS 64514**: R5
- R2, R3, and R4 run OSPF in Area 0 to provide reachability for their Loopback interfaces.
- R1 and R2 establish an EBGP session.
- R4 and R5 establish an EBGP session.
- R2, R3, and R4 form a full-mesh IBGP topology.

### IP Address Plan
- **R1**: Ethernet0/0 (`10.0.12.1/24`), Loopback0 (`10.0.1.1/32`), Loopback1 (`10.1.1.1/24`)
- **R2**: Ethernet0/0 (`10.0.12.2/24`), Ethernet0/1 (`10.0.23.2/24`), Loopback0 (`10.0.2.2/32`)
- **R3**: Ethernet0/0 (`10.0.23.3/24`), Ethernet0/1 (`10.0.34.3/24`), Loopback0 (`10.0.3.3/32`)
- **R4**: Ethernet0/0 (`10.0.34.4/24`), Ethernet0/1 (`10.0.45.4/24`), Loopback0 (`10.0.4.4/32`)
- **R5**: Ethernet0/0 (`10.0.45.5/24`), Loopback0 (`10.0.5.5/32`), Loopback1 (`10.1.5.5/24`)

## Configuration Procedure

### Step 1: Basic IP Configuration and IGP
Configure IP addresses on all routers. Configure OSPF on R2, R3, and R4 to ensure loopback reachability.
```ios
! Example for R2
interface Loopback0
 ip address 10.0.2.2 255.255.255.255
 ip ospf network point-to-point
interface Ethernet0/0
 ip address 10.0.12.2 255.255.255.0
 no shut
interface Ethernet0/1
 ip address 10.0.23.2 255.255.255.0
 no shut

router ospf 1
 router-id 10.0.2.2
 network 10.0.2.2 0.0.0.0 area 0
 network 10.0.23.2 0.0.0.0 area 0
```

### Step 2: Static Routes for EBGP Multihop
Since we are using loopback interfaces to peer via EBGP between R1-R2 and R4-R5, we need static routes.
```ios
! On R1
ip route 10.0.2.2 255.255.255.255 10.0.12.2

! On R2
ip route 10.0.1.1 255.255.255.255 10.0.12.1

! On R4
ip route 10.0.5.5 255.255.255.255 10.0.45.5

! On R5
ip route 10.0.4.4 255.255.255.255 10.0.45.4
```

### Step 3: Configure BGP
Establish the BGP sessions (IBGP full mesh and EBGP multihop).

```ios
! On R1
router bgp 64513
  bgp router-id 10.0.1.1
  neighbor 10.0.2.2 remote-as 64512
  neighbor 10.0.2.2 ebgp-multihop 2
  neighbor 10.0.2.2 update-source Loopback0
  network 10.0.1.0 mask 255.255.255.0
  network 10.1.1.0 mask 255.255.255.0

! On R2
router bgp 64512
  bgp router-id 10.0.2.2
  neighbor 10.0.1.1 remote-as 64513
 neighbor 10.0.1.1 ebgp-multihop 2
 neighbor 10.0.1.1 update-source Loopback0
 neighbor 10.0.3.3 remote-as 64512
 neighbor 10.0.3.3 update-source Loopback0
 neighbor 10.0.4.4 remote-as 64512
 neighbor 10.0.4.4 update-source Loopback0
 neighbor 10.0.3.3 next-hop-self
 neighbor 10.0.4.4 next-hop-self

! On R3
router bgp 64512
 bgp router-id 10.0.3.3
 neighbor 10.0.2.2 remote-as 64512
 neighbor 10.0.2.2 update-source Loopback0
 neighbor 10.0.4.4 remote-as 64512
 neighbor 10.0.4.4 update-source Loopback0

! On R4
router bgp 64512
 bgp router-id 10.0.4.4
 neighbor 10.0.2.2 remote-as 64512
 neighbor 10.0.2.2 update-source Loopback0
 neighbor 10.0.3.3 remote-as 64512
 neighbor 10.0.3.3 update-source Loopback0
 neighbor 10.0.5.5 remote-as 64514
 neighbor 10.0.5.5 update-source Loopback0
 neighbor 10.0.5.5 ebgp-multihop 2
 neighbor 10.0.2.2 next-hop-self
 neighbor 10.0.3.3 next-hop-self

! On R5
router bgp 64514
 bgp router-id 10.0.5.5
 neighbor 10.0.4.4 remote-as 64512
 neighbor 10.0.4.4 update-source Loopback0
 neighbor 10.0.4.4 ebgp-multihop 2
 network 10.1.5.0 mask 255.255.255.0
```

### Step 4: Verification
Verify BGP neighbors and routing tables.
```ios
! Check BGP neighbors
R2# show ip bgp summary

! Check BGP routes
R3# show ip bgp
```
You should see that R3 learns `10.1.1.0/24` from R2 (with next-hop `10.0.2.2`) and `10.1.5.0/24` from R4 (with next-hop `10.0.4.4`). The `next-hop-self` configuration ensures that the next-hop is reachable within the AS.
