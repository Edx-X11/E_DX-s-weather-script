import os
import requests
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QListWidget, QListWidgetItem, QWidget

class WeatherCheckerApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.api_key = os.environ.get("OPENWEATHERMAP_API_KEY")
        if not self.api_key:
            QMessageBox.critical(self, "Error", "OPENWEATHERMAP_API_KEY environment variable is not set.")
            sys.exit(1)

        self.locations = []
        self.locations_file = "locations.txt"
        if os.path.exists(self.locations_file):
            with open(self.locations_file, "r") as file:
                self.locations = [line.strip() for line in file]

        self.setWindowTitle("Weather Checker")
        self.setGeometry(100, 100, 400, 300)

        layout = QVBoxLayout()

        self.location_input = QLineEdit()
        self.add_button = QPushButton("Add Location")
        self.add_button.clicked.connect(self.add_location)
        layout.addWidget(self.location_input)
        layout.addWidget(self.add_button)

        self.location_list = QListWidget()
        for location in self.locations:
            self.location_list.addItem(QListWidgetItem(location))
        layout.addWidget(self.location_list)

        self.check_button = QPushButton("Check Weather")
        self.check_button.clicked.connect(self.check_weather)
        layout.addWidget(self.check_button)

        self.result_label = QLabel()
        layout.addWidget(self.result_label)

        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

    def add_location(self):
        new_location = self.location_input.text()
        if new_location:
            self.locations.append(new_location)
            with open(self.locations_file, "a") as file:
                file.write(new_location + "\n")
            self.location_list.addItem(QListWidgetItem(new_location))
            self.location_input.clear()

    def check_weather(self):
        selected_item = self.location_list.currentItem()
        if selected_item:
            chosen_location = selected_item.text()
            weather_data = self.get_weather_data(chosen_location)
            if weather_data:
                weather_description = weather_data["weather"][0]["description"]
                temperature = weather_data["main"]["temp"]
                self.result_label.setText(f"Current weather in {chosen_location}: {weather_description}, Temperature: {temperature}°C")
            else:
                self.result_label.setText("Error fetching weather data. Please try again later.")

    def get_weather_data(self, location):
        url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={self.api_key}&units=metric"
        response = requests.get(url)
        data = response.json()
        return data

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WeatherCheckerApp()
    window.show()
    sys.exit(app.exec_())