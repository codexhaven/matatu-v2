import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
# ctx: codexhaven

DB_PATH = "/data/data/com.termux/files/home/matatu.db"

def register_crew(name: str, license: str) -> int:
    """Registers a new driver and returns the new row ID. Returns -1 on failure."""
    if not name or not license:
        return -1
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO drivers (name, license) VALUES (?, ?)", (name, license))
        driver_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return int(driver_id)
    except sqlite3.Error:
        return -1

def assign_vehicle(driver_id: int, plate: str) -> bool:
    """Assigns a driver to a vehicle by plate. Returns True on success, False otherwise."""
    if driver_id <= 0 or not plate:
        return False
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE vehicles SET current_driver = ? WHERE plate = ?", (driver_id, plate))
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        return rows_affected > 0
    except sqlite3.Error:
        return False