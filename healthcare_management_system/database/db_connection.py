import mysql.connector
from mysql.connector import Error
import os

class DatabaseConnection:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            try:
                cls._instance.connection = mysql.connector.connect(
                    host='localhost',
                    user='root',  # Replace with your MySQL username
                    password='Shweta@1315',  # Replace with your MySQL password
                    database='healthcare_system'
                )
                print("Database connection established successfully")
                
                # Initialize database if not exists
                cls._instance.initialize_database()
                
            except Error as e:
                print(f"Error connecting to MySQL: {e}")
                cls._instance = None
        return cls._instance
    
    def initialize_database(self):
        """Create database and tables if they don't exist"""
        try:
            cursor = self.connection.cursor()
            
            # Check if database exists
            cursor.execute("SHOW DATABASES LIKE 'healthcare_system'")
            if not cursor.fetchone():
                # Read SQL file
                sql_path = os.path.join(os.path.dirname(__file__), 'healthcare_db.sql')
                with open(sql_path, 'r') as file:
                    sql_script = file.read()
                
                # Execute SQL script
                for result in cursor.execute(sql_script, multi=True):
                    if result.with_rows:
                        print(f"Executed: {result.statement}")
                self.connection.commit()
                print("Database initialized successfully")
            
            cursor.close()
        except Error as e:
            print(f"Error initializing database: {e}")
            self.connection.rollback()
    
    def get_connection(self):
        return self.connection
    
    def close_connection(self):
        if self.connection:
            self.connection.close()
            print("Database connection closed")
            DatabaseConnection._instance = None
    
    def execute_query(self, query, params=None, fetch=False):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            if fetch:
                result = cursor.fetchall()
                return result
            else:
                self.connection.commit()
                return cursor.rowcount
        except Error as e:
            print(f"Error executing query: {e}")
            self.connection.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
    
    def call_procedure(self, procedure_name, args=None, fetch=False):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.callproc(procedure_name, args or ())
            
            if fetch:
                results = []
                for result in cursor.stored_results():
                    results.extend(result.fetchall())
                return results
            else:
                self.connection.commit()
                return cursor.rowcount
        except Error as e:
            print(f"Error calling procedure {procedure_name}: {e}")
            self.connection.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()

# Singleton instance
db = DatabaseConnection()

# Test the connection
if __name__ == "__main__":
    try:
        db = DatabaseConnection()
        if db.get_connection():
            print("Database connection test successful!")
            db.close_connection()
    except Exception as e:
        print(f"Connection test failed: {e}")