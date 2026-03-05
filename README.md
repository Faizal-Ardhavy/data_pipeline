# Customer Data Pipeline

Data pipeline system with 3 services for processing customer data.

## How Services Work

### Data Flow
```
Flask Mock Server → FastAPI Pipeline → PostgreSQL Database
```

### 1. Flask Mock Server (Port 5000)
Serves customer data from JSON file.

**What it does:**
- Reads 25 customer records from `data/customers.json`
- Provides endpoints for retrieving data with pagination
- Returns single customer by ID
- Returns 404 error when customer not found

**Endpoints:**
- `GET /api/customers?page=1&limit=10` - Get paginated customer list
- `GET /api/customers/CUST001` - Get specific customer
- `GET /api/health` - Health check

### 2. FastAPI Pipeline (Port 8000) 
Fetches data from Flask and stores it in PostgreSQL database.

**What it does:**
- Automatically fetches all data from Flask with pagination loop
- Saves data to PostgreSQL with upsert logic (updates existing records, inserts new ones)
- Provides endpoints to query data from database with pagination
- Input validation and error handling

**Endpoints:**
- `POST /api/ingest` - Fetch all data from Flask and save to database
- `GET /api/customers?page=1&limit=10` - Get customers from database
- `GET /api/customers/CUST001` - Get single customer from database
- `GET /api/health` - Health check
- `GET /docs` - Swagger UI for API testing

### 3. PostgreSQL (Port 5432)
Database for storing customer data.

**Table schema:**
- `customer_id` (Primary Key)
- `first_name`, `last_name`, `email`
- `phone`, `address`
- `date_of_birth`, `account_balance`, `created_at`

### Tech Stack
- Flask
- FastAPI
- SQLAlchemy
- PostgreSQL
- Docker

## Running the Project

### Step 1: Start All Services
```bash
docker-compose up -d
```

Wait a few seconds for services to be ready.

### Step 2: Ingest Data to Database
```bash
curl -X POST http://localhost:8000/api/ingest
```

This fetches all data from Flask and saves to PostgreSQL.

### Step 3: Test Endpoints

**Test Flask:**
```bash
curl http://localhost:5000/api/customers?page=1&limit=5
curl http://localhost:5000/api/customers/CUST001
```

**Test FastAPI:**
```bash
curl http://localhost:8000/api/customers?page=1&limit=5
curl http://localhost:8000/api/customers/CUST001
```

**Test Swagger UI:**
Open browser: `http://localhost:8000/docs`

### Stop Services
```bash
docker-compose down
```

### Reset Database
```bash
docker-compose down -v
docker-compose up -d
```

## Testing

Run automated test script:
```bash
./test_pipeline.sh
```

## Troubleshooting

**If services error:**
```bash
docker-compose logs
```

**Restart specific service:**
```bash
docker-compose restart mock-server
docker-compose restart pipeline-service
```

**Rebuild from scratch:**
```bash
docker-compose down -v
docker-compose up --build -d
```
