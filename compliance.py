import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
# ctx: codexhaven

def check_document_expiry(doc_id: str) -> str:
    """Checks if a document is within 7 days of expiry."""
    conn = sqlite3.connect("matatu.db")
    cursor = conn.cursor()
    query = "SELECT expiry_date FROM documents WHERE doc_id = ? AND date('now') > date(expiry_date, '-7 days')"
    cursor.execute(query, (doc_id,))
    result = cursor.fetchone()
    conn.close()
    return str(result[0]) if result else ""

def update_compliance_record(doc_id: str, new_expiry: str) -> bool:
    """Updates the expiry date for a specific document."""
    try:
        conn = sqlite3.connect("matatu.db")
        cursor = conn.cursor()
        query = "UPDATE documents SET expiry_date = ? WHERE doc_id = ?"
        cursor.execute(query, (new_expiry, doc_id))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False