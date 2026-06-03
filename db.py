import pyodbc

def get_connection():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=DESKTOP-GARPL05;"
        "DATABASE=TaskManagerDB;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
