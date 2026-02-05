import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from db import execute_query

def insert_test_data():
    """Insert sample data for testing"""
    
    print("📝 Inserting test data...")
    
    # Insert Customers
    customers = [
        ("Ali Khan", "03001234567", "ali@email.com", "123 Street, Lahore"),
        ("Sara Ahmed", "03009876543", "sara@email.com", "456 Avenue, Karachi"),
        ("Hassan Ali", "03007654321", "hassan@email.com", "789 Road, Islamabad"),
    ]
    
    for name, phone, email, address in customers:
        query = "INSERT INTO Customer (name, phone, email, address) VALUES (?, ?, ?, ?)"
        execute_query(query, (name, phone, email, address), fetch=False)
    
    print("✅ Customers inserted")
    
    # Insert Service Types
    services = [
        ("Oil Change", 50.00),
        ("Brake Service", 150.00),
        ("Engine Tune-up", 200.00),
        ("Tire Rotation", 40.00),
        ("AC Service", 100.00),
    ]
    
    for service_name, price in services:
        query = "INSERT INTO Service_Type (service_name, base_price) VALUES (?, ?)"
        execute_query(query, (service_name, price), fetch=False)
    
    print("✅ Service types inserted")
    
    # Insert Mechanics
    mechanics = [
        ("Ahmed Mechanic", "03111111111", 50000),
        ("Bilal Technician", "03222222222", 45000),
        ("Usman Expert", "03333333333", 55000),
    ]
    
    for name, phone, salary in mechanics:
        query = "INSERT INTO Mechanic (name, phone, salary) VALUES (?, ?, ?)"
        execute_query(query, (name, phone, salary), fetch=False)
    
    print("✅ Mechanics inserted")
    
    # Insert Skills
    skills = [
        ("Engine Repair", "Expert in engine diagnostics and repair"),
        ("Brake Systems", "Specialist in brake repair and maintenance"),
        ("Electrical Systems", "Expert in vehicle electrical systems"),
    ]
    
    for skill_name, desc in skills:
        query = "INSERT INTO Skill (skill_name, description) VALUES (?, ?)"
        execute_query(query, (skill_name, desc), fetch=False)
    
    print("✅ Skills inserted")
    
    # Insert Vehicles
    vehicles = [
        (1, "Toyota", "Corolla", "ABC-123", 2020),
        (1, "Honda", "Civic", "XYZ-456", 2019),
        (2, "Suzuki", "Alto", "DEF-789", 2021),
        (3, "Toyota", "Camry", "GHI-012", 2022),
    ]
    
    for cust_id, make, model, reg, year in vehicles:
        query = "INSERT INTO Vehicle (customer_id, make, model, registration_no, year) VALUES (?, ?, ?, ?, ?)"
        execute_query(query, (cust_id, make, model, reg, year), fetch=False)
    
    print("✅ Vehicles inserted")
    
    print("\n🎉 Test data inserted successfully!")

if __name__ == '__main__':
    insert_test_data()