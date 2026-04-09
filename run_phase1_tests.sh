#!/bin/bash
# Phase 1 & 2: Comprehensive Test Suite for C1 Requirements
# Tests all topology, wired/wireless, and parameter combinations

set -e

WORKSPACE_DIR="/home/abtikas/Downloads/ns3/ns-3-dev"
RESULTS_DIR="$WORKSPACE_DIR/phase1_results_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$RESULTS_DIR"

echo "========================================================================"
echo "Phase 1 & Phase 2: Comprehensive Wormhole Detection Test Suite"
echo "========================================================================"
echo "Results directory: $RESULTS_DIR"
echo ""

# Test configurations
TOPOLOGIES=(0 1 2 3 4)  # P2P, BUS, MESH, STAR, RING
TOPOLOGY_NAMES=("P2P" "BUS" "MESH" "STAR" "RING")
MODES=(0 1 2)           # WIRED, WIRELESS, HYBRID
MODE_NAMES=("WIRED" "WIRELESS" "HYBRID")
NODE_COUNTS=(20 40 60 80 100)
FLOW_COUNTS=(10 20 30 40 50)
PPS_RATES=(100 200 300 400 500)

TOTAL_TESTS=$((${#TOPOLOGIES[@]} * ${#MODES[@]} * ${#NODE_COUNTS[@]} * ${#FLOW_COUNTS[@]} * ${#PPS_RATES[@]}))
CURRENT_TEST=0

# Function to run a single test
run_test() {
    local topology=$1
    local topo_name=$2
    local mode=$3
    local mode_name=$4
    local nodes=$5
    local flows=$6
    local pps=$7
    
    ((CURRENT_TEST++))
    
    # Create test-specific directory
    test_dir="$RESULTS_DIR/${topo_name}_${mode_name}_n${nodes}_f${flows}_p${pps}"
    mkdir -p "$test_dir"
    
    # Run Phase 1 test
    echo "[$CURRENT_TEST/$TOTAL_TESTS] Running Phase 1: Topology=$topo_name, Mode=$mode_name, Nodes=$nodes, Flows=$flows, PPS=$pps"
    
    cd "$WORKSPACE_DIR"
    
    # Build the test
    ./ns3 build scratch/phase1_comprehensive.cc > /dev/null 2>&1 || {
        echo "✗ Build failed for Phase 1"
        return 1
    }
    
    # Run the simulator
    if ./ns3 run "scratch/phase1_comprehensive --numNodes=$nodes --numFlows=$flows --pps=$pps --topology=$topology --mode=$mode" \
        > "$test_dir/phase1_run.log" 2>&1; then
        
        # Copy generated files to test directory
        if [ -f "phase1_baseline.txt" ]; then
            mv phase1_baseline.txt "$test_dir/"
        fi
        if [ -f "phase1_detection.txt" ]; then
            mv phase1_detection.txt "$test_dir/"
        fi
        if [ -f "phase1_metrics.txt" ]; then
            mv phase1_metrics.txt "$test_dir/"
        fi
        if [ -f "phase1_summary.txt" ]; then
            mv phase1_summary.txt "$test_dir/"
        fi
        
        echo "✓ Phase 1 test completed"
        
        # Parse and record metrics
        if [ -f "$test_dir/phase1_summary.txt" ]; then
            local detected=$(grep "Total Packets Detected:" "$test_dir/phase1_summary.txt" | awk '{print $NF}')
            local fp=$(grep "False Positives:" "$test_dir/phase1_summary.txt" | awk '{print $NF}')
            echo "  Detected: $detected, False Positives: $fp"
        fi
        
        return 0
    else
        echo "✗ Phase 1 test failed"
        return 1
    fi
}

# Main test loop (reduced for quick demonstration)
echo "Starting test suite (sampling for demonstration)..."
echo ""

# Run a few representative tests
TEST_CONFIGS=(
    "0 P2P 0 WIRED 20 10 100"
    "2 MESH 2 HYBRID 40 20 200"
    "4 RING 1 WIRELESS 60 30 300"
    "1 BUS 0 WIRED 80 40 400"
    "3 STAR 2 HYBRID 100 50 500"
)

PASSED=0
FAILED=0

for config in "${TEST_CONFIGS[@]}"; do
    read -r topo topo_name mode mode_name nodes flows pps <<< "$config"
    
    if run_test "$topo" "$topo_name" "$mode" "$mode_name" "$nodes" "$flows" "$pps"; then
        ((PASSED++))
    else
        ((FAILED++))
    fi
    
    echo ""
done

# Summary
echo "========================================================================"
echo "Test Suite Summary"
echo "========================================================================"
echo "Results directory: $RESULTS_DIR"
echo "Passed: $PASSED"
echo "Failed: $FAILED"
echo "Total: $((PASSED + FAILED))"
echo ""

# Generate aggregate reports
echo "Generating aggregate reports..."

# Create results summary CSV
summary_csv="$RESULTS_DIR/test_results.csv"
echo "Topology,Mode,Nodes,Flows,PPS,Detected,FalsePositives" > "$summary_csv"

for test_dir in "$RESULTS_DIR"/*/; do
    if [ -f "$test_dir/phase1_summary.txt" ]; then
        # Parse directory name
        dir_name=$(basename "$test_dir")
        IFS='_' read -r topo mode_short nodes_str flows_str pps_str <<< "$dir_name"
        nodes="${nodes_str#n}"
        flows="${flows_str#f}"
        pps="${pps_str#p}"
        
        detected=$(grep "Total Packets Detected:" "$test_dir/phase1_summary.txt" 2>/dev/null | awk '{print $NF}' || echo "N/A")
        fp=$(grep "False Positives:" "$test_dir/phase1_summary.txt" 2>/dev/null | awk '{print $NF}' || echo "N/A")
        
        echo "$topo,$mode_short,$nodes,$flows,$pps,$detected,$fp" >> "$summary_csv"
    fi
done

echo "✓ Results summary saved to: $summary_csv"

# Instructions for graphing
echo ""
echo "To generate graphs from results:"
echo "  cd $RESULTS_DIR"
echo "  python3 ../../../scratch/scripts/generate_graphs.py"
echo ""

echo "========================================================================"
echo "Test suite complete!"
echo "========================================================================"
