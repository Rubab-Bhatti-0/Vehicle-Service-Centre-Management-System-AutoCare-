from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('mechanics', __name__, url_prefix='/api/mechanics')

@bp.route('/', methods=['GET'])
def get_all_mechanics():
    """Get all mechanics with job statistics"""
    query = """
        SELECT 
            m.mechanic_id,
            m.name,
            m.phone,
            m.salary,
            COUNT(sj.job_id) AS total_jobs,
            COUNT(CASE WHEN sj.job_status = 'Completed' THEN 1 END) AS completed_jobs,
            STRING_AGG(s.skill_name, ', ') AS skills
        FROM Mechanic m
        LEFT JOIN Service_Job sj ON m.mechanic_id = sj.assigned_mechanic_id
        LEFT JOIN Mechanic_Skill ms ON m.mechanic_id = ms.mechanic_id
        LEFT JOIN Skill s ON ms.skill_id = s.skill_id
        GROUP BY m.mechanic_id, m.name, m.phone, m.salary
        ORDER BY total_jobs DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/<int:mechanic_id>/history', methods=['GET'])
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
            sb.status AS booking_status,
            c.name AS customer_name,
            v.make + ' ' + v.model AS vehicle,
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

@bp.route('/add', methods=['POST'])
def add_mechanic():
    """Add new mechanic"""
    try:
        data = request.json
        query = """
            INSERT INTO Mechanic (name, phone, salary)
            VALUES (?, ?, ?)
        """
        params = (
            data['name'],
            data['phone'],
            float(data.get('salary', 0))
        )
        result = execute_query(query, params, fetch=False)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400