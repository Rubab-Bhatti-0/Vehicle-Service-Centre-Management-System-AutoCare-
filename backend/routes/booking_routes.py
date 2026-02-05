from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('bookings', __name__, url_prefix='/api/bookings')

@bp.route('/', methods=['GET'])
def get_all_bookings():
    """Get all bookings with vehicle and customer details"""
    query = """
        SELECT 
            sb.booking_id,
            sb.booking_date,
            sb.scheduled_date,
            sb.status,
            v.vehicle_id,
            v.make,
            v.model,
            v.registration_no,
            v.year,
            c.customer_id,
            c.name AS customer_name,
            c.phone AS customer_phone,
            st.service_type_id,
            st.service_name,
            st.base_price
        FROM Service_Booking sb
        INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        ORDER BY sb.booking_date DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/recent', methods=['GET'])
def get_recent_bookings():
    """Get recent 10 bookings"""
    query = """
        SELECT TOP 10
            sb.booking_id,
            sb.booking_date,
            sb.scheduled_date,
            sb.status,
            c.name AS customer_name,
            v.make + ' ' + v.model AS vehicle,
            v.registration_no,
            st.service_name,
            st.base_price
        FROM Service_Booking sb
        INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        ORDER BY sb.booking_date DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/stats', methods=['GET'])
def get_booking_stats():
    """Get booking statistics"""
    query = """
        SELECT 
            status,
            COUNT(*) AS total_bookings,
            SUM(st.base_price) AS total_revenue,
            AVG(st.base_price) AS avg_amount
        FROM Service_Booking sb
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        GROUP BY status
        ORDER BY total_bookings DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/add', methods=['POST'])
def add_booking():
    """Add new booking"""
    try:
        data = request.json
        query = """
            INSERT INTO Service_Booking 
            (vehicle_id, service_type_id, booking_date, scheduled_date, status)
            VALUES (?, ?, GETDATE(), ?, ?)
        """
        params = (
            data['vehicle_id'],
            data.get('service_type_id'),
            data['scheduled_date'],
            data.get('status', 'Pending')
        )
        result = execute_query(query, params, fetch=False)
        return jsonify({'success': result, 'message': 'Booking added successfully' if result else 'Failed'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@bp.route('/<int:booking_id>', methods=['GET'])
def get_booking_details(booking_id):
    """Get booking details"""
    query = """
        SELECT 
            sb.*,
            v.make,
            v.model,
            v.registration_no,
            v.year,
            c.name AS customer_name,
            c.phone AS customer_phone,
            c.email AS customer_email,
            c.address AS customer_address,
            st.service_name,
            st.base_price
        FROM Service_Booking sb
        INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        WHERE sb.booking_id = ?
    """
    results = execute_query(query, (booking_id,))
    return jsonify(results[0] if results else {})

@bp.route('/update/<int:booking_id>', methods=['PUT'])
def update_booking(booking_id):
    """Update booking"""
    try:
        data = request.json
        query = """
            UPDATE Service_Booking
            SET status = ?, scheduled_date = ?
            WHERE booking_id = ?
        """
        params = (data['status'], data.get('scheduled_date'), booking_id)
        result = execute_query(query, params, fetch=False)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@bp.route('/delete/<int:booking_id>', methods=['DELETE'])
def delete_booking(booking_id):
    """Delete booking"""
    try:
        query = "DELETE FROM Service_Booking WHERE booking_id = ?"
        result = execute_query(query, (booking_id,), fetch=False)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400