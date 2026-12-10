import os
import requests
import json

def is_command_available(command):
    return any(os.access(os.path.join(path, command), os.X_OK) for path in os.environ["PATH"].split(os.pathsep))

def get_weather_data(location, api_key):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
    response = requests.get(url)
    data = response.json()
    return data

def main():
    print("Welcome to Weather Checker!")
    print("---------------------------")

    if not is_command_available("jq"):
        print("Error: 'jq' is required but not installed. Please install it.")
        return

    api_key = os.environ.get("OPENWEATHERMAP_API_KEY")
    if not api_key:
        print("Error: OPENWEATHERMAP_API_KEY environment variable is not set. Please set your API key.")
        return

    locations = []
    locations_file = "locations.txt"
    if os.path.exists(locations_file):
        with open(locations_file, "r") as file:
            locations = [line.strip() for line in file]

    print("Do you want to add a new location or choose from existing locations?")
    print("1. Add a new location")
    print("2. Choose from existing locations")

    choice = input("Enter your choice (1/2): ")

    if choice == "1":
        new_location = input("Enter the new location: ")
        locations.append(new_location)
        with open(locations_file, "a") as file:
            file.write(new_location + "\n")
    elif choice == "2":
        print("Existing locations:")
        for index, location in enumerate(locations, start=1):
            print(f"{index}. {location}")

        location_choice = int(input("Enter the number of the location you want to choose: ")) - 1
        chosen_location = locations[location_choice]

        weather_data = get_weather_data(chosen_location, api_key)
        if "weather" in weather_data and "main" in weather_data:
            weather_description = weather_data["weather"][0]["description"]
            temperature = weather_data["main"]["temp"]
            print(f"Current weather in {chosen_location}: {weather_description}, Temperature: {temperature}°C")
        else:
            print("Error fetching weather data. Please try again later.")
    else:
        print("Invalid choice. Exiting.")

    print("Thanks for using Weather Checker!")

if __name__ == "__main__":
    main()
#egg122