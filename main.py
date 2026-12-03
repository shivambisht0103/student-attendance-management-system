"""
Student Attendance Management System
Backend: Python's built-in http.server (no installation needed)
Storage: one local JSON file (attendance_data.json)
Frontend: index.html (opened in the browser)

Run:  python main.py      then open  http://localhost:8000
"""

import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))  # folder containing main.py
DATA_FILE = os.path.join(BASE, "attendance_data.json")
THRESHOLD = 75  # low-attendance limit (%)
PORT = 8000


# ---------- JSON file handling ----------
def load_data():
    """Read saved data. If the file is missing, start with empty data."""
    if not os.path.exists(DATA_FILE):
        return {"students": [], "attendance": {}}
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {"students": [], "attendance": {}}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ---------- Feature functions ----------
def add_student(name, roll):
    name, roll = name.strip(), roll.strip()
    if not name or not roll:
        return False, "Name and roll number are required."
    data = load_data()
    for s in data["students"]:
        if s["roll"] == roll:
            return False, "Roll number " + roll + " already exists."
    data["students"].append({"name": name, "roll": roll})
    save_data(data)
    return True, "Student added."


def mark_attendance(date, records):
    """records looks like {"101": "P", "102": "A"}"""
    try:
        datetime.strptime(date, "%Y-%m-%d")  # check date format
    except ValueError:
        return False, "Invalid date."
    data = load_data()
    if not data["students"]:
        return False, "Add students first."
    if date in data["attendance"]:
        return False, "Attendance for " + date + " is already recorded."

    rolls = [s["roll"] for s in data["students"]]
    day = {}
    for roll in rolls:
        status = records.get(roll)
        if status not in ("P", "A"):
            return False, "Mark every student Present or Absent."
        day[roll] = status

    data["attendance"][date] = day
    save_data(data)
    return True, "Attendance saved for " + date + "."


def get_summary():
    data = load_data()
    held = len(data["attendance"])
    result = []
    for s in data["students"]:
        attended = 0
        for day in data["attendance"].values():
            if day.get(s["roll"]) == "P":
                attended += 1
        percent = round(attended / held * 100, 1) if held > 0 else 0
        result.append({
            "name": s["name"], "roll": s["roll"],
            "attended": attended, "held": held,
            "percent": percent, "low": held > 0 and percent < THRESHOLD,
        })
    return result


# ---------- Backend (web server) ----------
class Handler(BaseHTTPRequestHandler):

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path, _, query = self.path.partition("?")

        if path == "/":
            with open(os.path.join(BASE, "index.html"), "rb") as f:
                page = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(page)
        elif path == "/api/students":
            self.send_json(load_data()["students"])
        elif path == "/api/dates":
            self.send_json(sorted(load_data()["attendance"].keys()))
        elif path == "/api/attendance":
            date = query.replace("date=", "")
            data = load_data()
            day = data["attendance"].get(date)
            if day is None:
                self.send_json({"found": False})
            else:
                rows = [{"name": s["name"], "roll": s["roll"],
                         "status": day.get(s["roll"], "-")}
                        for s in data["students"]]
                self.send_json({"found": True, "rows": rows})
        elif path == "/api/summary":
            self.send_json(get_summary())
        else:
            self.send_json({"message": "Not found"}, 404)

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        try:
            body = json.loads(self.rfile.read(size))
        except json.JSONDecodeError:
            self.send_json({"ok": False, "message": "Bad input."}, 400)
            return

        if self.path == "/api/students":
            ok, msg = add_student(str(body.get("name", "")), str(body.get("roll", "")))
        elif self.path == "/api/attendance":
            ok, msg = mark_attendance(str(body.get("date", "")), body.get("records", {}))
        else:
            self.send_json({"message": "Not found"}, 404)
            return
        self.send_json({"ok": ok, "message": msg}, 200 if ok else 400)

    def log_message(self, *args):
        pass  # keep the terminal clean


if __name__ == "__main__":
    server = HTTPServer(("localhost", PORT), Handler)
    print("Attendance system running at http://localhost:%d" % PORT)
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
