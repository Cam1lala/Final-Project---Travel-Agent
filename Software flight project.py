from datetime import datetime, timedelta
import flet as ft
import requests
import json


def main(page: ft.Page):

    page.title = "Velora Escape CO."
    page.scroll = ft.ScrollMode.AUTO

    trip_data = {}

    def create_trip_tab(trip_number):

        trip_list = []
        trip_data[trip_number] = trip_list

        country_input = ft.TextField(label="Country")
        result = ft.Text()

        # FLAG FIX
        flag = ft.Image(width=150, height=100, fit=ft.ImageFit.CONTAIN)

        client = ft.TextField(label="Client Name")
        days = ft.TextField(label="Days of Stay")

        start_date_text = ft.Text("No date selected")

        selected_date = {"value": None}

        trips = ft.Column()
        cost = ft.Text()

        # LOAD SAVED TRIPS
        try:
            with open(f"trip_{trip_number}.json", "r") as f:
                saved = json.load(f)
                trip_list.extend(saved["trips"])
                for trip in trip_list:
                    trips.controls.append(
                        ft.Text(
                            f"{trip['country']} | {trip['days']} days | Start: {trip['start_date']}"
                        )
                    )
        except:
            pass

        def date_changed(e):
            selected_date["value"] = e.control.value
            start_date_text.value = selected_date["value"].strftime("%d/%m/%Y")
            page.update()

        date_picker = ft.DatePicker(
            on_change=date_changed,
            first_date=datetime.today()
        )

        page.overlay.append(date_picker)

        def pick_date(e):
            page.open(date_picker)

        def search_country(e):

            url = f"https://restcountries.com/v3.1/name/{country_input.value}"
            r = requests.get(url)

            if r.status_code == 200:
                data = r.json()[0]

                currencies = ", ".join(data["currencies"].keys())
                languages = ", ".join(data["languages"].values())

                # FLAG FIX
                flag.src = data["flags"]["png"]
                flag.update()

                lat = data["latlng"][0]
                lon = data["latlng"][1]

                weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
                weather_r = requests.get(weather_url)

                temperature = "Unknown"

                if weather_r.status_code == 200:
                    weather_data = weather_r.json()
                    temperature = weather_data["current_weather"]["temperature"]

                local_time = datetime.utcnow().strftime("%H:%M UTC")

                region = data["region"]

                visa_info = "Visa requirements vary"

                if region == "Europe":
                    visa_info = "Schengen visa may be required"
                elif region == "Americas":
                    visa_info = "Visa often not required for short stays"
                elif region == "Asia":
                    visa_info = "Visa requirements depend on nationality"

                result.value = (
                    f"Official Name: {data['name']['official']}\n"
                    f"Capital: {data['capital'][0]}\n"
                    f"Region: {data['region']}\n"
                    f"Subregion: {data['subregion']}\n"
                    f"Population: {data['population']}\n"
                    f"Currency: {currencies}\n"
                    f"Languages: {languages}\n"
                    f"Temperature: {temperature}°C\n"
                    f"Local Time: {local_time}\n"
                    f"Visa Info: {visa_info}\n"
                    f"Country Code: {data['cca2']}\n"
                    f"Coordinates: {data['latlng']}"
                )
            else:
                result.value = "Country not found."

            page.update()

        def add_country(e):

            if country_input.value == "" or days.value == "":
                result.value = "Enter country and days."
                page.update()
                return

            if selected_date["value"] is None:
                result.value = "Select a start date."
                page.update()
                return

            try:
                stay_days = int(days.value)
            except:
                result.value = "Days must be a number."
                page.update()
                return

            start_date = selected_date["value"]
            end_date = start_date + timedelta(days=stay_days)

            for trip in trip_list:

                existing_start = datetime.strptime(trip["start_date"], "%d/%m/%Y")
                existing_end = existing_start + timedelta(days=trip["days"])

                if start_date < existing_end and end_date > existing_start:
                    result.value = "Dates overlap with another country!"
                    page.update()
                    return

            trip = {
                "country": country_input.value,
                "days": stay_days,
                "start_date": start_date.strftime("%d/%m/%Y")
            }

            trip_list.append(trip)

            trips.controls.append(
                ft.Text(
                    f"{trip['country']} | {trip['days']} days | Start: {trip['start_date']}"
                )
            )

            country_input.value = ""
            days.value = ""
            start_date_text.value = "No date selected"
            selected_date["value"] = None

            page.update()

        def calculate_cost(e):

            total_days = sum(t["days"] for t in trip_list)

            total = (total_days * 120) + (len(trip_list) * 100) + 50

            cost.value = f"Total Cost: ${total}"
            page.update()

        def save_trip(e):

            data = {
                "client": client.value,
                "trip_number": trip_number,
                "trips": trip_list
            }

            with open(f"trip_{trip_number}.json", "w") as f:
                json.dump(data, f)

            cost.value = "Trip saved!"
            page.update()

        content = ft.Column([
            ft.Text(f"Trip {trip_number}", size=22, weight="bold"),

            ft.Text("Search Country"),
            country_input,
            ft.ElevatedButton("Search", on_click=search_country),
            flag,
            result,

            ft.Divider(),

            ft.Text("Create Trip"),
            client,
            days,

            ft.Row([
                ft.ElevatedButton("Pick Start Date", on_click=pick_date),
                start_date_text
            ]),

            ft.ElevatedButton("Add Country", on_click=add_country),

            ft.Text("Trip Countries"),
            trips,

            ft.ElevatedButton("Calculate Cost", on_click=calculate_cost),
            cost,

            ft.ElevatedButton("Save Trip", on_click=save_trip)
        ])

        return ft.Tab(text=f"Trip {trip_number}", content=content)

    tabs = ft.Tabs(tabs=[])

    trip_count = 1
    tabs.tabs.append(create_trip_tab(trip_count))

    def new_trip(e):
        nonlocal trip_count
        trip_count += 1
        tabs.tabs.append(create_trip_tab(trip_count))
        tabs.update()

    page.add(
        ft.Row([
            ft.Text("Velora Escape CO. Planner", size=30, weight="bold"),
            ft.ElevatedButton("New Trip", on_click=new_trip)
        ]),
        tabs
    )

ft.app(target=main)