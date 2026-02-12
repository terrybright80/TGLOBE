#!/bin/bash

# LoadLink Development Environment Startup Script
# This script starts all microservices and infrastructure components

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INFRASTRUCTURE_DIR="$PROJECT_ROOT/infrastructure"

echo "=========================================="
echo "LoadLink Development Environment"
echo "=========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

echo "✓ Docker is running"
echo ""

# Start infrastructure services (PostgreSQL, Kafka, Zookeeper)
echo "Starting infrastructure services..."
cd "$INFRASTRUCTURE_DIR"
docker-compose up -d

echo "⏳ Waiting for services to be healthy..."
sleep 15

echo "✓ Infrastructure services started successfully"
echo ""
echo "Service Status:"
echo "  - PostgreSQL: localhost:5432"
echo "  - Kafka: localhost:9092"
echo "  - Zookeeper: localhost:2181"
echo ""

# Start Java services
echo "Starting Java services..."
cd "$PROJECT_ROOT/java-services"

services=(
    "api-gateway"
    "user-service"
    "payment-service"
    "booking-service"
    "vehicle-service"
    "notification-service"
    "admin-service"
)

for service in "${services[@]}"; do
    echo "  → Starting $service..."
    cd "$PROJECT_ROOT/java-services/$service"
    mvn spring-boot:run > /tmp/${service}.log 2>&1 &
    sleep 3
done

echo "✓ Java services starting in background"
echo ""

# Start Python services
echo "Starting Python services..."

python_services=(
    "matching-service"
    "pricing-service"
    "tracking-service"
    "analytics-service"
    "fraud-service"
    "search-service"
)

for service in "${python_services[@]}"; do
    echo "  → Starting $service..."
    cd "$PROJECT_ROOT/python-services/$service"
    python app/main.py > /tmp/${service}.log 2>&1 &
    sleep 2
done

echo "✓ Python services starting in background"
echo ""

echo "=========================================="
echo "✓ All services are starting!"
echo "=========================================="
echo ""
echo "Service Endpoints:"
echo "  - API Gateway: http://localhost:8080"
echo "  - User Service: http://localhost:8081"
echo "  - Payment Service: http://localhost:8082"
echo "  - Booking Service: http://localhost:8083"
echo "  - Vehicle Service: http://localhost:8084"
echo "  - Notification Service: http://localhost:8085"
echo "  - Admin Service: http://localhost:8086"
echo ""
echo "To view logs:"
echo "  - tail -f /tmp/<service-name>.log"
echo ""
echo "To stop all services:"
echo "  - bash ./stop-dev.sh"
echo ""
