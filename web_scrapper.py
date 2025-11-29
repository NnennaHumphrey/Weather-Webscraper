import requests
import json
import csv
from datetime import datetime
from collections import defaultdict

class WeatherDataAnalyzer:
    def __init__(self):
        self.base_url = "https://api.open-meteo.com/v1/forecast"
        self.data = []
        self.cities = {
            'London': {'lat': 51.5074, 'lon': -0.1278},
            'New York': {'lat': 40.7128, 'lon': -74.0060},
            'Tokyo': {'lat': 35.6762, 'lon': 139.6503},
            'Sydney': {'lat': -33.8688, 'lon': 151.2093},
            'Paris': {'lat': 48.8566, 'lon': 2.3522}
        }

    def fetch_weather_data(self, city):
        if city not in self.cities:
            raise ValueError(f"City {city} not found in database")
        coords = self.cities[city]
        params = {
            'latitude': coords['lat'],
            'longitude': coords['lon'],
            'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m',
            'hourly': 'temperature_2m,relative_humidity_2m',
            'timezone': 'auto'
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            current = data.get('current', {})
            weather_info = {
                'city': city,
                'latitude': coords['lat'],
                'longitude': coords['lon'],
                'timestamp': current.get('time', datetime.now().isoformat()),
                'temperature': current.get('temperature_2m'),
                'humidity': current.get('relative_humidity_2m'),
                'wind_speed': current.get('wind_speed_10m'),
                'hourly_temps': data.get('hourly', {}).get('temperature_2m', [])[:24]
            }

            self.data.append(weather_info)
            return weather_info

        except requests.exceptions.RequestException as e:
            print(f"Error fetching data for {city}: {e}")
            return None

    def fetch_all_cities(self):
        print("Fetching weather data for all cities...")
        for city in self.cities:
            print(f"  Fetching {city}...", end=" ")
            result = self.fetch_weather_data(city)
            if result:
                print("✓")
            else:
                print("✗")
        print(f"Successfully fetched data for {len(self.data)} cities\n")

    def get_temperature_stats(self):
        if not self.data:
            return None
        temps = [d['temperature'] for d in self.data if d['temperature'] is not None]
        if not temps:
            return None
            return {
            'average': round(sum(temps) / len(temps), 2),
            'max': max(temps),
            'min': min(temps),
            'range': round(max(temps) - min(temps), 2)
        }

    def find_extremes(self):
        if not self.data:
            return None

        valid_data = [d for d in self.data if d['temperature'] is not None]

        if not valid_data:
            return None

        hottest = max(valid_data, key=lambda x: x['temperature'])
        coldest = min(valid_data, key=lambda x: x['temperature'])
        windiest = max(valid_data, key=lambda x: x['wind_speed'] or 0)

        return {
            'hottest': {'city': hottest['city'], 'temp': hottest['temperature']},
            'coldest': {'city': coldest['city'], 'temp': coldest['temperature']},
            'windiest': {'city': windiest['city'], 'wind': windiest['wind_speed']}
        }

    def generate_report(self):
        if not self.data:
            return "No data available. Please fetch data first."

        report = "\n" + "=" * 60 + "\n"
        report += "WEATHER DATA ANALYSIS REPORT\n"
        report += "=" * 60 + "\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += f"Cities Analyzed: {len(self.data)}\n\n"

        report += "CURRENT CONDITIONS BY CITY:\n"
        report += "-" * 60 + "\n"
        for entry in self.data:
            report += f"\n{entry['city']}:\n"
            report += f"  Temperature: {entry['temperature']}°C\n"
            report += f"  Humidity: {entry['humidity']}%\n"
            report += f"  Wind Speed: {entry['wind_speed']} km/h\n"

        stats = self.get_temperature_stats()
        if stats:
            report += "\n" + "=" * 60 + "\n"
            report += "TEMPERATURE STATISTICS:\n"
            report += "-" * 60 + "\n"
            report += f"  Average Temperature: {stats['average']}°C\n"
            report += f"  Highest Temperature: {stats['max']}°C\n"
            report += f"  Lowest Temperature: {stats['min']}°C\n"
            report += f"  Temperature Range: {stats['range']}°C\n"

        extremes = self.find_extremes()
        if extremes:
            report += "\n" + "=" * 60 + "\n"
            report += "EXTREME CONDITIONS:\n"
            report += "-" * 60 + "\n"
            report += f"  Hottest City: {extremes['hottest']['city']} "
            report += f"({extremes['hottest']['temp']}°C)\n"
            report += f"  Coldest City: {extremes['coldest']['city']} "
            report += f"({extremes['coldest']['temp']}°C)\n"
            report += f"  Windiest City: {extremes['windiest']['city']} "
            report += f"({extremes['windiest']['wind']} km/h)\n"

        report += "=" * 60 + "\n"
        return report

    def save_to_json(self, filename='weather_data.json'):
        with open(filename, 'w') as f:
            json.dump(self.data, f, indent=2)
        print(f"Data saved to {filename}")

    def save_to_csv(self, filename='weather_data.csv'):
        if not self.data:
            print("No data to save")
            return

        with open(filename, 'w', newline='') as f:
            fieldnames = ['city', 'timestamp', 'temperature', 'humidity', 'wind_speed']
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            for entry in self.data:
                writer.writerow({
                    'city': entry['city'],
                    'timestamp': entry['timestamp'],
                    'temperature': entry['temperature'],
                    'humidity': entry['humidity'],
                    'wind_speed': entry['wind_speed']
                })
        print(f"Data saved to {filename}")

    def compare_cities(self, city1, city2):
        data1 = next((d for d in self.data if d['city'] == city1), None)
        data2 = next((d for d in self.data if d['city'] == city2), None)

        if not data1 or not data2:
            return "One or both cities not found in data"

        comparison = f"\nComparing {city1} vs {city2}:\n"
        comparison += "-" * 40 + "\n"

        temp_diff = data1['temperature'] - data2['temperature']
        comparison += f"Temperature: {data1['temperature']}°C vs {data2['temperature']}°C "
        comparison += f"(Difference: {abs(temp_diff):.1f}°C)\n"

        humid_diff = data1['humidity'] - data2['humidity']
        comparison += f"Humidity: {data1['humidity']}% vs {data2['humidity']}% "
        comparison += f"(Difference: {abs(humid_diff):.1f}%)\n"

        wind_diff = data1['wind_speed'] - data2['wind_speed']
        comparison += f"Wind Speed: {data1['wind_speed']} vs {data2['wind_speed']} km/h "
        comparison += f"(Difference: {abs(wind_diff):.1f} km/h)\n"

        return comparison


def main():
    analyzer = WeatherDataAnalyzer()

    print("Weather Data Scraper and Analyzer")
    print("=" * 60)

    while True:
        print("\n1. Fetch Weather for All Cities")
        print("2. Fetch Weather for Specific City")
        print("3. Generate Analysis Report")
        print("4. Compare Two Cities")
        print("5. Save Data to JSON")
        print("6. Save Data to CSV")
        print("7. Exit")

        choice = input("\nEnter choice (1-7): ").strip()

        if choice == '1':
            analyzer.fetch_all_cities()

        elif choice == '2':
            print("\nAvailable cities:", ', '.join(analyzer.cities.keys()))
            city = input("Enter city name: ").strip()
            result = analyzer.fetch_weather_data(city)
            if result:
                print(f"\n{city}: {result['temperature']}°C, "
                      f"{result['humidity']}% humidity, "
                      f"{result['wind_speed']} km/h wind")

        elif choice == '3':
            print(analyzer.generate_report())

        elif choice == '4':
            print("\nAvailable cities:", ', '.join(analyzer.cities.keys()))
            city1 = input("Enter first city: ").strip()
            city2 = input("Enter second city: ").strip()
            print(analyzer.compare_cities(city1, city2))

        elif choice == '5':
            filename = input("Enter filename (or press Enter for 'weather_data.json'): ").strip()
            analyzer.save_to_json(filename if filename else 'weather_data.json')

        elif choice == '6':
            filename = input("Enter filename (or press Enter for 'weather_data.csv'): ").strip()
            analyzer.save_to_csv(filename if filename else 'weather_data.csv')

        elif choice == '7':
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()