import os
import sys
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QLabel, QLineEdit, QPushButton,
                             QMessageBox, QListWidget, QListWidgetItem, QWidget)

HERE = os.path.dirname(os.path.abspath(__file__))
LOCATIONS_FILE = os.path.join(HERE, "locations.txt")
API_KEY_FILE = os.path.join(HERE, "api_key.txt")
API_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_api_key():
    """The key comes from OPENWEATHERMAP_API_KEY, or from api_key.txt next to this script
    (handy when it's started from the app menu, where shell variables aren't set)."""
    key = os.environ.get("OPENWEATHERMAP_API_KEY", "").strip()
    if not key and os.path.exists(API_KEY_FILE):
        with open(API_KEY_FILE, encoding="utf-8-sig") as f:
            key = f.read().strip()
    return key


class WeatherCheckerApp(QMainWindow):
    def __init__(self, api_key):
        super().__init__()
        self.api_key = api_key

        self.locations = []
        if os.path.exists(LOCATIONS_FILE):
            with open(LOCATIONS_FILE, encoding="utf-8", errors="replace") as file:
                self.locations = [line.strip() for line in file if line.strip()]

        self.setWindowTitle("Weather Checker")
        self.setGeometry(100, 100, 400, 300)

        layout = QVBoxLayout()

        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("City, e.g. London or New York,US")
        self.location_input.returnPressed.connect(self.add_location)
        self.add_button = QPushButton("Add Location")
        self.add_button.clicked.connect(self.add_location)
        layout.addWidget(self.location_input)
        layout.addWidget(self.add_button)

        self.location_list = QListWidget()
        for location in self.locations:
            self.location_list.addItem(QListWidgetItem(location))
        self.location_list.itemDoubleClicked.connect(self.check_weather)
        layout.addWidget(self.location_list)

        self.check_button = QPushButton("Check Weather")
        self.check_button.clicked.connect(self.check_weather)
        layout.addWidget(self.check_button)

        self.result_label = QLabel()
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)

        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

    def add_location(self):
        new_location = self.location_input.text().strip()
        if not new_location:
            return
        if new_location not in self.locations:
            self.locations.append(new_location)
            with open(LOCATIONS_FILE, "a", encoding="utf-8") as file:
                file.write(new_location + "\n")
            self.location_list.addItem(QListWidgetItem(new_location))
        self.location_input.clear()

    def check_weather(self, *_):
        selected_item = self.location_list.currentItem()
        if not selected_item:
            self.result_label.setText("Pick a location from the list first.")
            return
        chosen_location = selected_item.text()
        self.result_label.setText(f"Checking {chosen_location}...")
        QApplication.processEvents()
        try:
            description, temperature = self.get_weather_data(chosen_location)
            self.result_label.setText(f"Current weather in {chosen_location}: {description}, Temperature: {temperature}°C")
        except RuntimeError as e:
            self.result_label.setText(f"Error fetching weather for {chosen_location}: {e}")

    def get_weather_data(self, location):
        try:
            response = requests.get(API_URL, params={"q": location, "appid": self.api_key, "units": "metric"},
                                    timeout=10)
            data = response.json()
        except (requests.RequestException, ValueError) as e:
            raise RuntimeError(f"couldn't reach OpenWeatherMap ({e})")
        if response.status_code != 200 or "weather" not in data or "main" not in data:
            raise RuntimeError(data.get("message", f"HTTP {response.status_code}") if isinstance(data, dict) else "bad reply")
        return data["weather"][0]["description"], data["main"]["temp"]


if __name__ == "__main__":
    app = QApplication(sys.argv)
    key = get_api_key()
    if not key:
        # Show the error before any window exists, then quit cleanly
        QMessageBox.critical(None, "Weather Checker",
                             "No OpenWeatherMap API key found.\n\nSet OPENWEATHERMAP_API_KEY, "
                             f"or put your key in:\n{API_KEY_FILE}")
        sys.exit(1)
    window = WeatherCheckerApp(key)
    window.show()
    sys.exit(app.exec_())
