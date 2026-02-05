import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from db import test_connection, execute_query

def check_tables():
    """Check if all tables exist"""
    query = """
        SELECT TABLE_NAME 
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_NAME
    """
    tables = execute_query(query)
    
    print("\n📊 Tables in database:")
    if tables:
        for table in tables:
            print(f"  ✅ {table['TABLE_NAME']}")
    else:
        print("  ❌ No tables found")
    
    return tables

def check_data():
    """Check data counts"""
    tables = ['Customer', 'Vehicle', 'Service_Booking', 'Mechanic', 'Service_Type', 'Payment']
    
    print("\n📈 Data counts:")
    for table in tables:
        query = f"SELECT COUNT(*) AS count FROM {table}"
        result = execute_query(query)
        if result:
            print(f"  {table}: {result[0]['count']} records")

if __name__ == '__main__':
    print("🔍 Checking database connection and structure...")
    
    if test_connection():
        check_tables()
        check_data()
    else:
        print("\n❌ Cannot check database - connection failed")