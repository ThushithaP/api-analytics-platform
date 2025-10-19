#!/bin/bash

echo "=========================================="
echo "API Analytics Platform - Quick Start"
echo "=========================================="
echo ""

# Start all services
echo "Starting all services..."
docker-compose up -d --build

echo ""
echo "Waiting for services to be ready (60 seconds)..."
for i in {60..1}; do
    echo -ne "  $i seconds remaining...\r"
    sleep 1
done
echo ""

# Check services
echo "Checking service health..."
echo ""

services=(
    "Gateway:http://localhost:7070/actuator/health"
    "Analytics API:http://localhost:8000/health"
    "Dashboard:http://localhost:3000"
)

for service in "${services[@]}"; do
    name="${service%%:*}"
    url="${service##*:}"
    if curl -s -f -o /dev/null "$url"; then
        echo "✓ $name is running"
    else
        echo "✗ $name is not ready yet"
    fi
done

echo ""
echo "=========================================="
echo "All Services Started!"
echo "=========================================="
echo ""
echo "Access your platform:"
echo "  🎨 Dashboard:     http://localhost:3000"
echo "  📊 API Docs:      http://localhost:8000/docs"
echo "  🚪 Gateway:       http://localhost:7070"
echo "  💾 InfluxDB:      http://localhost:8086 (admin/adminpassword)"
echo "  📨 Kafka UI:      http://localhost:8090"
echo ""
# echo "Generate test data:"
# echo "  ./generate-traffic.sh"
echo ""
echo "View logs:"
echo "  docker-compose logs -f"
echo "  docker logs -f api-gateway"
echo "  docker logs -f kafka-consumer"
echo ""
echo "Stop all services:"
echo "  docker-compose down"
echo ""