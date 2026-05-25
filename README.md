_ctx: codexhaven

# Matatu Owners and Drivers Association Portal

The Matatu Portal is a specialized, offline-first software suite designed for the Kenyan public transport sector. It leverages local SQLite persistence for Android/Termux environments, providing matatu owners and crew with robust management tools while maintaining audit transparency.

## Architecture

The system is modular, built for performance and reliability in resource-constrained environments.

### Core Modules

* compliance.py: NTSA/PSV documentation tracking. Monitors expiry dates and maintains compliance records for vehicles and drivers to ensure legal operations.
* drivers.py: Crew management system. Handles registration of drivers, licensing verification, and real-time vehicle-to-driver assignments.
* collections.py: Daily revenue management. Records shift collections and integrates with M-Pesa APIs for automated transaction reconciliation.
* sacco.py: Sacco membership and financial reporting. Calculates monthly net revenue shares by automatically deducting Sacco fees from collected revenue.

## Data Persistence

* Database: SQLite (matatu.db)
* Storage Path: /data/data/com.termux/files/home/matatu.db

## Key Functions

### Compliance
* check_document_expiry(doc_id: str) -> str: Identifies documents approaching or past expiry.
* update_compliance_record(doc_id: str, new_expiry: str) -> bool: Maintains accurate record-keeping for vehicle/driver documentation.

### Crew
* register_crew(name: str, license: str) -> int: Registers new personnel into the system.
* assign_vehicle(driver_id: int, plate: str) -> bool: Updates active assignments on the fleet.

### Collections
* report_shift_collection(plate: str, amount: int) -> bool: Persists daily cash/mobile revenue entries.
* reconcile_mpesa(transaction_id: str) -> str: Validates transaction status against the Safaricom M-Pesa API.

### Sacco Financials
* calculate_revenue_share(plate: str) -> int: Automates the net income distribution calculation based on current monthly performance.
* get_sacco_member_details(member_id: str) -> str: Retrieves detailed membership records for Sacco participants.

## Prerequisites

* Environment: Termux on Android (aarch64).
* Dependencies: sqlite3 and curl.
* Authentication: Ensure .mpesa_token is present at /data/data/com.termux/files/home/.mpesa_token for reconciliation services.
