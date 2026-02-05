'''from flask import Blueprint, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@bp.route('/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics"""
    query = """
        SELECT 
            (SELECT COUNT(*) FROM Customer) AS total_customers,
            (SELECT COUNT(*) FROM Vehicle) AS total_vehicles,
            (SELECT COUNT(*) FROM Service_Booking) AS total_bookings,
            (SELECT COUNT(*) FROM Mechanic) AS total_mechanics,
            (SELECT COUNT(*) FROM Service_Booking WHERE status = 'Pending') AS pending_bookings,
            (SELECT COUNT(*) FROM Service_Booking WHERE status = 'Completed') AS completed_bookings,
            (SELECT ISNULL(SUM(p.amount_paid), 0) FROM Payment p) AS total_revenue,
            (SELECT ISNULL(AVG(st.base_price), 0) FROM Service_Type st) AS avg_service_price
    """
    results = execute_query(query)
    return jsonify(results[0] if results else {})

@bp.route('/revenue-by-month', methods=['GET'])
def get_revenue_by_month():
    """Get monthly revenue"""
    query = """
        SELECT 
            YEAR(p.payment_date) AS year,
            MONTH(p.payment_date) AS month,
            DATENAME(MONTH, p.payment_date) AS month_name,
            COUNT(*) AS total_payments,
            SUM(p.amount_paid) AS total_revenue,
            AVG(p.amount_paid) AS avg_revenue
        FROM Payment p
        GROUP BY YEAR(p.payment_date), MONTH(p.payment_date), DATENAME(MONTH, p.payment_date)
        ORDER BY year DESC, month DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/top-customers', methods=['GET'])
def get_top_customers():
    """Get top customers"""
    query = """
        SELECT TOP 10
            c.customer_id,
            c.name,
            c.phone,
            COUNT(DISTINCT sb.booking_id) AS total_bookings,
            ISNULL(SUM(p.amount_paid), 0) AS total_spent
        FROM Customer c
        INNER JOIN Vehicle v ON c.customer_id = v.customer_id
        INNER JOIN Service_Booking sb ON v.vehicle_id = sb.vehicle_id
        LEFT JOIN Payment p ON sb.booking_id = p.booking_id
        WHERE sb.status = 'Completed'
        GROUP BY c.customer_id, c.name, c.phone
        HAVING SUM(p.amount_paid) > 0
        ORDER BY total_spent DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/service-popularity', methods=['GET'])
def get_service_popularity():
    """Get popular services"""
    query = """
        SELECT 
            st.service_type_id,
            st.service_name,
            st.base_price,
            COUNT(sb.booking_id) AS times_booked,
            SUM(st.base_price) AS total_revenue
        FROM Service_Type st
        LEFT JOIN Service_Booking sb ON st.service_type_id = sb.service_type_id
        GROUP BY st.service_type_id, st.service_name, st.base_price
        ORDER BY times_booked DESC
    """
    results = execute_query(query)
    return jsonify(results if results else []) '''

from flask import Blueprint, jsonify
from datetime import datetime, date
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import execute_query

bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@bp.route('/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics"""
    query = """
        SELECT 
            (SELECT COUNT(*) FROM Customer) AS total_customers,
            (SELECT COUNT(*) FROM Vehicle) AS total_vehicles,
            (SELECT COUNT(*) FROM Service_Booking) AS total_bookings,
            (SELECT COUNT(*) FROM Mechanic) AS total_mechanics,
            (SELECT COUNT(*) FROM Service_Booking WHERE status = 'Pending') AS pending_bookings,
            (SELECT COUNT(*) FROM Service_Booking WHERE status = 'Completed') AS completed_bookings,
            (SELECT ISNULL(SUM(p.amount_paid), 0) FROM Payment p) AS total_revenue,
            (SELECT ISNULL(AVG(st.base_price), 0) FROM Service_Type st) AS avg_service_price
    """
    results = execute_query(query)
    return jsonify(results[0] if results else {})

@bp.route('/today-summary', methods=['GET'])
def get_today_summary():
    """Get today's payment summary"""
    today = date.today().strftime('%Y-%m-%d')
    
    query = """
        SELECT 
            COUNT(*) AS total_transactions,
            ISNULL(SUM(amount_paid), 0) AS total_income,
            ISNULL(AVG(amount_paid), 0) AS avg_amount,
            payment_method,
            COUNT(*) AS method_count
        FROM Payment 
        WHERE CONVERT(DATE, payment_date) = ?
        GROUP BY payment_method
    """
    
    # Get today's totals
    today_totals_query = """
        SELECT 
            COUNT(*) AS total_transactions,
            ISNULL(SUM(amount_paid), 0) AS total_income
        FROM Payment 
        WHERE CONVERT(DATE, payment_date) = ?
    """
    
    results = execute_query(query, (today,))
    totals = execute_query(today_totals_query, (today,))
    
    return jsonify({
        'date': today,
        'total_transactions': totals[0]['total_transactions'] if totals else 0,
        'total_income': totals[0]['total_income'] if totals else 0,
        'methods': results if results else []
    })

@bp.route('/payment-methods-summary', methods=['GET'])
def get_payment_methods_summary():
    """Get payment methods summary"""
    query = """
        SELECT 
            payment_method,
            COUNT(*) AS transaction_count,
            ISNULL(SUM(amount_paid), 0) AS total_amount,
            ISNULL(AVG(amount_paid), 0) AS avg_amount
        FROM Payment 
        GROUP BY payment_method
        ORDER BY total_amount DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/revenue-by-month', methods=['GET'])
def get_revenue_by_month():
    """Get monthly revenue"""
    query = """
        SELECT 
            YEAR(p.payment_date) AS year,
            MONTH(p.payment_date) AS month,
            DATENAME(MONTH, p.payment_date) AS month_name,
            COUNT(*) AS total_payments,
            SUM(p.amount_paid) AS total_revenue,
            AVG(p.amount_paid) AS avg_revenue
        FROM Payment p
        GROUP BY YEAR(p.payment_date), MONTH(p.payment_date), DATENAME(MONTH, p.payment_date)
        ORDER BY year DESC, month DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/top-customers', methods=['GET'])
def get_top_customers():
    """Get top customers"""
    query = """
        SELECT TOP 10
            c.customer_id,
            c.name,
            c.email,
            c.phone,
            COUNT(DISTINCT sb.booking_id) AS total_bookings,
            ISNULL(SUM(p.amount_paid), 0) AS total_spent,
            ISNULL(MAX(p.payment_date), GETDATE()) AS last_payment_date
        FROM Customer c
        INNER JOIN Vehicle v ON c.customer_id = v.customer_id
        INNER JOIN Service_Booking sb ON v.vehicle_id = sb.vehicle_id
        LEFT JOIN Payment p ON sb.booking_id = p.booking_id
        WHERE sb.status = 'Completed'
        GROUP BY c.customer_id, c.name, c.email, c.phone
        HAVING ISNULL(SUM(p.amount_paid), 0) > 0
        ORDER BY total_spent DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/service-popularity', methods=['GET'])
def get_service_popularity():
    """Get popular services"""
    query = """
        SELECT 
            st.service_type_id,
            st.service_name,
            st.base_price,
            COUNT(sb.booking_id) AS times_booked,
            ISNULL(SUM(p.amount_paid), 0) AS total_revenue
        FROM Service_Type st
        LEFT JOIN Service_Booking sb ON st.service_type_id = sb.service_type_id
        LEFT JOIN Payment p ON sb.booking_id = p.booking_id
        GROUP BY st.service_type_id, st.service_name, st.base_price
        ORDER BY times_booked DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/recent-payments', methods=['GET'])
def get_recent_payments():
    """Get recent payments"""
    query = """
        SELECT TOP 10
            p.payment_id,
            p.booking_id,
            p.payment_method,
            p.amount_paid,
            p.payment_date,
            p.reference_number,
            c.name AS customer_name,
            c.phone AS customer_phone,
            v.make + ' ' + v.model AS vehicle
        FROM Payment p
        INNER JOIN Service_Booking sb ON p.booking_id = sb.booking_id
        INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
        INNER JOIN Customer c ON v.customer_id = c.customer_id
        ORDER BY p.payment_date DESC
    """
    results = execute_query(query)
    return jsonify(results if results else [])

@bp.route('/cash-card-stats', methods=['GET'])
def get_cash_card_stats():
    """Get cash vs card statistics"""
    query = """
        SELECT 
            CASE 
                WHEN payment_method = 'Cash' THEN 'Cash'
                WHEN payment_method LIKE '%Card%' THEN 'Card'
                ELSE 'Other'
            END AS payment_type,
            COUNT(*) AS transaction_count,
            ISNULL(SUM(amount_paid), 0) AS total_amount
        FROM Payment 
        GROUP BY CASE 
            WHEN payment_method = 'Cash' THEN 'Cash'
            WHEN payment_method LIKE '%Card%' THEN 'Card'
            ELSE 'Other'
        END
    """
    results = execute_query(query)
    return jsonify(results if results else [])