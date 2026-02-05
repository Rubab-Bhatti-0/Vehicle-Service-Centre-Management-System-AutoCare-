from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('jobs', __name__, url_prefix='/api/jobs')

@bp.route('/', methods=['GET'])
def get_all_jobs():
    """Get all service jobs"""
    query = """
        SELECT 
            sj.*,
            sb.booking_date,
            sb.status AS booking_status,
            m.name AS mechanic_name,
            c.name AS customer_name,
            v.make + ' ' + v.model AS vehicle,
            v.registration_no,
            st.service_name
        FROM Service_Job sj
        INNER JOIN Service_Booking sb ON sj.booking_id = sb.booking_id
        LEFT JOIN Mechanic m ON sj.assigned_mechanic_id = m.mechanic_id
        INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
        ORDER BY sj.job_start_time DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/<int:job_id>/parts', methods=['GET'])
def get_job_parts(job_id):
    """Get parts used in a job"""
    query = """
        SELECT 
            jp.*,
            p.part_name,
            p.unit_price
        FROM Job_Parts jp
        INNER JOIN Parts p ON jp.part_id = p.part_id
        WHERE jp.job_id = ?
    """
    results = execute_query(query, (job_id,))
    return jsonify(results if results else [])

@bp.route('/add', methods=['POST'])
def add_job():
    """Add new service job"""
    try:
        data = request.json
        query = """
            INSERT INTO Service_Job 
            (booking_id, assigned_mechanic_id, job_start_time, job_status)
            VALUES (?, ?, GETDATE(), ?)
        """
        params = (
            data['booking_id'],
            data.get('assigned_mechanic_id'),
            data.get('job_status', 'Assigned')
        )
        result = execute_query(query, params, fetch=False)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400