import subprocess
import webview
import time

# Start Django server
server = subprocess.Popen(["python", "manage.py", "runserver", "8000"])
time.sleep(5)

# Create window with custom icon
webview.create_window(
    "Student Learning Application",
    "http://127.0.0.1:8000/",
    width=1200,
    height=800,
)

webview.start()
server.terminate()
