
import sys
import os
import sqlite3

# ctx: codexhaven
# Ensure project root is in path for module resolution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Path to database, resolved to absolute path
DB_PATH = "/data/data/com.termux/files/home/matatu.db"

def calculate_revenue_share(plate: str) -> int:
    """
    Calculates the net revenue share for a vehicle for the current month.
    Subtracts sacco_fee from the sum of collections.
    Returns the net share (int) or 0 if no collections or database error.
    """
    if not plate or not isinstance(plate, str):
        return 0
        
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Calculate sum of collections minus sacco_fee for current month
        query = """
            SELECT (SUM(amount) - sacco_fee) 
            FROM collections 
            WHERE plate = ? 
            AND strftime('%m', timestamp) = strftime('%m', 'now')
            AND strftime('%Y', timestamp) = strftime('%Y', 'now')
        """
        cursor.execute(query, (plate,))
        result = cursor.fetchone()
        
        conn.close()
        
        # result[0] will be the net amount, or None if no collections found
        return int(result[0]) if result and result[0] is not None else 0
        
    except sqlite3.Error:
        return 0
    finally:
        if conn:
            conn.close()

def get_sacco_member_details(plate: str) -> dict:
    """
    Retrieves membership and fee details for a given vehicle plate.
    Returns a dictionary with 'member_name' and 'sacco_fee' or empty dict on failure.
    """
    if not plate:
        return {}
        
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        query = "SELECT member_name, sacco_fee FROM sacco_members WHERE plate = ?"
        cursor.execute(query, (plate,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return {"member_name": str(row[0]), "sacco_fee": int(row[1])}
        return {}
        
    except sqlite3.Error:
        return {}
    finally:
        if conn:
            conn.close()