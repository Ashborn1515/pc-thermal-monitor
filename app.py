from PySide6.QtCore import QFile, QTimer, QUrl
from PySide6.QtWidgets import QApplication, QMenu
from PySide6.QtUiTools import QUiLoader
from PySide6.QtGui import QDesktopServices
import sqlite3 as sql3
import subprocess
import sys


# Start the background logger with piped stdin so we can signal shutdown on exit.
backend = subprocess.Popen([sys.executable, "base.py"],stdin=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)

try:
    # Consecutive database read failures before exiting.
    pass_count = 0
    app =  QApplication()

    loader = QUiLoader()
    file = QFile("app.ui")
    file.open(QFile.ReadOnly)

    window = loader.load(file)
    file.close()

    # Poll the latest reading from SQLite to refresh the UI.
    def fetch_data():
        global pass_count

        try:
            conn = sql3.connect("data.db")
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM logs ORDER BY id DESC LIMIT 1")
            row = cursor.fetchone()
            conn.close()

            if row:
                window.TempValue.setText(str(row[3]))
                window.StatusValue.setText(str(row[2]))
                window.FanspeedValue.setValue(row[4])
                pass_count = 0
            else:
                window.TempValue.setText("Waiting for data...")
                window.StatusValue.setText("Waiting for data...")
                pass_count += 0
        except Exception as error:
            pass_count += 1

            # Exit after 10 consecutive database failures.
            if pass_count >= 10:
                print(f"Unable to fatch data, exiting program {error}")
                app.exit()
                sys.exit(1)
            pass

    # Open the CSV log file in the system's default viewer.
    def logs():
        QDesktopServices.openUrl(QUrl.fromLocalFile("data.csv"))

    # Refresh the UI every 2 seconds.
    timer = QTimer()
    timer.timeout.connect(fetch_data)
    timer.start(2000)

    action = window.findChild(QMenu, "menuLOGS")
    action.aboutToShow.connect(logs)

    window.show()
    app.exec()
except Exception as e:
    print(e)

# Close stdin to trigger a clean shutdown in base.py.
finally:
    backend.stdin.close()
