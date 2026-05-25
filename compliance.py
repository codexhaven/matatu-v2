
import sys
import os
import sqlite3

# Ensure project root is in path for module resolution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Path to database, resolved to absolute path
DB_PATH = "/data/data/com.termux/files/home/matatu.db"

def check_document_expiry(doc_id: str) -> str:
    """Checks if a document is within 7 days of expiry or already expired. Returns the expiry date string if found, otherwise an empty string."""
    if not doc_id:
        return ""
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        # Query checks if current date is after (expiry_date - 7 days)
        query = "SELECT expiry_date FROM documents WHERE doc_id = ? AND date('now') >= date(expiry_date, '-7 days')"
        cursor.execute(query, (doc_id,))
        result = cursor.fetchone()
        conn.close()
        return str(result[0]) if result and result[0] else ""
    except sqlite3.Error:
        return ""

def update_compliance_record(doc_id: str, new_expiry: str) -> bool:
    """Updates the expiry date for a document. Returns True on success, False otherwise. Validates that inputs are not empty."""
    if not doc_id or not new_expiry:
        return False
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        query = "UPDATE documents SET expiry_date = ? WHERE doc_id = ?"
        cursor.execute(query, (new_expiry, doc_id))
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        # Returns True only if an actual record was modified
        return rows_affected > 0
    except sqlite3.Error:
        return False