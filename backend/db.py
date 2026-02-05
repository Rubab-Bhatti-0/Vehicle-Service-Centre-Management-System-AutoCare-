# db.py - Clean & Final Version
import pyodbc
import os
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.connection = None
        
        # Store connection info in a dictionary
        self.config = {
            "server": os.getenv("DB_SERVER", "HASSAN\\MSSQLSERVER01"),
            "database": os.getenv("DB_NAME", "auto_system_management"),
            "driver": "{ODBC Driver 17 for SQL Server}",
            "trusted": "yes"
        }
        
        self.connect()

    def connect(self):
        """Establish a SQL Server trusted connection"""
        try:
            conn_str = (
                f"DRIVER={self.config['driver']};"
                f"SERVER={self.config['server']};"
                f"DATABASE={self.config['database']};"
                f"Trusted_Connection={self.config['trusted']};"
            )

            print(f"🔗 Connecting to: {self.config['server']} → {self.config['database']}")
            self.connection = pyodbc.connect(conn_str)
            print("✅ Connected to SQL Server successfully!")

            # Quick DB & Server identity check
            cursor = self.connection.cursor()
            cursor.execute("SELECT DB_NAME() AS db, @@SERVERNAME AS server")
            result = cursor.fetchone()
            print(f"📊 Connected to Database: {result.db} | Server: {result.server}")

        except pyodbc.Error as e:
            print(f"❌ SQL Connection Error: {e}")
            print("\n🔧 Fix Checklist:")
            print("1. SQL Server is running")
            print("2. Database exists")
            print("3. Windows Authentication is enabled")
            self.connection = None

    def query(self, sql, params=None, fetch=True):
        """Execute SQL queries safely"""
        if self.connection is None:
            print("❌ No database connection.")
            return None

        try:
            cursor = self.connection.cursor()

            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            if fetch:
                columns = [col[0] for col in cursor.description] if cursor.description else []
                rows = cursor.fetchall()
                return [dict(zip(columns, row)) for row in rows]
            else:
                self.connection.commit()
                return True

        except Exception as e:
            print(f"❌ Query Error: {e}")
            if not fetch:
                self.connection.rollback()
            return None

        finally:
            cursor.close()

# Global database instance
db = Database()

# Helper wrappers
def execute_query(query, params=None, fetch=True):
    return db.query(query, params=params, fetch=fetch)

def get_db_connection():
    return db.connection

def test_connection():
    if db.connection:
        print("✅ Connection test successful!")
        return True
    print("❌ Connection test failed!")
    return False