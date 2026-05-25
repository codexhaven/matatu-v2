
import sys
import os
import sqlite3
import subprocess

# ctx: codexhaven
# Ensure project root is in path for module resolution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Path to database and token, resolved to absolute path
DB_PATH = "/data/data/com.termux/files/home/matatu.db"
TOKEN_PATH = "/data/data/com.termux/files/home/.mpesa_token"

def report_shift_collection(plate: str, amount: int) -> bool:
    """Registers a daily collection entry for a vehicle. Returns True on success, False otherwise."""
    if not isinstance(plate, str) or not plate.strip() or not isinstance(amount, int) or amount < 0:
        return False
    
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO collections (plate, amount, timestamp) VALUES (?, ?, datetime('now'))", (plate.strip(), amount))
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error:
        return False
    finally:
        if conn:
            conn.close()

def reconcile_mpesa(transaction_id: str) -> str:
    """Queries M-Pesa transaction status via curl. Returns response body or error string."""
    if not isinstance(transaction_id, str) or not transaction_id.strip() or not os.path.exists(TOKEN_PATH):
        return "Error: Invalid ID or missing token"
    
    try:
        with open(TOKEN_PATH, "r") as f:
            token = f.read().strip()
        
        if not token:
            return "Error: Empty token"

        url = "https://api.safaricom.co.ke/mpesa/transactionstatus/v1/query"
        # Executing as list for subprocess.run safety
        cmd = [
            "curl", "-s", "-X", "GET", url, 
            "-H", "Authorization: Bearer " + token,
            "-d", "TransactionId=" + transaction_id.strip()
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=30)
        return str(result.stdout)
    except (subprocess.SubprocessError, IOError, subprocess.TimeoutExpired):
        return "Error: Request failed"