from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

def load_customers():
    json_path = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
    with open(json_path, 'r') as f:
        return json.load(f)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "Flask Mock Server"
    }), 200

@app.route('/api/customers', methods=['GET'])
def get_customers():
    try:
        customers = load_customers()
        
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        
        if page < 1:
            page = 1
        if limit < 1:
            limit = 10
        if limit > 100:
            limit = 100
        
        total = len(customers)
        start = (page - 1) * limit
        end = start + limit
        
        paginated_customers = customers[start:end]
        
        return jsonify({
            "data": paginated_customers,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    try:
        customers = load_customers()
        
        customer = next((c for c in customers if c['customer_id'] == customer_id), None)
        
        if customer:
            return jsonify(customer), 200
        else:
            return jsonify({
                "error": "Customer not found",
                "customer_id": customer_id
            }), 404
            
    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
