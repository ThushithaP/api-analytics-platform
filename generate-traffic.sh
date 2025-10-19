# API Analytics Platform - Traffic Generator
# Generates test traffic to the API Gateway

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
REQUESTS=${1:-100}
GATEWAY_PORT=${2:-7070}
GATEWAY_HOST=${3:-localhost}

echo ""
echo "=========================================="
echo "  API Analytics - Traffic Generator"
echo "=========================================="
echo ""

# Check if gateway is accessible
if ! curl -s -f -o /dev/null "http://${GATEWAY_HOST}:${GATEWAY_PORT}/actuator/health"; then
    echo -e "${YELLOW}⚠ Warning: Gateway health check failed${NC}"
    echo "  Gateway might not be ready yet..."
    echo "  Continuing anyway..."
    echo ""
fi

echo -e "${BLUE}Configuration:${NC}"
echo "  Requests:     $REQUESTS"
echo "  Gateway:      http://${GATEWAY_HOST}:${GATEWAY_PORT}"
echo "  Endpoint:     /api/demo/"
echo ""

# Progress counter
progress=0

echo -e "${GREEN}Generating traffic...${NC}"
echo ""

# Generate traffic
for i in $(seq 1 $REQUESTS); do
    # Send request in background
    curl -s -o /dev/null "http://${GATEWAY_HOST}:${GATEWAY_PORT}/api/demo/" &
    
    # Update progress every 10 requests
    if [ $((i % 10)) -eq 0 ]; then
        progress=$((i * 100 / REQUESTS))
        echo -ne "  Progress: $i/$REQUESTS requests (${progress}%)...\r"
    fi
done

# Wait for all background jobs to complete
wait

echo -ne "\r"
echo -e "${GREEN}✓ Completed sending $REQUESTS requests${NC}"
echo ""

# Wait for processing
echo -e "${YELLOW}Waiting for data processing...${NC}"
for i in {10..1}; do
    echo -ne "  $i seconds remaining...\r"
    sleep 1
done
echo -ne "\r"
echo -e "${GREEN}✓ Processing complete${NC}"
echo ""

# Check metrics
echo "=========================================="
echo "  Results"
echo "=========================================="
echo ""

# Try to fetch dashboard metrics
echo "Fetching metrics..."
METRICS=$(curl -s "http://localhost:8000/api/v1/metrics/dashboard?hours=1" 2>/dev/null)

if [ $? -eq 0 ]; then
    TOTAL_REQUESTS=$(echo $METRICS | grep -o '"total_requests":[0-9]*' | grep -o '[0-9]*')
    AVG_LATENCY=$(echo $METRICS | grep -o '"avg_latency":[0-9.]*' | grep -o '[0-9.]*')
    ERROR_RATE=$(echo $METRICS | grep -o '"error_rate":[0-9.]*' | grep -o '[0-9.]*')
    
    echo -e "${BLUE}Metrics Summary:${NC}"
    echo "  Total Requests:   ${TOTAL_REQUESTS:-0}"
    echo "  Avg Latency:      ${AVG_LATENCY:-0}ms"
    echo "  Error Rate:       ${ERROR_RATE:-0}%"
else
    echo -e "${YELLOW}⚠ Could not fetch metrics (API may not be ready)${NC}"
fi

echo ""
echo "=========================================="
echo "  Access Points"
echo "=========================================="
echo ""
echo -e "${BLUE}Dashboard:${NC}      http://localhost:2200"
echo -e "${BLUE}API Docs:${NC}       http://localhost:8000/docs"
echo -e "${BLUE}Gateway:${NC}        http://localhost:${GATEWAY_PORT}"
echo -e "${BLUE}InfluxDB:${NC}       http://localhost:8086"
echo -e "${BLUE}Kafka UI:${NC}       http://localhost:8090"
echo ""

# Advanced options help
if [ "$1" == "--help" ] || [ "$1" == "-h" ]; then
    echo "Usage: ./generate-traffic.sh [REQUESTS] [GATEWAY_PORT] [GATEWAY_HOST]"
    echo ""
    echo "Examples:"
    echo "  ./generate-traffic.sh                    # 100 requests to localhost:7070"
    echo "  ./generate-traffic.sh 500                # 500 requests to localhost:7070"
    echo "  ./generate-traffic.sh 100 8080           # 100 requests to localhost:8080"
    echo "  ./generate-traffic.sh 200 7070 gateway   # 200 requests to gateway:7070"
    echo ""
    echo "Options:"
    echo "  REQUESTS       Number of requests to send (default: 100)"
    echo "  GATEWAY_PORT   Gateway port (default: 7070)"
    echo "  GATEWAY_HOST   Gateway host (default: localhost)"
    echo ""
    exit 0
fi

echo "Done! 🚀"
echo ""