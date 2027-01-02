import os
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
LOCATIONS_FILE = os.path.join(HERE, "locations.txt")
API_KEY_FILE = os.path.join(HERE, "api_key.txt")
API_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_api_key():
    """The key comes from OPENWEATHERMAP_API_KEY, or from api_key.txt next to this script."""
    key = os.environ.get("OPENWEATHERMAP_API_KEY", "").strip()
    if not key and os.path.exists(API_KEY_FILE):
        with open(API_KEY_FILE, encoding="utf-8-sig") as f:
            key = f.read().strip()
    return key


def load_locations():
    if not os.path.exists(LOCATIONS_FILE):
        return []
    with open(LOCATIONS_FILE, encoding="utf-8", errors="replace") as f:
        return [line.strip() for line in f if line.strip()]


def save_location(location):
    with open(LOCATIONS_FILE, "a", encoding="utf-8") as f:
        f.write(location + "\n")


def get_weather_data(location, api_key):
    """Returns (description, temperature) or raises RuntimeError with a readable message."""
    try:
        # params= encodes spaces and commas, e.g. "New York,US"
        response = requests.get(API_URL, params={"q": location, "appid": api_key, "units": "metric"}, timeout=10)
        data = response.json()
    except (requests.RequestException, ValueError) as e:
        raise RuntimeError(f"Couldn't reach OpenWeatherMap: {e}")
    if response.status_code != 200 or "weather" not in data or "main" not in data:
        raise RuntimeError(data.get("message", f"HTTP {response.status_code}") if isinstance(data, dict) else "bad reply")
    return data["weather"][0]["description"], data["main"]["temp"]


def show_weather(location, api_key):
    try:
        description, temperature = get_weather_data(location, api_key)
        print(f"Current weather in {location}: {description}, Temperature: {temperature}°C")
        return True
    except RuntimeError as e:
        print(f"Error fetching weather for {location}: {e}")
        return False


def main():
    print("Welcome to Weather Checker!")
    print("---------------------------")

    api_key = get_api_key()
    if not api_key:
        print("Error: no API key. Set OPENWEATHERMAP_API_KEY, or put your key in", API_KEY_FILE)
        return

    locations = load_locations()

    print("Do you want to add a new location or choose from existing locations?")
    print("1. Add a new location")
    print("2. Choose from existing locations")
    choice = input("Enter your choice (1/2): ").strip()

    if choice == "1":
        new_location = input("Enter the new location: ").strip()
        if not new_location:
            print("No location entered.")
        else:
            # Only remember places OpenWeatherMap actually knows
            if show_weather(new_location, api_key) and new_location not in locations:
                save_location(new_location)
    elif choice == "2":
        if not locations:
            print("No saved locations yet. Choose 1 to add one.")
        else:
            print("Existing locations:")
            for index, location in enumerate(locations, start=1):
                print(f"{index}. {location}")
            pick = input("Enter the number of the location you want to choose: ").strip()
            if pick.isdigit() and 1 <= int(pick) <= len(locations):
                show_weather(locations[int(pick) - 1], api_key)
            else:
                print("That isn't one of the listed numbers.")
    else:
        print("Invalid choice. Exiting.")

    print("Thanks for using Weather Checker!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
#egg122
