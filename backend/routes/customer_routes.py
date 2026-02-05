from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('customers', __name__, url_prefix='/api/customers')

@bp.route('/', methods=['GET'])
def get_all_customers():
    """Get all customers with vehicle and booking counts"""
    query = """
        SELECT 
            c.customer_id,
            c.name,
            c.phone,
            c.email,
            c.address,
            COUNT(DISTINCT v.vehicle_id) AS total_vehicles,
            COUNT(DISTINCT sb.booking_id) AS total_bookings
        FROM Customer c
        LEFT JOIN Vehicle v ON c.customer_id = v.customer_id
        LEFT JOIN Service_Booking sb ON v.vehicle_id = sb.vehicle_id
        GROUP BY c.customer_id, c.name, c.phone, c.email, c.address
        ORDER BY total_bookings DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/<int:customer_id>', methods=['GET'])
def get_customer_details(customer_id):
    """Get customer with vehicles and bookings"""
    query = """
        SELECT 
            c.*,
            v.vehicle_id,
            v.make,
            v.model,
            v.registration_no,
            v.year,
            sb.booking_id,
            sb.booking_date,
            sb.status,
            st.service_name,
            st.base_price
        FROM Customer c
        LEFT JOIN Vehicle v ON c.customer_id = v.customer_id
        LEFT JOIN Service_Booking sb ON v.vehicle_id = sb.vehicle_id
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        WHERE c.customer_id = ?
        ORDER BY sb.booking_date DESC
    """
    results = execute_query(query, (customer_id,))
    return jsonify(results if results else [])

@bp.route('/add', methods=['POST'])
def add_customer():
    """Add new customer"""
    try:
        data = request.json
        query = """
            INSERT INTO Customer (name, phone, email, address)
            VALUES (?, ?, ?, ?)
        """
        params = (
            data['name'],
            data['phone'],
            data.get('email'),
            data.get('address')
        )
        result = execute_query(query, params, fetch=False)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@bp.route('/search', methods=['GET'])
def search_customers():
    """Search customers"""
    search_term = request.args.get('q', '')
    query = """
        SELECT 
            c.*,
            COUNT(DISTINCT v.vehicle_id) AS total_vehicles,
            COUNT(DISTINCT sb.booking_id) AS total_bookings
        FROM Customer c
        LEFT JOIN Vehicle v ON c.customer_id = v.customer_id
        LEFT JOIN Service_Booking sb ON v.vehicle_id = sb.vehicle_id
        WHERE c.name LIKE ? OR c.phone LIKE ?
        GROUP BY c.customer_id, c.name, c.phone, c.email, c.address
        ORDER BY c.name
    """
    params = (f'%{search_term}%', f'%{search_term}%')
    results = execute_query(query, params)
    return jsonify(results if results else [])