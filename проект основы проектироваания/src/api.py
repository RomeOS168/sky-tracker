import time
import requests


class AeroAPI:
    """Класс для взаимодействия с API Nominatim и OpenSky Network."""

    def __init__(self) -> None:
        self.nominatim_url = "https://" + "nominatim.openstreetmap.org/search"
        self.opensky_url = "https://" + "opensky-network.org/api/states/all"
        self.headers = {"User-Agent": "SkyTrackerStudentApp/1.0"}

    def get_country_coordinates(self, country_name: str) -> dict | None:
        """
        Получает географические границы (bounding box) страны по её названию.
        """
        params = {
            "country": country_name,
            "format": "json",
            "limit": 1,
        }
        response = requests.get(
            self.nominatim_url, params=params, headers=self.headers, timeout=10
        )
        time.sleep(1)

        if response.status_code == 200 and response.json():
            data = response.json()[0]
            bbox = data.get("boundingbox")
            if bbox and len(bbox) == 4:
                return {
                    "name": country_name,
                    "min_lat": float(bbox[0]),
                    "max_lat": float(bbox[1]),
                    "min_lon": float(bbox[2]),
                    "max_lon": float(bbox[3]),
                }
        return None

    def get_aeroplanes_by_country(self, coords: dict) -> list[dict]:
        """
        Получает список самолетов, находящихся в воздушном пространстве
        по заданным координатам страны.
        """
        params = {
            "lamin": coords["min_lat"],
            "lamax": coords["max_lat"],
            "lomin": coords["min_lon"],
            "lomax": coords["max_lon"],
        }
        response = requests.get(self.opensky_url, params=params, timeout=15)

        aeroplanes = []
        if response.status_code == 200:
            data = response.json()
            states = data.get("states") or []
            for state in states:
                callsign = state[1].strip() if state[1] else "Unknown"
                velocity = state[9] if state[9] is not None else 0.0

                aeroplanes.append({
                    "icao24": state[0],
                    "callsign": callsign,
                    "origin_country": state[2],
                    "velocity": float(velocity),
                })
        return aeroplanes
