from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('vehicles', __name__, url_prefix='/api/vehicles')

@bp.route('/', methods=['GET'])
def get_all_vehicles():
    """Get all vehicles with owner info"""
    query = """
        SELECT 
            v.vehicle_id,
            v.customer_id,
            v.make,
            v.model,
            v.registration_no,
            v.year,
            c.name AS customer_name,
            c.phone AS customer_phone,
            COUNT(sb.booking_id) AS total_bookings
        FROM Vehicle v
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        LEFT JOIN Service_Booking sb ON v.vehicle_id = sb.vehicle_id
        GROUP BY v.vehicle_id, v.customer_id, v.make, v.model, v.registration_no, v.year,
                 c.name, c.phone
        ORDER BY v.make, v.model
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/add', methods=['POST'])
def add_vehicle():
    """Add new vehicle"""
    try:
        data = request.json
        query = """
            INSERT INTO Vehicle (customer_id, make, model, registration_no, year)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            data['customer_id'],
            data['make'],
            data['model'],
            data['registration_no'],
            int(data['year'])
        )
        result = execute_query(query, params, fetch=False)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@bp.route('/<int:vehicle_id>/history', methods=['GET'])
def get_vehicle_history(vehicle_id):
    """Get vehicle service history"""
    query = """
        SELECT 
            sb.booking_id,
            sb.booking_date,
            sb.scheduled_date,
            sb.status,
            st.service_name,
            st.base_price,
            sj.job_id,
            sj.job_start_time,
            sj.job_end_time,
            m.name AS mechanic_name
        FROM Service_Booking sb
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        LEFT JOIN Service_Job sj ON sb.booking_id = sj.booking_id
        LEFT JOIN Mechanic m ON sj.assigned_mechanic_id = m.mechanic_id
        WHERE sb.vehicle_id = ?
        ORDER BY sb.booking_date DESC
    """
    results = execute_query(query, (vehicle_id,))
    return jsonify(results if results else [])

@bp.route('/search', methods=['GET'])
def search_vehicles():
    """Search vehicles"""
    search = request.args.get('q', '')
    query = """
        SELECT 
            v.*,
            c.name AS customer_name
        FROM Vehicle v
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        WHERE v.make LIKE ? OR v.model LIKE ? OR v.registration_no LIKE ? OR c.name LIKE ?
        ORDER BY v.make, v.model
    """
    params = (f'%{search}%', f'%{search}%', f'%{search}%', f'%{search}%')
    results = execute_query(query, params)
    return jsonify(results if results else [])