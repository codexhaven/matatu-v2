"""Matatu Portal — Web Interface"""
from flask import Flask, render_template_string, request, redirect
import sqlite3, os

DB = os.path.join(os.path.dirname(__file__), 'matatu.db')

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS drivers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, license TEXT, plate TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS collections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate TEXT, amount INTEGER, date TEXT DEFAULT (date('now')))''')
    c.execute('''CREATE TABLE IF NOT EXISTS compliance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doc_id TEXT, expiry TEXT)''')
    conn.commit()
    conn.close()

def get_drivers():
    conn = sqlite3.connect(DB)
    rows = conn.execute("SELECT * FROM drivers").fetchall()
    conn.close()
    return rows

def get_collections():
    conn = sqlite3.connect(DB)
    rows = conn.execute("SELECT * FROM collections ORDER BY date DESC").fetchall()
    conn.close()
    return rows

def get_total_today():
    conn = sqlite3.connect(DB)
    row = conn.execute("SELECT COALESCE(SUM(amount),0) FROM collections WHERE date=date('now')").fetchone()
    conn.close()
    return row[0]

app = Flask(__name__)
init_db()

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Matatu Portal</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Segoe UI', Arial, sans-serif; background: #f0f2f5; }
        .header { background: linear-gradient(135deg, #1a5276, #2e86c1); color: white; padding: 20px; text-align: center; }
        .header h1 { font-size: 1.5em; }
        .stats { display: flex; gap: 15px; padding: 15px; flex-wrap: wrap; justify-content: center; }
        .stat-card { background: white; padding: 15px 25px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center; min-width: 100px; }
        .stat-card .num { font-size: 2em; font-weight: bold; color: #2e86c1; }
        .stat-card .label { font-size: 0.8em; color: #666; }
        .tabs { display: flex; background: white; margin: 0 15px; border-radius: 8px 8px 0 0; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .tab { padding: 12px 20px; cursor: pointer; font-weight: 600; color: #666; border: none; background: none; font-size: 0.9em; }
        .tab.active { color: #2e86c1; border-bottom: 3px solid #2e86c1; }
        .content { background: white; margin: 0 15px 15px; padding: 20px; border-radius: 0 0 8px 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        table { width: 100%; border-collapse: collapse; }
        th { background: #f8f9fa; padding: 10px; text-align: left; font-size: 0.8em; text-transform: uppercase; color: #666; border-bottom: 2px solid #dee2e6; }
        td { padding: 10px; border-bottom: 1px solid #eee; }
        form { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 20px; }
        form input, form select { padding: 10px; border: 1px solid #ddd; border-radius: 5px; font-size: 0.9em; }
        form button { grid-column: span 2; padding: 12px; background: #2e86c1; color: white; border: none; border-radius: 5px; font-size: 1em; font-weight: bold; cursor: pointer; }
        @media (max-width: 600px) { form { grid-template-columns: 1fr; } form button { grid-column: span 1; } }
    </style>
</head>
<body>
    <div class="header"><h1>🚐 Matatu Owners & Drivers Portal</h1></div>
    <div class="stats">
        <div class="stat-card"><div class="num">{{ stats.drivers }}</div><div class="label">Drivers</div></div>
        <div class="stat-card"><div class="num">Ksh {{ stats.today }}</div><div class="label">Today</div></div>
    </div>
    <div class="tabs">
        <button class="tab active" onclick="showTab('drivers')">Drivers</button>
        <button class="tab" onclick="showTab('collections')">Collections</button>
    </div>
    <div class="content" id="drivers">
        <form method="POST" action="/add_driver">
            <input name="name" placeholder="Driver Name" required>
            <input name="license" placeholder="License" required>
            <input name="plate" placeholder="Plate Number">
            <button type="submit">Register Driver</button>
        </form>
        <table>
            <tr><th>ID</th><th>Name</th><th>License</th><th>Plate</th></tr>
            {% for d in drivers %}<tr><td>{{ d[0] }}</td><td>{{ d[1] }}</td><td>{{ d[2] }}</td><td>{{ d[3] or '-' }}</td></tr>{% endfor %}
        </table>
    </div>
    <div class="content" id="collections" style="display:none">
        <form method="POST" action="/add_collection">
            <input name="plate" placeholder="Plate Number" required>
            <input name="amount" placeholder="Amount (Ksh)" type="number" required>
            <button type="submit">Record Collection</button>
        </form>
        <table>
            <tr><th>Plate</th><th>Amount</th><th>Date</th></tr>
            {% for c in collections %}<tr><td>{{ c[1] }}</td><td>Ksh {{ c[2] }}</td><td>{{ c[3] }}</td></tr>{% endfor %}
        </table>
    </div>
    <script>
        function showTab(tab) {
            document.querySelectorAll('.content').forEach(c => c.style.display = 'none');
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.getElementById(tab).style.display = 'block';
            event.target.classList.add('active');
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML,
        stats={'drivers': len(get_drivers()), 'today': get_total_today()},
        drivers=get_drivers(),
        collections=get_collections()
    )

@app.route('/add_driver', methods=['POST'])
def add_driver():
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO drivers (name, license, plate) VALUES (?,?,?)",
                 (request.form['name'], request.form['license'], request.form.get('plate', '')))
    conn.commit(); conn.close()
    return redirect('/')

@app.route('/add_collection', methods=['POST'])
def add_collection():
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO collections (plate, amount) VALUES (?,?)",
                 (request.form['plate'], request.form['amount']))
    conn.commit(); conn.close()
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
