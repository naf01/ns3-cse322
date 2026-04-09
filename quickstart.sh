#!/usr/bin/env bash
# Quick Start Guide: Phase 1 & Phase 2 Wormhole Detection

echo "========================================================================"
echo "Phase 1 & Phase 2: Advanced Wormhole Detection - Quick Start"
echo "========================================================================"
echo ""

cd /home/abtikas/Downloads/ns3/ns-3-dev

# Color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_step() {
    echo -e "${BLUE}→ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Step 1: Build Phase 1
print_step "Building Phase 1 comprehensive detector..."
./ns3 build scratch/phase1_comprehensive.cc > /dev/null 2>&1
if [ $? -eq 0 ]; then
    print_success "Phase 1 build successful"
else
    print_warning "Phase 1 build failed - check logs"
    exit 1
fi
echo ""

# Step 2: Build Phase 2
print_step "Building Phase 2 GMM detector..."
./ns3 build scratch/phase2_comprehensive.cc > /dev/null 2>&1
if [ $? -eq 0 ]; then
    print_success "Phase 2 build successful"
else
    print_warning "Phase 2 build failed - check logs"
    exit 1
fi
echo ""

# Step 3: Run Phase 1 test
print_step "Running Phase 1 test (Mesh topology, Hybrid mode, 20 nodes, 10 flows, 100pps)..."
./ns3 run "scratch/phase1_comprehensive --numNodes=20 --numFlows=10 --pps=100 --topology=2 --mode=2" > phase1_test.log 2>&1
if [ $? -eq 0 ]; then
    print_success "Phase 1 test completed"
    echo "  Output files:"
    echo "    - phase1_baseline.txt: Baseline metrics"
    echo "    - phase1_detection.txt: Detection results"
    echo "    - phase1_metrics.txt: Network performance"
    echo "    - phase1_summary.txt: Summary statistics"
else
    print_warning "Phase 1 test failed"
    cat phase1_test.log | tail -20
fi
echo ""

# Step 4: Run Phase 2 test
print_step "Running Phase 2 test (same configuration)..."
./ns3 run "scratch/phase2_comprehensive --numNodes=20 --numFlows=10 --pps=100 --topology=2 --mode=2" > phase2_test.log 2>&1
if [ $? -eq 0 ]; then
    print_success "Phase 2 test completed"
    echo "  Output files:"
    echo "    - phase2_baseline.txt: Baseline with components"
    echo "    - phase2_detection.txt: Detection probabilities"
    echo "    - phase2_gmm_updates.txt: GMM evolution"
    echo "    - phase2_summary.txt: Summary statistics"
else
    print_warning "Phase 2 test failed"
    cat phase2_test.log | tail -20
fi
echo ""

# Step 5: Display results
print_step "Phase 1 Results Summary:"
if [ -f "phase1_summary.txt" ]; then
    cat phase1_summary.txt
    echo ""
fi

print_step "Phase 2 Results Summary:"
if [ -f "phase2_summary.txt" ]; then
    cat phase2_summary.txt
    echo ""
fi

# Step 6: Generate graphs
print_step "Generating analysis graphs..."
python3 scratch/scripts/generate_graphs.py 1 > /dev/null 2>&1
python3 scratch/scripts/generate_graphs.py 2 > /dev/null 2>&1
if [ $? -eq 0 ]; then
    print_success "Graphs generated successfully"
    echo "  Generated files:"
    echo "    - phase1_score_distribution.png"
    echo "    - phase1_score_timeseries.png"
    echo "    - phase1_metrics_comparison.png"
    echo "    - phase2_component_separation.png"
    echo "    - phase2_gmm_evolution.png"
    echo "    - phase2_detection_performance.png"
else
    print_warning "Graph generation requires pandas and matplotlib"
    echo "  Install with: pip3 install pandas matplotlib"
fi
echo ""

# Next steps
echo "========================================================================"
echo "Next Steps:"
echo ""
print_step "Run individual tests with different configurations:"
echo "  ./ns3 run \"scratch/phase1_comprehensive --numNodes=100 --numFlows=50 --pps=500\""
echo "  ./ns3 run \"scratch/phase2_comprehensive --numNodes=100 --numFlows=50 --pps=500\""
echo ""
print_step "Test different topologies (0=P2P, 1=BUS, 2=MESH, 3=STAR, 4=RING):"
echo "  ./ns3 run \"scratch/phase1_comprehensive --topology=0\"  # P2P"
echo "  ./ns3 run \"scratch/phase1_comprehensive --topology=3\"  # Star"
echo ""
print_step "Test different network modes (0=WIRED, 1=WIRELESS, 2=HYBRID):"
echo "  ./ns3 run \"scratch/phase1_comprehensive --mode=0\"  # Wired only"
echo "  ./ns3 run \"scratch/phase1_comprehensive --mode=1\"  # Wireless only"
echo ""
print_step "Run comprehensive test suite (all configurations):"
echo "  chmod +x run_phase1_tests.sh"
echo "  ./run_phase1_tests.sh"
echo ""
print_step "View comprehensive documentation:"
echo "  cat PHASE1_PHASE2_README.md"
echo ""
echo "========================================================================"
print_success "Quick start complete!"
echo "========================================================================"
