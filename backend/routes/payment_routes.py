from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('payments', __name__, url_prefix='/api/payments')

@bp.route('/', methods=['GET'])
def get_all_payments():
    """Get all payments"""
    query = """
        SELECT 
            p.*,
            sb.booking_date,
            sb.status AS booking_status,
            c.name AS customer_name,
            v.make + ' ' + v.model AS vehicle
        FROM Payment p
        INNER JOIN Service_Booking sb ON p.booking_id = sb.booking_id
        INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        ORDER BY p.payment_date DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/by-method', methods=['GET'])
def get_payments_by_method():
    """Get payment statistics by method"""
    query = """
        SELECT 
            payment_method,
            COUNT(*) AS total_transactions,
            SUM(amount_paid) AS total_amount,
            AVG(amount_paid) AS avg_amount
        FROM Payment
        GROUP BY payment_method
        ORDER BY total_amount DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/add', methods=['POST'])
def add_payment():
    """Add new payment"""
    try:
        data = request.json
        query = """
            INSERT INTO Payment 
            (booking_id, payment_date, payment_method, amount_paid)
            VALUES (?, GETDATE(), ?, ?)
        """
        params = (
            data['booking_id'],
            data['payment_method'],
            float(data['amount_paid'])
        )
        result = execute_query(query, params, fetch=False)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400