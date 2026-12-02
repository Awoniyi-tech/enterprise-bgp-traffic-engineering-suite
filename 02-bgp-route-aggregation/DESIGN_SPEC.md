# LAB 2: BGP Route Summarization (Cisco IOS Version)

## Objectives
Upon completion of this task, you will be able to:
- Implement automatic summarization for routes imported.
- Implement manual route summarization using the `aggregate-address` command.
- Use the `as-set` parameter for manual route summarization to prevent routing loops.

## Networking Topology
The topology consists of 3 routers in different ASes:
- **AS 64511**: R1
- **AS 64512**: R2
- **AS 64513**: R3
- EBGP sessions are established between R1-R2 and R2-R3 using their directly connected interfaces.
- R1 has multiple loopback interfaces simulating the `172.16.x.x` network.
- R3 has multiple loopback interfaces simulating the `172.17.x.x` network.

### IP Address Plan
- **R1**: Ethernet0/0 (`10.0.12.1/24`), Loopback0 (`10.0.1.1/32`), Loopback1 (`172.16.1.1/24`), Loopback2 (`172.16.2.1/24`)
- **R2**: Ethernet0/0 (`10.0.12.2/24`), Ethernet0/1 (`10.0.23.2/24`), Loopback0 (`10.0.2.2/32`)
- **R3**: Ethernet0/0 (`10.0.23.3/24`), Loopback0 (`10.0.3.3/32`), Loopback1 (`172.17.1.1/24`), Loopback2 (`172.17.2.1/24`)

## Configuration Procedure

### Step 1: Basic IP Configuration
Configure IP addresses on all routers.
```ios
! Example for R1
interface Loopback1
 ip address 172.16.1.1 255.255.255.0
interface Loopback2
 ip address 172.16.2.1 255.255.255.0
interface Ethernet0/0
 ip address 10.0.12.1 255.255.255.0
 no shut
```

### Step 2: Configure Automatic BGP Route Summarization
Enable BGP on R1 and advertise its routes using automatic summarization.
*Note: In Cisco IOS, `auto-summary` only summarizes locally injected routes to classful boundaries when redistributing. To achieve prefix-specific summarization similar to Huawei's `summary automatic`, we use the `aggregate-address summary-only` command.*

```ios
! On R1
router bgp 64511
 bgp router-id 10.0.1.1
 neighbor 10.0.12.2 remote-as 64512
 network 172.16.1.0 mask 255.255.255.0
 network 172.16.2.0 mask 255.255.255.0
 aggregate-address 172.16.0.0 255.255.0.0 summary-only
```

### Step 3: Configure Manual BGP Route Summarization with AS-SET
Configure R3 to advertise its loopback routes, and configure R2 to manually summarize these routes.

```ios
! On R3
router bgp 64513
 bgp router-id 10.0.3.3
 neighbor 10.0.23.2 remote-as 64512
 network 172.17.1.0 mask 255.255.255.0
 network 172.17.2.0 mask 255.255.255.0

! On R2
router bgp 64512
 bgp router-id 10.0.2.2
 neighbor 10.0.12.1 remote-as 64511
 neighbor 10.0.23.3 remote-as 64513
 aggregate-address 172.17.0.0 255.255.252.0 summary-only as-set
```
*Note: The `as-set` keyword preserves the AS_PATH information in the summary route, which is crucial for preventing routing loops across different autonomous systems.*

### Step 4: Verification
Verify that summarization occurs correctly and the AS-path attribute is retained.
```ios
! On R2
R2# show ip bgp
! You should see `172.16.0.0/16` and `172.17.0.0/22` (the summary routes).

! On R3
R3# show ip bgp
! R3 will not learn the `172.17.0.0/22` route because the AS-SET includes its own AS 64513, preventing a loop.
```
