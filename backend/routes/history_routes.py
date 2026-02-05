from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('history', __name__, url_prefix='/api/history')

@bp.route('/mechanic/<int:mechanic_id>', methods=['GET'])
def get_mechanic_history(mechanic_id):
    """Get mechanic work history"""
    query = """
        SELECT 
            sj.job_id,
            sj.job_start_time,
            sj.job_end_time,
            sj.job_status,
            sb.booking_id,
            sb.booking_date,
            sb.status,
            c.name AS customer_name,
            v.make,
            v.model,
            v.registration_no,
            st.service_name
        FROM Service_Job sj
        INNER JOIN Service_Booking sb ON sj.booking_id = sb.booking_id
        INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        WHERE sj.assigned_mechanic_id = ?
        ORDER BY sj.job_start_time DESC
    """
    results = execute_query(query, (mechanic_id,))
    return jsonify(results if results else [])

@bp.route('/customer/<int:customer_id>', methods=['GET'])
def get_customer_history(customer_id):
    """Get customer service history"""
    query = """
        SELECT 
            sb.booking_id,
            sb.booking_date,
            sb.scheduled_date,
            sb.status,
            v.vehicle_id,
            v.make + ' ' + v.model AS vehicle,
            v.registration_no,
            st.service_name,
            m.name AS mechanic_name,
            p.payment_method,
            p.payment_date,
            p.amount_paid
        FROM Service_Booking sb
        INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        LEFT JOIN Service_Job sj ON sb.booking_id = sj.booking_id
        LEFT JOIN Mechanic m ON sj.assigned_mechanic_id = m.mechanic_id
        LEFT JOIN Payment p ON sb.booking_id = p.booking_id
        WHERE v.customer_id = ?
        ORDER BY sb.booking_date DESC
    """
    results = execute_query(query, (customer_id,))
    return jsonify(results if results else [])

@bp.route('/vehicle/<int:vehicle_id>', methods=['GET'])
def get_vehicle_history(vehicle_id):
    """Get vehicle service history"""
    query = """
        SELECT 
            sb.booking_id,
            sb.booking_date,
            sb.scheduled_date,
            sb.status,
            st.service_name,
            m.name AS mechanic_name,
            sj.job_start_time,
            sj.job_end_time,
            p.payment_method,
            p.amount_paid
        FROM Service_Booking sb
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        LEFT JOIN Service_Job sj ON sb.booking_id = sj.booking_id
        LEFT JOIN Mechanic m ON sj.assigned_mechanic_id = m.mechanic_id
        LEFT JOIN Payment p ON sb.booking_id = p.booking_id
        WHERE sb.vehicle_id = ?
        ORDER BY sb.booking_date DESC
    """
    results = execute_query(query, (vehicle_id,))
    return jsonify(results if results else [])