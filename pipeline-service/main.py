from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from models.customer import Customer
from services.ingestion import IngestionService
from typing import Optional
import time

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Customer Data Pipeline API",
    description="FastAPI service for ingesting customer data into PostgreSQL",
    version="1.0.0"
)

ingestion_service = IngestionService()

@app.get("/")
def root():
    return {
        "message": "Customer Data Pipeline API",
        "endpoints": [
            "/api/ingest",
            "/api/customers",
            "/api/customers/{id}"
        ]
    }

@app.post("/api/ingest")
def ingest_data(db: Session = Depends(get_db)):
    try:
        start_time = time.time()
        
        customers_data = ingestion_service.fetch_all_customers()
        
        if not customers_data:
            return {
                "status": "success",
                "records_processed": 0,
                "message": "No data to ingest"
            }
        
        records_processed = ingestion_service.upsert_customers(db, customers_data)
        
        elapsed_time = time.time() - start_time
        
        return {
            "status": "success",
            "records_processed": records_processed,
            "time_elapsed": f"{elapsed_time:.2f}s"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@app.get("/api/customers")
def get_customers(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    try:
        offset = (page - 1) * limit
        
        total = db.query(Customer).count()
        
        customers = db.query(Customer).offset(offset).limit(limit).all()
        
        customers_data = [customer.to_dict() for customer in customers]
        
        return {
            "data": customers_data,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching customers: {str(e)}")

@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    try:
        customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
        
        if not customer:
            raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")
        
        return customer.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching customer: {str(e)}")

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "FastAPI Pipeline Service"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
