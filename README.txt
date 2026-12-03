STUDENT ATTENDANCE MANAGEMENT SYSTEM
Group: Shivam Bisht, Prithvi, Neeraj

WHAT IT IS
A small Python web application for one class.
  Backend  : main.py (Python's built-in http.server, no installs needed)
  Frontend : index.html (HTML + CSS + JavaScript, opens in the browser)
  Storage  : attendance_data.json (local JSON file)

HOW TO RUN
1. Install Python 3 (3.8 or newer). No extra libraries are required.
2. Open a terminal in this folder (Attendance_Project).
3. Run:   python main.py      (or  python3 main.py)
4. Open your browser at:  http://localhost:8000
5. Press Ctrl+C in the terminal to stop.

HOW TO USE
1. Students tab         : add students (name + unique roll number).
2. Mark attendance tab  : pick a date, choose Present/Absent, click Save.
3. Daily record tab     : view attendance for any saved date.
4. Summary tab          : attended / held and percentage for each student.
5. Low attendance tab   : students below 75%.

RULES
- Roll numbers must be unique.
- One attendance entry per date.
- Only dates with saved attendance count as classes held.
- Low attendance threshold = 75%.

FILES
main.py               backend: JSON load/save, features, web server
index.html            frontend page
attendance_data.json  saved data (keep it with the code)
README.txt            this file
