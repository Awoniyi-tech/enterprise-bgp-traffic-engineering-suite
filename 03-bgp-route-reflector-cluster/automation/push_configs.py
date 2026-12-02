import telnetlib
import time
import requests
import sys

GNS3_URL = "http://127.0.0.1:3088/v2"
PROJECT_NAME = "HCIP_BGP_Lab3"

def get_project_id():
    r = requests.get(f"{GNS3_URL}/projects")
    r.raise_for_status()
    for p in r.json():
        if p['name'] == PROJECT_NAME:
            return p['project_id']
    return None

def get_nodes(project_id):
    r = requests.get(f"{GNS3_URL}/projects/{project_id}/nodes")
    r.raise_for_status()
    return r.json()

def configure_node(node_name, console_host, console_port, commands):
    print(f"Configuring {node_name} on {console_host}:{console_port}...")
    try:
        tn = telnetlib.Telnet(console_host, console_port, timeout=10)
        tn.write(b"\r\n")
        time.sleep(2)
        
        tn.write(b"enable\r\n")
        time.sleep(1)
        tn.write(b"configure terminal\r\n")
        time.sleep(1)
        
        for cmd in commands:
            tn.write(cmd.encode('ascii') + b"\r\n")
            time.sleep(0.5)
            
        tn.write(b"end\r\n")
        time.sleep(1)
        tn.write(b"write memory\r\n")
        time.sleep(2)
        
        tn.close()
        print(f"Finished configuring {node_name}.")
    except Exception as e:
        print(f"Failed to configure {node_name}: {e}")

configs = {
    "R1": [
        "hostname R1",
        "interface Loopback0",
        "ip address 10.0.1.1 255.255.255.255",
        "exit",
        "interface Loopback1",
        "ip address 10.1.1.1 255.255.255.0",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.12.1 255.255.255.0",
        "no shutdown",
        "exit",
        "router ospf 1",
        "router-id 10.0.1.1",
        "network 10.0.1.1 0.0.0.0 area 0",
        "network 10.0.12.1 0.0.0.0 area 0",
        "exit",
        "router bgp 64511",
        "bgp router-id 10.0.1.1",
        "neighbor 10.0.12.2 remote-as 64511",
        "network 10.1.1.0 mask 255.255.255.0",
        "exit"
    ],
    "R2": [
        "hostname R2",
        "interface Loopback0",
        "ip address 10.0.2.2 255.255.255.255",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.12.2 255.255.255.0",
        "no shutdown",
        "exit",
        "interface Ethernet0/1",
        "ip address 10.0.23.2 255.255.255.0",
        "no shutdown",
        "exit",
        "interface Ethernet0/2",
        "ip address 10.0.24.2 255.255.255.0",
        "no shutdown",
        "exit",
        "router ospf 1",
        "router-id 10.0.2.2",
        "network 10.0.2.2 0.0.0.0 area 0",
        "network 10.0.12.2 0.0.0.0 area 0",
        "network 10.0.23.2 0.0.0.0 area 0",
        "network 10.0.24.2 0.0.0.0 area 0",
        "exit",
        "router bgp 64511",
        "bgp router-id 10.0.2.2",
        "neighbor 10.0.12.1 remote-as 64511",
        "neighbor 10.0.12.1 route-reflector-client",
        "neighbor 10.0.23.3 remote-as 64511",
        "neighbor 10.0.24.4 remote-as 64511",
        "exit"
    ],
    "R3": [
        "hostname R3",
        "interface Loopback0",
        "ip address 10.0.3.3 255.255.255.255",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.23.3 255.255.255.0",
        "no shutdown",
        "exit",
        "interface Ethernet0/1",
        "ip address 10.0.34.3 255.255.255.0",
        "no shutdown",
        "exit",
        "router ospf 1",
        "router-id 10.0.3.3",
        "network 10.0.3.3 0.0.0.0 area 0",
        "network 10.0.23.3 0.0.0.0 area 0",
        "network 10.0.34.3 0.0.0.0 area 0",
        "exit",
        "router bgp 64511",
        "bgp router-id 10.0.3.3",
        "neighbor 10.0.23.2 remote-as 64511",
        "neighbor 10.0.23.2 route-reflector-client",
        "neighbor 10.0.34.4 remote-as 64511",
        "exit"
    ],
    "R4": [
        "hostname R4",
        "interface Loopback0",
        "ip address 10.0.4.4 255.255.255.255",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.34.4 255.255.255.0",
        "no shutdown",
        "exit",
        "interface Ethernet0/1",
        "ip address 10.0.24.4 255.255.255.0",
        "no shutdown",
        "exit",
        "router ospf 1",
        "router-id 10.0.4.4",
        "network 10.0.4.4 0.0.0.0 area 0",
        "network 10.0.34.4 0.0.0.0 area 0",
        "network 10.0.24.4 0.0.0.0 area 0",
        "exit",
        "router bgp 64511",
        "bgp router-id 10.0.4.4",
        "neighbor 10.0.24.2 remote-as 64511",
        "neighbor 10.0.34.3 remote-as 64511",
        "neighbor 10.0.34.3 route-reflector-client",
        "exit"
    ]
}

def main():
    print("Waiting 60 seconds for nodes to finish booting...")
    time.sleep(60)
    
    project_id = get_project_id()
    if not project_id:
        print("Project not found.")
        sys.exit(1)
        
    nodes = get_nodes(project_id)
    for node in nodes:
        name = node['name']
        if name in configs:
            console = node.get('console')
            console_host = node.get('console_host', '127.0.0.1')
            if console:
                configure_node(name, console_host, console, configs[name])

if __name__ == "__main__":
    main()
