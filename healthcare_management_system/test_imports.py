try:
    from database.db_connection import DatabaseConnection
    from modules.patients import PatientModule
    print("All imports work correctly!")
except ImportError as e:
    print(f"Import failed: {e}")