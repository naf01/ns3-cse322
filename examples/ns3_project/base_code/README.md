# Wormhole Attack and Detection Simulation - NS-3 Base Code

## Overview

This project contains network simulations using NS-3 to understand and study **wormhole attacks** in wireless ad hoc networks. The simulations focus on:

- **Task A**: Network communication performance evaluation under different conditions (high-rate WiFi and low-rate LR-WPAN)
- **Task B**: Wormhole attack injection and detection mechanisms

---

## Project Structure

```
base_code/
├── task_a_high_rate/
│   └── taska-highrate.cc           # High-rate WiFi network performance test
├── task_a_low_rate/
│   └── example-ping-lr-wpan-mesh-under.cc  # Low-rate LR-WPAN network test
├── task_b_wormhole_detection/
│   ├── wormhole.cc                 # Wormhole attack detection scenario
│   ├── newWormhole.cc              # Enhanced wormhole attack simulation
│   ├── myapp.h                     # Custom application for packet transmission
│   └── [other helper files]        # Supporting utilities
└── README.md                       # This file
```

---

## Detailed Code Descriptions

### Task A: Network Performance Evaluation

#### 1. **taska-highrate.cc** - High-Rate WiFi Network Test

**Purpose**: Evaluates network performance in a high-speed WiFi environment with multiple data flows.

**Network Topology**:
```
Wifi 10.1.3.0                    Wifi 10.1.2.0
        AP                              AP
  *  *  *  *                      *  *  *  *
  |  |  |  |    10.1.1.0          |  |  |  |
 n5 n6 n7 n0 ----P2P---- n1  n2  n3  n4
         STA              STA
```

**Key Configuration Parameters**:
- **Number of flows**: 25 TCP flows
- **Number of WiFi nodes**: 50 nodes (25 per AP)
- **Packet rate**: 100 packets/second
- **Payload size**: 1024 bytes
- **Data rate**: 800 Kbps (calculated from packet rate × payload × 8)
- **TCP variant**: TcpNewReno (configurable)
- **Physical layer**: HtMcs7 (802.11n High Throughput mode)
- **Simulation time**: 10 seconds (configurable)
- **Node speed**: 5 m/s (constant velocity mobility)
- **Rate manager**: IdealWifiManager (supports HT rates)

**Network Setup**:
1. Creates a P2P link connecting two APs (n0 and n1)
2. Each AP serves as gateway for 50 WiFi STA nodes
3. Nodes move with constant velocity in grid pattern
4. TCP flows established from right WiFi nodes to left WiFi nodes

**Application Configuration**:
- **OnOff Application**: Generates TCP traffic continuously
- **PacketSink Application**: Receives packets on listening nodes
- Error model added with 0.00001 error rate

**Performance Metrics Collected**:
1. **Sent Packets**: Total packets transmitted
2. **Received Packets**: Total packets successfully delivered
3. **Lost Packets**: Packets that failed to reach destination
4. **Packet Delivery Ratio**: (RxPackets / TxPackets) × 100%
5. **Packet Loss Ratio**: (LostPackets / TxPackets) × 100%
6. **Delay**: Time taken for packet to reach destination (in nanoseconds)
7. **Jitter**: Variation in delay
8. **Throughput**: (RxBytes × 8) / (timeLastRxPacket - timeFirstTxPacket) in Kbps
9. **Average Throughput**: Mean throughput across all flows

**Output Files**:
- Flow monitor XML: `wormhole.xml`
- Performance data files:
  - `task_a_flow_throughput.txt`: Number of flows vs average throughput
  - `task_a_flow_eed.txt`: Number of flows vs end-to-end delay
  - `task_a_flow_pacdelratio.txt`: Number of flows vs packet delivery ratio
  - `task_a_flow_pacdrpratio.txt`: Number of flows vs packet drop ratio

**Sample Output**:
```
----Flow ID:3
Src Addr 10.1.3.4 Dst Addr 10.1.2.4
Sent Packets=33
Received Packets =16
Lost Packets =17
Packet delivery ratio =48%
Packet loss ratio =51%
Delay =+1.26897e+10ns
Jitter =+1.60042e+09ns
Throughput =62.0497Kbps

--------Total Results of the simulation----------
Total sent packets  =555
Total Received Packets =242
Total Lost Packets =313
Packet Loss ratio =56%
Packet delivery ratio =43%
Average Throughput =51.8Kbps
```

---

#### 2. **example-ping-lr-wpan-mesh-under.cc** - Low-Rate LR-WPAN Mesh Network Test

**Purpose**: Evaluates network performance using IEEE 802.15.4 LR-WPAN (Low-Rate Wireless Personal Area Network) technology, simulating IoT and sensor networks.

**Network Technology**:
- **PHY/MAC Standard**: IEEE 802.15.4 (LR-WPAN)
- **Network Layer**: IPv6 with 6LoWPAN header compression
- **Mesh Routing**: "Mesh Under" routing (operates at MAC layer)
- **Coverage Range**: Configurable (default: 50m × 5 = 250m)

**Network Topology**:
```
Similar to Task A, but using LR-WPAN instead of WiFi
- Left network: nodes connected to Channel 0
- Right network: nodes connected to Channel 1
- P2P link connects the two networks at PAN coordinators
```

**Key Configuration Parameters**:
- **Number of flows**: 5 TCP flows
- **Number of LR-WPAN nodes per network**: 10 nodes
- **Payload size**: 4096 bytes
- **Packet rate**: 100 packets/second
- **Data rate**: 3200 Kbps (calculated)
- **Transmission coverage area**: 5 units (adjustable via `txArea` parameter)
- **Maximum coverage range**: 50 meters (adjustable via `MaxCoverageRange`)
- **Simulation time**: 10 seconds (configurable)
- **Propagation model**: Range Propagation Loss Model
- **IPv6 addressing**:
  - Left network: 2001:cafe::/64
  - Right network: 2001:f00d::/64
  - P2P link: 2001:baab::/64

**Network Features**:
1. **PAN (Personal Area Network) Association**: Each network forms a separate PAN
2. **6LoWPAN Header Compression**: Reduces IPv6 header overhead (from 40 bytes to ~2 bytes)
3. **Mesh Under Routing**: Routes packets at MAC layer with mesh radius of 10 hops
4. **Forwarding Configuration**: PAN coordinators forward packets between networks

**Application Configuration**:
- **OnOff Application**: Generates TCP traffic
- **PacketSink Application**: Receives traffic
- IPv6-based communication

**Performance Metrics** (Same as Task A):
- Packet delivery ratio
- Packet loss ratio
- End-to-end delay
- Jitter
- Throughput (in Kbps)
- Average throughput across flows

**Output Files**:
- Flow monitor XML: `lowrate.xml`
- Performance data files:
  - `task_a_txarea_throughput.txt`: Coverage area vs throughput
  - `task_a_txarea_eed.txt`: Coverage area vs end-to-end delay
  - `task_a_txarea_pacdelratio.txt`: Coverage area vs packet delivery ratio
  - `task_a_txarea_pacdrpratio.txt`: Coverage area vs packet drop ratio

**Sample Output**:
```
----Flow ID:4
Sent Packets=1
Received Packets =1
Lost Packets =0
Packet delivery ratio =100%
Packet loss ratio =0%
Delay =+1.4616e+08ns
Jitter =+0ns
Throughput =4.06233Kbps

--------Total Results of the simulation----------
Total sent packets  =6
Total Received Packets =1
Total Lost Packets =5
Packet Loss ratio =83%
Packet delivery ratio =16%
Average Throughput =0.677055Kbps
```

---

### Task B: Wormhole Attack and Detection

#### 1. **wormhole.cc** - Wormhole Attack Detection Scenario

**Purpose**: Simulates a wormhole attack in an ad hoc network and demonstrates detection/impact analysis.

**What is a Wormhole Attack?**
A wormhole attack is a severe security threat in ad hoc networks where two malicious nodes create a "virtual tunnel" (wormhole) that allows them to:
- Relay packets between distant parts of the network
- Manipulate routing protocols (especially AODV)
- Appear closer to other nodes than they actually are
- Intercept and redirect traffic for eavesdropping or disruption

**Network Topology**:
```
10 nodes total:
- 8 legitimate nodes (n0, n3, n4, n5, n6, n7, n8, n9)
- 2 malicious nodes (n1, n2) performing wormhole attack

Physical layout:
    n0(100,0)    n3(550,0)
    n1(200,0)    n4(200,10)
    n2(450,0)    n5(450,10)
    
    Animation positions:
    n0: (0, 500)
    n1: (200, 500)  ← Malicious nodes create tunnel
    n2: (400, 500)  ← between far apart regions
    n3: (600, 500)
    n4: (200, 600)
    n5: (400, 600)
```

**Routing Protocol**: AODV (Ad hoc On-Demand Distance Vector)
- **Standard AODV**: Installed on legitimate nodes
- **Modified AODV with Wormhole Attack**: Installed on malicious nodes
  - `EnableWrmAttack = true`: Activates wormhole attack behavior
  - `FirstEndWifiWormTunnel`: Entry point of wormhole tunnel (10.0.1.1)
  - `SecondEndWifiWormTunnel`: Exit point of wormhole tunnel (10.0.1.2)

**Attack Mechanism**:
1. Malicious nodes (n1, n2) intercept RREQ (Route Request) packets
2. They suppress intermediate replies and forward to each other via wormhole
3. They replay packets with low hop count to appear as shortest path
4. Legitimate nodes trust the malicious route
5. Attacker nodes can intercept, drop, or modify traffic

**Network Configuration**:
- **WiFi Standard**: 802.11b
- **PHY Rate**: DSSS 1 Mbps (low rate for stability)
- **Channel Model**: Two-Ray Ground Propagation Loss
- **Device Range**: ~250 meters

**Application**:
- **UDP application** from n0 to n3:
  - Packet size: 1040 bytes
  - Rate: 250 Kbps
  - Number of packets: 5
  - Duration: 60 seconds (40-100s simulation window)

**Flow Monitoring**:
- Captures all flows and outputs metrics for path n0 → n3
- Analyzes throughput, delay, and packet loss

**Output Files**:
- Flow monitor: `lab-4.flowmon`
- Animation: `wormhole.xml`
- Routing tables: `wormhole.routes` (at 45 seconds)
- Packet traces (on stdout):
  - Format: `[SimulationTime] [PacketSize]`
  - Shows when packets arrive at destination

**Key Observations**:
- Without wormhole detection, packets follow the manipulated low-hop route through malicious nodes
- Attacker can selectively drop packets or modify content
- May see reduced throughput or delays due to attack

**Sample Output**:
```
Flow 11 (10.0.1.1 -> 10.0.1.4)
Tx Bytes:   5340
Rx Bytes:   0
Throughput: -0 Mbps
```
(In this case, attacker is blocking all traffic from source to destination)

---

#### 2. **newWormhole.cc** - Enhanced Wormhole Attack Simulation

**Purpose**: An improved version of wormhole attack simulation with enhanced features and logging.

**Enhancements over wormhole.cc**:

1. **Improved Mobility Model**:
   - Random Waypoint Mobility instead of fixed positions
   - Nodes move in area: X: 0-300m, Y: 0-1500m
   - Node speed: 20 m/s
   - Provides more realistic network conditions

2. **Better Logging**:
   - Output to file: `TwormholeDesc.txt`
   - Categorizes flows as "Wormtunnel" (affected by attack) vs "Not wormtunnel"
   - Detailed per-flow statistics

3. **TCP Communication**:
   - Uses TCP instead of UDP (unlike wormhole.cc)
   - More reliable but also more vulnerable to wormhole manipulation

**Network Configuration**:
- **Number of nodes**: 5 nodes
  - Legitimate nodes: n0, n3, n4
  - Malicious nodes: n1, n2
- **WiFi Standard**: 802.11b
- **PHY Rate**: DSSS 11 Mbps
- **Data Rate**: 2048 bps
- **Packet Size**: 64 bytes
- **Transmission Power**: 33 dBm (250m range)

**Attack Configuration**:
```cpp
malicious_aodv.Set("EnableWrmAttack", BooleanValue(true));
malicious_aodv.Set("FirstEndWifiWormTunnel", Ipv4AddressValue("10.0.1.1"));
malicious_aodv.Set("SecondEndWifiWormTunnel", Ipv4AddressValue("10.0.1.2"));
```

**Application**:
- **TCP from n0 to n3**:
  - Packet size: 1040 bytes
  - Rate: 250 Kbps
  - Sends 5 packets
  - Runs from 40-100 seconds

**Output Format** (TwormholeDesc.txt):
```
Wormtunnel: Source: 10.0.1.1 --> Destination 10.0.1.4
  Flow 1 (10.0.1.1 -> 10.0.1.4)
  Tx Bytes:   5120
  Rx Bytes:   2560
  Throughput: 0.25 Mbps
  Delay:      +2.3456e+10ns

Not wormtunnel: Source: 10.0.1.5 --> Destination 10.0.1.6
  Flow 2 (10.0.1.5 -> 10.0.1.6)
  Tx Bytes:   ...
```

**Key Metrics Output**:
- Shows separate statistics for flows passing through wormhole tunnel vs normal flows
- Allows comparison of attack impact on different routes
- Demonstrates how wormhole degrades certain paths while leaving others unaffected

**Sample Output** (from stdout):
```
40.0087 536      # Simulation time 40.0087s, packet size 536 bytes received
40.0106 504      # Simulation time 40.0106s, packet size 504 bytes received
40.034  536
40.0358 504
...
```

---

## Understanding Output Metrics

### 1. **Packet Delivery Ratio (PDR)**
```
PDR = (ReceivedPackets / SentPackets) × 100%
```
- **Interpretation**: Higher is better
- **Normal range**: 95-100% for wired, 80-95% for wireless
- **With attack**: May drop to 0-50% on affected paths

### 2. **Packet Loss Ratio**
```
Loss Ratio = (LostPackets / SentPackets) × 100%
           = 100% - PDR
```
- **Interpretation**: Lower is better
- **With attack**: May increase to 50-100%

### 3. **End-to-End Delay**
```
Delay = timeLastRxPacket - timeFirstTxPacket
```
- **Units**: Nanoseconds (convert to seconds by ÷ 1e9)
- **Interpretation**: Lower is better, typically <100ms for LAN
- **With attack**: May increase due to manipulation of routing

### 4. **Jitter**
```
Jitter = variation in delay between successive packets
```
- **Units**: Nanoseconds
- **Interpretation**: Lower is better (more consistent delay)
- **Indicates**: Network stability and congestion

### 5. **Throughput**
```
Throughput = (ReceivedBytes × 8) / (endTime - startTime)
Unit conversion: bytes → bits (/÷8), then to Kbps (÷1024 twice)
```
- **Units**: Kbps or Mbps
- **Interpretation**: Higher is better
- **Task A typical**: 50-70 Kbps per flow
- **Task B with attack**: 0 Kbps (complete blockage) or reduced

### 6. **Average Throughput**
```
Average = Sum of all flow throughputs / Number of flows
```
- **Indicates**: Overall network efficiency

---

## Running the Simulations

### Build

```bash
cd /home/abtikas/Downloads/ns3/ns-3-dev
./ns3 build
```

### Run Task A - High Rate

```bash
./build/scratch/ns3.45-taska-highrate-default --simulationTime=3
```

**Command-line options**:
```
--nFlows=25              # Number of TCP flows
--nWifi=50              # Number of WiFi nodes
--payloadSize=1024      # Packet payload in bytes
--dataRate=4Mbps        # Application layer data rate
--phyRate=HtMcs7        # Physical layer rate
--simulationTime=10     # Simulation duration in seconds
```

### Run Task A - Low Rate

```bash
./build/scratch/ns3.45-example-ping-lr-wpan-mesh-under-default --simulationTime=3
```

### Run Task B - Wormhole Detection

```bash
./build/scratch/ns3.45-wormhole-default
```

### Run Task B - Enhanced Wormhole

```bash
./build/scratch/ns3.45-newWormhole-default
```

---

## Analysis and Interpretation

### Task A Performance Analysis

**High-Rate WiFi (taska-highrate.cc)**:
- Multiple flows sharing medium
- Expected packet delivery: 40-50%
- Average throughput per flow: 50-70 Kbps
- Indicates: WiFi congestion with 50 nodes and 25 flows

**Low-Rate LR-WPAN (example-ping-lr-wpan-mesh-under.cc)**:
- Only 5 flows on IoT network
- Expected packet delivery: Lower than high-rate (10-20%)
- Very low throughput: <1 Kbps average
- Indicates: Very limited capacity of LR-WPAN

### Task B - Wormhole Attack Impact

**Without Detection**:
- Malicious nodes intercept all traffic
- Affected flows may show 0% delivery (packets dropped at malicious nodes)
- Unaffected flows proceed normally
- Attack is **silent** - legitimate nodes don't detect it

**Possible Detection Methods**:
1. **Neighbor Discovery**: Check if neighboring nodes could logically reach each other
2. **Hop Count Analysis**: Sudden decrease in hop count to specific destinations
3. **Round Trip Time (RTT)**: Inconsistent RTT for neighbors claims
4. **Geographic Verification**: Use GPS to verify claimed node positions
5. **Route Diversity**: Use multiple routes and compare results

---

## Key Learning Points

1. **Network Performance Metrics**: Understanding PDR, delay, jitter, and throughput helps evaluate network quality

2. **WiFi vs LR-WPAN**: 
   - WiFi: Higher speed, lower range, more congestion
   - LR-WPAN: Lower speed, better range, suitable for IoT

3. **Wormhole Attacks**: 
   - Extremely dangerous as they're **invisible** to routing protocols
   - AODV is vulnerable because it trusts hop count
   - Require **cryptographic** or **geographic** defenses

4. **Simulation Importance**: NS-3 allows testing attack scenarios safely without affecting real networks

---

## Compilation Notes

The code required fixes to compile with current NS-3:
- Removed deprecated `tcp-westwood.h` include
- Changed `AssociateToPan()` → `CreateAssociatedPan()` (API change)
- Changed `IsRunning()` → `IsPending()` (EventId method update)
- Changed AODV rate manager to `IdealWifiManager` (to support HT rates)

---

## References

- **NS-3 Documentation**: https://www.nsnam.org/
- **IEEE 802.11**: WiFi standard
- **IEEE 802.15.4**: LR-WPAN standard
- **AODV Routing**: RFC 3561
- **Wormhole Attacks**: "Wormhole Attacks in Wireless Ad Hoc Networks" by Yih-Chun Hu et al.

---

## Author Notes

This base code serves as a foundation for understanding:
- Network simulation in NS-3
- Wireless protocol behavior
- Security vulnerabilities in ad hoc networks
- Performance evaluation methodologies

The code can be extended for research by:
- Implementing detection mechanisms
- Testing different routing protocols
- Varying network parameters
- Analyzing attack mitigation strategies
