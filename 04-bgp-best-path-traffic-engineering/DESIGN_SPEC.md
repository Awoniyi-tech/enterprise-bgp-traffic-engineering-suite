# LAB 4: BGP Route Selection (Cisco IOS Version)

## Objectives
Upon completion of this task, you will be able to:
- Use the Local_Pref attribute to control BGP route selection.
- Use the AS_Path attribute to control BGP route selection.
- Use the MED attribute to control BGP route selection.

## Networking Topology
The topology consists of 4 routers in different ASes:
- **AS 64512**: R1, R2
- **AS 64513**: R3
- **AS 64514**: R4
- R1 connects to R2 (IBGP) and R3 (EBGP).
- R4 connects to R2 (EBGP) and R3 (EBGP).
- R4 advertises the `10.4.4.0/24` route to AS 64512 and AS 64513.

### IP Address Plan
- **R1**: Ethernet0/0 (`10.0.12.1/24`), Ethernet0/1 (`10.0.13.1/24`), Loopback0 (`10.0.1.1/32`)
- **R2**: Ethernet0/0 (`10.0.12.2/24`), Ethernet0/1 (`10.0.24.2/24`), Loopback0 (`10.0.2.2/32`)
- **R3**: Ethernet0/0 (`10.0.13.3/24`), Ethernet0/1 (`10.0.34.3/24`), Loopback0 (`10.0.3.3/32`)
- **R4**: Ethernet0/0 (`10.0.24.4/24`), Ethernet0/1 (`10.0.34.4/24`), Loopback0 (`10.0.4.4/32`), Loopback1 (`10.4.4.4/24`)

## Configuration Procedure

### Step 1: Basic IP Configuration and BGP Peerings
The baseline configuration establishes IP addresses and BGP peers.
```ios
! Example for R4
interface Loopback1
 ip address 10.4.4.4 255.255.255.0
interface Ethernet0/0
 ip address 10.0.24.4 255.255.255.0
 no shut
interface Ethernet0/1
 ip address 10.0.34.4 255.255.255.0
 no shut

router bgp 64514
 bgp router-id 10.0.4.4
 neighbor 10.0.24.2 remote-as 64512
 neighbor 10.0.34.3 remote-as 64513
 network 10.4.4.0 mask 255.255.255.0
```

### Step 2: Use Local_Pref to Control Route Selection
By default, R1 receives the route to `10.4.4.0/24` from both R2 (IBGP) and R3 (EBGP). Since EBGP routes are preferred over IBGP routes, R1 selects the path via R3.
To make R1 prefer the path via R2, configure a route-map on R1 to increase the Local_Pref of the route received from R2.

```ios
! On R1
access-list 1 permit 10.4.4.0 0.0.0.255
route-map PREF permit 10
 match ip address 1
 set local-preference 200
route-map PREF permit 20

router bgp 64512
 neighbor 10.0.12.2 route-map PREF in
```
*Wait for BGP convergence or clear BGP sessions `clear ip bgp * soft` to see the change.*

### Step 3: Use AS_Path to Control Route Selection
To influence inbound traffic from AS 64512, R4 can prepend its AS number multiple times when advertising the route to R2.

```ios
! On R4
access-list 1 permit 10.4.4.0 0.0.0.255
route-map ASPATH permit 10
 match ip address 1
 set as-path prepend 64514 64514
route-map ASPATH permit 20

router bgp 64514
 neighbor 10.0.24.2 route-map ASPATH out
```

### Step 4: Use MED to Control Route Selection
To make R1 prefer the path via R3 without using Local_Pref, R4 can set the MED value when advertising routes.

```ios
! On R4
access-list 1 permit 10.4.4.0 0.0.0.255
route-map SETMED1 permit 10
 match ip address 1
 set metric 100
route-map SETMED1 permit 20

route-map SETMED2 permit 10
 match ip address 1
 set metric 200
route-map SETMED2 permit 20

router bgp 64514
 neighbor 10.0.34.3 route-map SETMED1 out
 neighbor 10.0.24.2 route-map SETMED2 out
```
