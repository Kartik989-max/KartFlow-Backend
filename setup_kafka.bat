@echo off
echo Setting up Kafka for E-commerce System
echo =====================================

echo.
echo 1. Starting Docker containers...
docker-compose up -d

echo.
echo 2. Waiting for services to start...
timeout /t 30

echo.
echo 3. Creating Kafka topics...

REM Create necessary Kafka topics
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic order.created --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic order.updated --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic order.cancelled --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic inventory.updated --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic inventory.reserved --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic inventory.low_stock --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic payment.initiated --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic payment.completed --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic payment.failed --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic notification.requested --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --create --topic notification.sent --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1

echo.
echo 4. Listing created topics...
docker exec -it ecommerce-kafka-system-kafka-1 kafka-topics --list --bootstrap-server localhost:9092

echo.
echo ✅ Kafka setup completed!
echo.
echo Services running:
echo - Kafka: localhost:9092
echo - Kafka UI: http://localhost:8080
echo - Redis: localhost:6379
echo - PostgreSQL: localhost:5432
echo.
echo To start Django consumers:
echo python manage.py consume_order_events
echo python manage.py consume_inventory_events
echo.
pause
