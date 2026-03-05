import requests
from sqlalchemy.orm import Session
from models.customer import Customer
from datetime import datetime
from decimal import Decimal

class IngestionService:
    def __init__(self, flask_url: str = "http://mock-server:5000"):
        self.flask_url = flask_url
    
    def fetch_all_customers(self):
        all_customers = []
        page = 1
        limit = 10
        
        while True:
            try:
                response = requests.get(
                    f"{self.flask_url}/api/customers",
                    params={"page": page, "limit": limit},
                    timeout=10
                )
                response.raise_for_status()
                
                data = response.json()
                customers = data.get('data', [])
                
                if not customers:
                    break
                
                all_customers.extend(customers)
                
                total_pages = data.get('total_pages', 1)
                if page >= total_pages:
                    break
                
                page += 1
                
            except requests.exceptions.RequestException as e:
                raise Exception(f"Error fetching data from Flask API: {str(e)}")
        
        return all_customers
    
    def upsert_customers(self, db: Session, customers_data: list):
        records_processed = 0
        
        for customer_data in customers_data:
            try:
                existing_customer = db.query(Customer).filter(
                    Customer.customer_id == customer_data['customer_id']
                ).first()
                
                dob = None
                if customer_data.get('date_of_birth'):
                    dob = datetime.strptime(customer_data['date_of_birth'], '%Y-%m-%d').date()
                
                created = None
                if customer_data.get('created_at'):
                    created = datetime.fromisoformat(customer_data['created_at'].replace('Z', '+00:00'))
                
                balance = None
                if customer_data.get('account_balance') is not None:
                    balance = Decimal(str(customer_data['account_balance']))
                
                if existing_customer:
                    existing_customer.first_name = customer_data['first_name']
                    existing_customer.last_name = customer_data['last_name']
                    existing_customer.email = customer_data['email']
                    existing_customer.phone = customer_data.get('phone')
                    existing_customer.address = customer_data.get('address')
                    existing_customer.date_of_birth = dob
                    existing_customer.account_balance = balance
                    existing_customer.created_at = created
                else:
                    new_customer = Customer(
                        customer_id=customer_data['customer_id'],
                        first_name=customer_data['first_name'],
                        last_name=customer_data['last_name'],
                        email=customer_data['email'],
                        phone=customer_data.get('phone'),
                        address=customer_data.get('address'),
                        date_of_birth=dob,
                        account_balance=balance,
                        created_at=created
                    )
                    db.add(new_customer)
                
                records_processed += 1
                
            except Exception as e:
                print(f"Error processing customer {customer_data.get('customer_id')}: {str(e)}")
                continue
        
        db.commit()
        
        return records_processed
