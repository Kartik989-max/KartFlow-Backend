# Real-Time Event-Driven E-commerce Order Processing System

A comprehensive e-commerce system built with Django, Django REST Framework, and Apache Kafka for real-time event-driven architecture. This project demonstrates microservices communication, event sourcing, and scalable system design patterns.

## 🏗️ Architecture Overview

This system implements an event-driven microservices architecture where different services communicate through Kafka events:

- **Order Service**: Handles order creation and management
- **Inventory Service**: Manages product stock and reservations
- **Payment Service**: Processes payments (simulated)
- **Notification Service**: Sends customer notifications
- **Kafka**: Event broker for inter-service communication

## 🚀 Features

### Core Functionality
- ✅ **Order Management**: Create, update, and track orders
- ✅ **Inventory Management**: Real-time stock tracking and reservations
- ✅ **Payment Processing**: Simulated payment gateway integration
- ✅ **Notification System**: Multi-channel notification delivery
- ✅ **Event-Driven Architecture**: Kafka-based microservices communication

### Technical Features
- ✅ **RESTful APIs**: Comprehensive API endpoints with DRF
- ✅ **Real-time Events**: Kafka producers and consumers
- ✅ **Data Validation**: Robust input validation and error handling
- ✅ **UUID-based IDs**: Distributed system-friendly identifiers
- ✅ **Audit Trail**: Complete event and transaction logging
- ✅ **Scalable Design**: Microservices-ready architecture

## 🛠️ Technology Stack

- **Backend**: Django 5.0.2, Django REST Framework 3.14.0
- **Database**: SQLite (development), PostgreSQL (production-ready)
- **Message Broker**: Apache Kafka 
- **Cache/Queue**: Redis
- **Containerization**: Docker & Docker Compose
- **API Documentation**: DRF built-in documentation

## 📁 Project Structure

```
ecommerce-kafka-system/
├── ecommerce_project/          # Main Django project
│   ├── settings.py            # Project settings
│   ├── urls.py                # Main URL configuration
│   └── kafka_utils.py         # Kafka producer/consumer utilities
├── orders/                    # Order management service
│   ├── models.py              # Order, Product, OrderItem models
│   ├── serializers.py         # DRF serializers
│   ├── views.py               # API viewsets
│   └── management/commands/   # Kafka consumers
├── inventory/                 # Inventory management service
│   ├── models.py              # InventoryItem, StockMovement models
│   ├── serializers.py         # DRF serializers
│   ├── views.py               # API viewsets
│   └── management/commands/   # Kafka consumers
├── payments/                  # Payment processing service
│   ├── models.py              # Payment, PaymentTransaction models
│   └── serializers.py         # DRF serializers
├── notifications/             # Notification service
│   ├── models.py              # Notification, NotificationTemplate models
│   └── serializers.py         # DRF serializers
├── docker-compose.yml         # Infrastructure services
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🚦 Getting Started

### Prerequisites
- Python 3.8+
- Docker & Docker Compose
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ecommerce-kafka-system
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start infrastructure services**
   ```bash
   docker-compose up -d
   ```

4. **Run Django migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Populate sample data**
   ```bash
   python manage.py populate_sample_data
   ```

7. **Start Django server**
   ```bash
   python manage.py runserver
   ```

## 📡 Kafka Event Flow

### Event Topics

| Topic | Description | Producer | Consumer |
|-------|-------------|----------|-----------|
| `order.created` | New order created | Order Service | Inventory Service |
| `order.updated` | Order status changed | Order Service | Notification Service |
| `order.cancelled` | Order cancelled | Order Service | Inventory Service |
| `inventory.updated` | Stock levels changed | Inventory Service | Order Service |
| `inventory.reserved` | Stock reserved for order | Inventory Service | Order Service |
| `inventory.low_stock` | Low stock alert | Inventory Service | Notification Service |
| `payment.initiated` | Payment started | Payment Service | Order Service |
| `payment.completed` | Payment successful | Payment Service | Order Service |
| `payment.failed` | Payment failed | Payment Service | Order Service |
| `notification.sent` | Notification delivered | Notification Service | Order Service |

### Event Flow Example

1. **Customer places order** → Order Service creates order
2. **Order Service** publishes `order.created` event
3. **Inventory Service** receives event → Reserves stock
4. **Inventory Service** publishes `inventory.reserved` event
5. **Payment Service** processes payment → Publishes `payment.completed`
6. **Order Service** updates order status → Publishes `order.updated`
7. **Notification Service** sends confirmation email

## 🔌 API Endpoints

### Products
- `GET /api/products/` - List products
- `POST /api/products/` - Create product
- `GET /api/products/{id}/` - Get product details
- `GET /api/products/{id}/check_availability/` - Check stock availability

### Orders
- `GET /api/orders/` - List orders
- `POST /api/orders/` - Create order
- `GET /api/orders/{id}/` - Get order details
- `PATCH /api/orders/{id}/update_status/` - Update order status
- `POST /api/orders/{id}/cancel/` - Cancel order
- `GET /api/orders/my_orders/` - Get current user's orders
- `GET /api/orders/order_stats/` - Get order statistics

### Inventory
- `GET /api/inventory/` - List inventory items
- `POST /api/inventory/{id}/update_stock/` - Update stock levels
- `POST /api/inventory/{id}/reserve_stock/` - Reserve stock for order
- `POST /api/inventory/{id}/release_reservation/` - Release reserved stock
- `GET /api/inventory/low_stock_items/` - Get low stock items
- `GET /api/inventory/inventory_stats/` - Get inventory statistics

### Stock Movements
- `GET /api/stock-movements/` - List stock movements
- `GET /api/stock-movements/?inventory_item_id={id}` - Filter by item
- `GET /api/stock-movements/?movement_type={type}` - Filter by type

## 🧪 Testing the System

### 1. Create an Order
```bash
curl -X POST http://localhost:8000/api/orders/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token your-token" \
  -d '{
    "user": 1,
    "shipping_address": "123 Main St, City, State 12345",
    "items": [
      {
        "product_id": "product-uuid",
        "quantity": 2
      }
    ]
  }'
```

### 2. Check Inventory
```bash
curl http://localhost:8000/api/inventory/
```

### 3. Update Stock
```bash
curl -X POST http://localhost:8000/api/inventory/{id}/update_stock/ \
  -H "Content-Type: application/json" \
  -d '{
    "quantity": 50,
    "movement_type": "in",
    "notes": "Restocking"
  }'
```

## 🔧 Running Kafka Consumers

Start the event consumers in separate terminals:

```bash
# Terminal 1 - Order events consumer
python manage.py consume_order_events

# Terminal 2 - Inventory events consumer  
python manage.py consume_inventory_events
```

## 🐳 Docker Services

The `docker-compose.yml` includes:

- **Kafka**: Message broker (port 9092)
- **Zookeeper**: Kafka coordination (port 2181)
- **Redis**: Caching and task queue (port 6379)
- **PostgreSQL**: Production database (port 5432)
- **Kafka UI**: Web interface for Kafka (port 8080)

Access Kafka UI at: http://localhost:8080

## 🌟 Key Design Patterns

### 1. Event Sourcing
- All state changes are captured as events
- Complete audit trail of system activities
- Enables event replay and debugging

### 2. CQRS (Command Query Responsibility Segregation)
- Separate models for read and write operations
- Optimized for different access patterns

### 3. Saga Pattern
- Distributed transaction management
- Compensation actions for rollback scenarios

### 4. Event-Driven Architecture
- Loose coupling between services
- Async communication through events
- Scalable and resilient system design

## 📊 Monitoring & Observability

### Kafka Topics Monitoring
- Use Kafka UI (http://localhost:8080) to monitor topics
- Check consumer lag and message throughput
- View topic configurations and partitions

### Application Logs
- Event publishing/consumption logs
- API request/response logs
- Error tracking and debugging

### Metrics
- Order processing rates
- Inventory turnover
- Payment success rates
- Notification delivery rates

## 🚀 Production Considerations

### Scalability
- Horizontal scaling with multiple consumer instances
- Database read replicas for query optimization
- CDN for static assets

### Security
- JWT authentication for APIs
- Kafka SASL/SSL encryption
- API rate limiting
- Input validation and sanitization

### Monitoring
- Application performance monitoring (APM)
- Infrastructure monitoring
- Log aggregation and analysis
- Alert systems for critical events

## 📈 Future Enhancements

- [ ] **Real-time Dashboard**: WebSocket-based real-time updates
- [ ] **Advanced Analytics**: Business intelligence and reporting
- [ ] **ML Recommendations**: Product recommendation engine
- [ ] **Multi-tenant Support**: Support for multiple vendors
- [ ] **GraphQL API**: Alternative to REST API
- [ ] **Caching Layer**: Redis-based response caching
- [ ] **Search Engine**: Elasticsearch integration
- [ ] **File Storage**: AWS S3/MinIO for product images

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/yourprofile)
- Email: your.email@example.com

---

⭐ **Star this repository if it helped you learn about event-driven architecture and microservices!**
