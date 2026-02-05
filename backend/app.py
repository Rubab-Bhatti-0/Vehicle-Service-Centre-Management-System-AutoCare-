from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__, 
            static_folder='../static',
            template_folder='../templates')
CORS(app)

# Import and register blueprints
try:
    from routes.booking_routes import bp as booking_bp
    from routes.customer_routes import bp as customer_bp
    from routes.history_routes import bp as history_bp
    from routes.job_routes import bp as job_bp
    from routes.mechanic_routes import bp as mechanic_bp
    from routes.payment_routes import bp as payment_bp
    from routes.report_routes import bp as report_bp
    from routes.vehicle_routes import bp as vehicle_bp
    
    app.register_blueprint(booking_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(job_bp)
    app.register_blueprint(mechanic_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(vehicle_bp)
    
    print("✅ All blueprints registered successfully!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all route files exist and have proper imports")

@app.route('/')
def index():
    return render_template('index.html')

# Import db connection
from db import execute_query, get_db_connection

@app.route('/dashboard')
def dashboard():
    try:
        # Get dashboard statistics
        stats_query = """
            SELECT 
                (SELECT COUNT(*) FROM Customer) AS total_customers,
                (SELECT COUNT(*) FROM Vehicle) AS total_vehicles,
                (SELECT COUNT(*) FROM Service_Booking) AS total_bookings,
                (SELECT COUNT(*) FROM Mechanic) AS total_mechanics,
                (SELECT COUNT(*) FROM Service_Booking WHERE status = 'Pending') AS pending_bookings,
                (SELECT COUNT(*) FROM Service_Booking WHERE status = 'Completed') AS completed_bookings,
                (SELECT ISNULL(SUM(amount_paid), 0) FROM Payment) AS total_revenue
        """
        stats_result = execute_query(stats_query)
        stats = stats_result[0] if stats_result else {}
        
        # Recent Bookings
        bookings_query = """
            SELECT TOP 10
                sb.booking_id,
                sb.booking_date,
                sb.status,
                v.make + ' ' + v.model AS vehicle_info,
                c.name AS customer_name,
                st.service_name
            FROM Service_Booking sb
            INNER JOIN Vehicle v ON sb.vehicle_id = v.vehicle_id
            INNER JOIN Customer c ON v.customer_id = c.customer_id
            LEFT JOIN Service_Type st ON sb.service_type_id = st.service_type_id
            ORDER BY sb.booking_date DESC
        """
        recent_bookings = execute_query(bookings_query)
        
        # Top Customers
        customers_query = """
            SELECT TOP 5
                c.name,
                c.email,
                c.phone,
                COUNT(DISTINCT sb.booking_id) AS total_bookings,
                ISNULL(SUM(p.amount_paid), 0) AS total_spent
            FROM Customer c
            INNER JOIN Vehicle v ON c.customer_id = v.customer_id
            INNER JOIN Service_Booking sb ON v.vehicle_id = sb.vehicle_id
            LEFT JOIN Payment p ON sb.booking_id = p.booking_id
            WHERE sb.status = 'Completed'
            GROUP BY c.customer_id, c.name, c.email, c.phone
            ORDER BY total_spent DESC
        """
        top_customers = execute_query(customers_query)
        
        return render_template('dashboard.html', 
                             recent_bookings=recent_bookings or [],
                             top_customers=top_customers or [],
                             **stats)
                             
    except Exception as e:
        print(f"❌ Dashboard error: {e}")
        return render_template('dashboard.html', 
                             recent_bookings=[],
                             top_customers=[],
                             total_customers=0,
                             total_vehicles=0,
                             total_bookings=0,
                             total_mechanics=0,
                             pending_bookings=0,
                             completed_bookings=0,
                             total_revenue=0)

@app.route('/customers')
def customers_page():
    try:
        query = """
            SELECT 
                c.customer_id AS id,
                c.name,
                c.phone,
                c.email,
                c.address,
                COUNT(DISTINCT v.vehicle_id) AS vehicle_count,
                COUNT(sb.booking_id) AS total_bookings,
                'active' AS status
            FROM Customer c
            LEFT JOIN Vehicle v ON c.customer_id = v.customer_id
            LEFT JOIN Service_Booking sb ON v.vehicle_id = sb.vehicle_id
            GROUP BY c.customer_id, c.name, c.phone, c.email, c.address
            ORDER BY c.name
        """
        customers = execute_query(query)
        return render_template('customers.html', customers=customers or [])
    except Exception as e:
        print(f"❌ Customers page error: {e}")
        return render_template('customers.html', customers=[])

@app.route('/mechanics')
def mechanics_page():
    try:
        query = """
            SELECT 
                m.mechanic_id AS id,
                m.name,
                m.phone,
                m.salary AS hourly_rate,
                STRING_AGG(s.skill_name, ', ') AS skills,
                COUNT(sj.job_id) AS active_jobs,
                'active' AS status
            FROM Mechanic m
            LEFT JOIN Service_Job sj ON m.mechanic_id = sj.assigned_mechanic_id AND sj.job_status != 'Completed'
            LEFT JOIN Mechanic_Skill ms ON m.mechanic_id = ms.mechanic_id
            LEFT JOIN Skill s ON ms.skill_id = s.skill_id
            GROUP BY m.mechanic_id, m.name, m.phone, m.salary
            ORDER BY m.name
        """
        mechanics = execute_query(query)
        return render_template('mechanic.html', mechanics=mechanics or [])
    except Exception as e:
        print(f"❌ Mechanics page error: {e}")
        return render_template('mechanic.html', mechanics=[])

@app.route('/bookings')
def bookings_page():
    return render_template('bookings.html')

@app.route('/vehicles')
def vehicles_page():
    return render_template('vehicles.html')

@app.route('/jobs')
def jobs_page():
    return render_template('jobs.html')

@app.route('/payments')
def payments_page():
    return render_template('payments.html')

@app.route('/reports')
def reports_page():
    return render_template('reports.html')

if __name__ == '__main__':
    print("🚀 Starting Flask application...")
    print("📍 Server will run on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)