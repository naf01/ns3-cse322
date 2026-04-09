#!/usr/bin/env python3

import os
import subprocess
import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import sys

# Configuration
TOPOLOGIES = {
    0: "P2P (Linear Chain)",
    1: "BUS (Shared Medium CSMA)",
    2: "MESH (Fully Connected)",
    3: "STAR (Hub-Spoke)",
    4: "RING (Circular)"
}

# Test configurations for C1 requirements
C1_VARIATIONS = {
    "nodes": [20, 40, 60],  # Reduced for quick testing (full: 20,40,60,80,100)
    "flows": [10, 20, 30],  # Reduced for quick testing (full: 10,20,30,40,50)
    "pps": [100, 200, 300],  # Reduced for quick testing (full: 100,200,300,400,500)
}

RESULTS_DIR = Path("./phase1_comprehensive_results")
PLOTS_DIR = RESULTS_DIR / "plots"
DATA_DIR = RESULTS_DIR / "data"

def setup_directories():
    """Create necessary directories"""
    RESULTS_DIR.mkdir(exist_ok=True)
    PLOTS_DIR.mkdir(exist_ok=True)
    DATA_DIR.mkdir(exist_ok=True)
    print(f"✓ Created directories: {RESULTS_DIR}")

def run_simulation(topology_id, num_nodes, num_flows, pps):
    """Run Phase 1 simulation"""
    cmd = [
        "./ns3", "run",
        f"scratch/phase1_comprehensive_v2 --numNodes={num_nodes} "
        f"--numFlows={num_flows} --pps={pps} --topology={topology_id} --mode=0"
    ]
    
    try:
        result = subprocess.run(" ".join(cmd), shell=True, capture_output=True, 
                              timeout=80, text=True)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False

def extract_metrics_from_summary(summary_file):
    """Extract metrics from phase1_summary.txt"""
    metrics = {}
    try:
        with open(summary_file, 'r') as f:
            content = f.read()
            
        # Parse metrics
        if "Mean Score:" in content:
            mean_score = float(content.split("Mean Score:")[1].split('\n')[0].strip())
            metrics['mean_score'] = mean_score
        
        if "Threshold" in content:
            threshold = float(content.split("Threshold (μ+3σ):")[1].split('\n')[0].strip())
            metrics['threshold'] = threshold
            
        if "Detection Rate:" in content:
            det_rate = float(content.split("Detection Rate:")[1].split('%')[0].strip())
            metrics['detection_rate'] = det_rate
            
        if "False Positive Rate:" in content:
            fp_rate = float(content.split("False Positive Rate:")[1].split('%')[0].strip())
            metrics['false_positive_rate'] = fp_rate
            
        if "Total Detection Samples:" in content:
            samples = int(content.split("Total Detection Samples:")[1].split('\n')[0].strip())
            metrics['total_samples'] = samples
            
    except Exception as e:
        print(f"  ⚠ Error extracting metrics: {e}")
    
    return metrics

def collect_topology_data(topology_id, topology_name):
    """Collect data for all parameter variations of a topology"""
    print(f"\n{'='*60}")
    print(f"TOPOLOGY: {topology_name} (ID={topology_id})")
    print(f"{'='*60}")
    
    topology_results = {
        "topology": topology_name,
        "results": []
    }
    
    for num_nodes in C1_VARIATIONS["nodes"]:
        for num_flows in C1_VARIATIONS["flows"]:
            for pps in C1_VARIATIONS["pps"]:
                print(f"  Testing: Nodes={num_nodes}, Flows={num_flows}, PPS={pps}...", end=" ")
                
                if run_simulation(topology_id, num_nodes, num_flows, pps):
                    metrics = extract_metrics_from_summary("phase1_summary.txt")
                    print(f"✓ Detection: {metrics.get('detection_rate', 0):.1f}%")
                    
                    result = {
                        "nodes": num_nodes,
                        "flows": num_flows,
                        "pps": pps,
                        **metrics
                    }
                    topology_results["results"].append(result)
                else:
                    print("✗ FAILED")
    
    return topology_results

def generate_detection_rate_plots(all_topology_data):
    """Generate detection rate comparison plots"""
    print("\n" + "="*60)
    print("GENERATING PLOTS")
    print("="*60)
    
    # Plot 1: Detection Rate vs Number of Nodes (all topologies)
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    fig.suptitle('Detection Rate Analysis Across Topologies', fontsize=16, fontweight='bold')
    
    for idx, (topo_id, topo_data) in enumerate(all_topology_data.items()):
        ax = axes[idx // 3, idx % 3]
        topology_name = topo_data["topology"]
        
        # Group by number of nodes
        nodes_list = sorted(set(r["nodes"] for r in topo_data["results"]))
        detection_rates = []
        
        for nodes in nodes_list:
            rates = [r["detection_rate"] for r in topo_data["results"] if r["nodes"] == nodes]
            if rates:
                detection_rates.append(np.mean(rates))
            else:
                detection_rates.append(0)
        
        ax.plot(nodes_list, detection_rates, marker='o', linewidth=2, markersize=8, color='#2E86AB')
        ax.fill_between(nodes_list, detection_rates, alpha=0.3, color='#2E86AB')
        ax.set_xlabel('Number of Nodes', fontweight='bold')
        ax.set_ylabel('Detection Rate (%)', fontweight='bold')
        ax.set_title(topology_name)
        ax.grid(True, alpha=0.3)
        ax.set_ylim([0, 105])
        
        # Add value labels
        for x, y in zip(nodes_list, detection_rates):
            ax.text(x, y + 2, f'{y:.1f}%', ha='center', va='bottom', fontsize=9)
    
    # Remove extra subplot
    fig.delaxes(axes[1, 2])
    
    plt.tight_layout()
    plot_file = PLOTS_DIR / "01_detection_rate_vs_nodes.png"
    plt.savefig(plot_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {plot_file}")
    plt.close()
    
    # Plot 2: False Positive Rate Comparison
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.suptitle('False Positive Rate Across Topologies', fontsize=14, fontweight='bold')
    
    topology_names = [topo_data["topology"] for topo_data in all_topology_data.values()]
    fp_rates = []
    
    for topo_data in all_topology_data.values():
        rates = [r["false_positive_rate"] for r in topo_data["results"]]
        fp_rates.append(np.mean(rates) if rates else 0)
    
    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A994E']
    bars = ax.bar(topology_names, fp_rates, color=colors, edgecolor='black', linewidth=1.5)
    
    ax.set_ylabel('False Positive Rate (%)', fontweight='bold', fontsize=11)
    ax.set_title('FP Rate Comparison Across All Topologies')
    ax.set_ylim([0, max(fp_rates) * 1.2 if fp_rates else 10])
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bar, rate in zip(bars, fp_rates):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{rate:.2f}%', ha='center', va='bottom', fontweight='bold')
    
    plt.xticks(rotation=15, ha='right')
    plt.tight_layout()
    plot_file = PLOTS_DIR / "02_false_positive_rate.png"
    plt.savefig(plot_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {plot_file}")
    plt.close()
    
    # Plot 3: Detection Rate vs PPS
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle('Detection Performance vs Packet Rate', fontsize=14, fontweight='bold')
    
    pps_list = sorted(set(r["pps"] for r in sum([td["results"] for td in all_topology_data.values()], [])))
    
    # Left: All topologies combined
    ax = axes[0]
    for topo_id, topo_data in all_topology_data.items():
        det_rates_by_pps = []
        for pps in pps_list:
            rates = [r["detection_rate"] for r in topo_data["results"] if r["pps"] == pps]
            det_rates_by_pps.append(np.mean(rates) if rates else 0)
        
        ax.plot(pps_list, det_rates_by_pps, marker='o', label=topo_data["topology"],
                linewidth=2, markersize=7)
    
    ax.set_xlabel('Packets Per Second', fontweight='bold')
    ax.set_ylabel('Detection Rate (%)', fontweight='bold')
    ax.legend(loc='best', fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 105])
    
    # Right: Average across all
    ax = axes[1]
    avg_det_rates = []
    for pps in pps_list:
        rates = []
        for topo_data in all_topology_data.values():
            rates.extend([r["detection_rate"] for r in topo_data["results"] if r["pps"] == pps])
        avg_det_rates.append(np.mean(rates) if rates else 0)
    
    ax.fill_between(pps_list, avg_det_rates, alpha=0.3, color='#2E86AB')
    ax.plot(pps_list, avg_det_rates, marker='s', color='#2E86AB', linewidth=2, markersize=8)
    ax.set_xlabel('Packets Per Second', fontweight='bold')
    ax.set_ylabel('Average Detection Rate (%)', fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 105])
    
    plt.tight_layout()
    plot_file = PLOTS_DIR / "03_detection_vs_pps.png"
    plt.savefig(plot_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {plot_file}")
    plt.close()
    
    # Plot 4: Summary Statistics Table
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.axis('off')
    
    table_data = []
    for topo_id, topo_data in all_topology_data.items():
        results = topo_data["results"]
        avg_det = np.mean([r["detection_rate"] for r in results])
        avg_fp = np.mean([r["false_positive_rate"] for r in results])
        min_det = np.min([r["detection_rate"] for r in results]) if results else 0
        max_det = np.max([r["detection_rate"] for r in results]) if results else 0
        
        table_data.append([
            topo_data["topology"],
            f"{avg_det:.1f}%",
            f"{min_det:.1f}% - {max_det:.1f}%",
            f"{avg_fp:.2f}%"
        ])
    
    table = ax.table(cellText=table_data,
                     colLabels=["Topology", "Avg Detection Rate", "Det Rate Range", "Avg FP Rate"],
                     cellLoc='center',
                     loc='center',
                     bbox=[0, 0, 1, 1])
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2.5)
    
    # Style header
    for i in range(4):
        table[(0, i)].set_facecolor('#2E86AB')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    # Alternate row colors
    for i in range(1, len(table_data) + 1):
        for j in range(4):
            if i % 2 == 0:
                table[(i, j)].set_facecolor('#F0F0F0')
            else:
                table[(i, j)].set_facecolor('#FFFFFF')
    
    plt.title('Detection Performance Summary', fontweight='bold', fontsize=14, pad=20)
    plot_file = PLOTS_DIR / "04_summary_table.png"
    plt.savefig(plot_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {plot_file}")
    plt.close()

def save_results_json(all_topology_data):
    """Save all results as JSON for report generation"""
    json_file = DATA_DIR / "results.json"
    with open(json_file, 'w') as f:
        # Convert to serializable format
        data = {}
        for topo_id, topo_data in all_topology_data.items():
            data[str(topo_id)] = {
                "topology": topo_data["topology"],
                "results": topo_data["results"]
            }
        json.dump(data, f, indent=2)
    print(f"✓ Saved results: {json_file}")
    return json_file

def main():
    print("\n" + "="*60)
    print("PHASE 1: COMPREHENSIVE WORMHOLE DETECTOR")
    print("Data Collection & Visualization")
    print("="*60)
    
    setup_directories()
    
    # Collect data for all topologies
    all_topology_data = {}
    for topo_id, topo_name in TOPOLOGIES.items():
        topo_data = collect_topology_data(topo_id, topo_name)
        all_topology_data[topo_id] = topo_data
    
    # Save results
    save_results_json(all_topology_data)
    
    # Generate plots
    generate_detection_rate_plots(all_topology_data)
    
    print("\n" + "="*60)
    print("✓ Data collection and plot generation complete!")
    print(f"✓ Results saved to: {RESULTS_DIR}")
    print(f"✓ Plots saved to: {PLOTS_DIR}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
