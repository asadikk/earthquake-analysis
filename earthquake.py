import csv
import math
from datetime import datetime, timedelta

import pandas as pd


class Earthquake:
    def __init__(
            self,
            id: str,
            impact_magnitude: float,
            impact_significance: int,
            location_depth: float,
            location_distance: float,
            location_latitude: float,
            location_longitude: float,
            location_name: str,
            time_full: str
    ) -> None:
        self.id = id
        self.impact_magnitude = impact_magnitude
        self.impact_significance = impact_significance
        self.location_depth = location_depth
        self.location_distance = location_distance
        self.location_latitude = location_latitude
        self.location_longitude = location_longitude
        self.location_name = location_name
        self.time_full = time_full

    def __repr__(self) -> str:
        return f'Earthquake(id={self.id}, impact_magnitude={self.impact_magnitude}, impact_significance={self.impact_significance}, location_depth={self.location_depth}, location_distance={self.location_distance}, location_latitude={self.location_latitude}, location_longitude={self.location_longitude}, location_name={self.location_name}, time_full={self.time_full})'


class EarthquakeDatabase:
    def __init__(self) -> None:
        self.earthquakes: list[Earthquake] = []
        self.earthquakes_df = pd.DataFrame()
        
    def load_data(self, path: str) -> None:
        earthquakes_df = pd.read_csv(
            path,
            dtype={
                'id': 'string',
                'impact.magnitude': 'float',
                'impact.significance': 'int',
                'location.depth': 'float',
                'location.distance': 'float',
                'location.latitude': 'float',
                'location.longitude': 'float',
                'location.name': 'string',
                'time.full': 'string'
            }
        )

        earthquakes_df['time.full'] = pd.to_datetime(
            earthquakes_df['time.full'],
            format='%Y-%m-%d %H:%M:%S'
        )

        earthquakes_df = earthquakes_df.sort_values('time.full').reset_index(drop=True)

        self.earthquakes_df = earthquakes_df

        for row in earthquakes_df.to_dict(orient='records'):
            earthquake = Earthquake(
                id=str(row['id']).strip(),
                impact_magnitude=float(row['impact.magnitude']),
                impact_significance=float(row['impact.significance']),
                location_depth=float(row['location.depth']),
                location_distance=float(row['location.distance']),
                location_latitude=float(row['location.latitude']),
                location_longitude=float(row['location.longitude']),
                location_name=str(row['location.name']),
                time_full=str(row['time.full'])
            )

            self.earthquakes.append(earthquake)


    def find_by_id(self, id: str) -> Earthquake | None:
        for earthquake in self.earthquakes:
            if earthquake.id == id:
                return earthquake

        return None
            
    
    def find_by_location(self, location: str) -> list[Earthquake]:
        earthquakes = []

        for earthquake in self.earthquakes:
            if earthquake.location_name.lower() == location.lower():
                earthquakes.append(earthquake)
            
        return earthquakes
        
        
    def find_strongest(self) -> Earthquake | None:
        largest_mag = 0.0

        for  earthquake in self.earthquakes:
            previous_mag = earthquake.impact_magnitude
            if previous_mag > largest_mag:
                largest_mag = previous_mag

        for earthquake in self.earthquakes:
            if earthquake.impact_magnitude == largest_mag:
                return earthquake

        return None


    def find_nearby(self, latitude: float, longitude: float, radius_km: float) -> list[Earthquake]:
        nearby = []

        lat1 = math.radians(latitude)
        lon1 = math.radians(longitude)

        for earthquake in self.earthquakes:
            lat2 = math.radians(earthquake.location_latitude)
            lon2 = math.radians(earthquake.location_longitude)

            delta_phi = (lat2 - lat1) / 2
            delta_lambda = (lon2 - lon1) / 2

            a = (
                math.sin(delta_phi) ** 2
                + math.cos(lat1)
                * math.cos(lat2)
                * math.sin(delta_lambda) ** 2
            )

            c = 2 * math.atan2(
                math.sqrt(a),
                math.sqrt(1 - a)
            )

            distance = 6367.445 * c

            if distance <= radius_km:
                nearby.append(earthquake)

        return nearby



    def find_k_strongest(self, k: int) -> list[Earthquake]:
        largest_mags = []
        earthquakes = []

        for i in range(k):
            largest_mag = 0.0

            for earthquake in self.earthquakes:
                previous_mag = earthquake.impact_magnitude

                if previous_mag > largest_mag:
                    if previous_mag not in largest_mags:
                        largest_mag = previous_mag

            largest_mags.append(largest_mag)

        for mag in largest_mags:
            for earthquake in self.earthquakes:
                if earthquake.impact_magnitude == mag:
                    earthquakes.append(earthquake)

        return earthquakes

    
    
    def find_duplicate(self) -> str:
        past = []

        for earthquake in self.earthquakes:
            if earthquake.id in past:
                return earthquake

            past.append(earthquake.id)
            
        return "Not found"
    
    
    def find_busiest_day(self) -> int:
        counts = self.earthquakes_df.set_index('time.full').resample('24h').size()
        largest_count = counts.max()

        return int(largest_count)
    

def main() -> None:
    earthquake_db = EarthquakeDatabase()
    earthquake_db.load_data("earthquakes.csv")
    
    strongest = earthquake_db.find_strongest()
    print(f"Strongest earthquake: {strongest}")

    local_earthquakes = earthquake_db.find_by_location("Oregon")
    print(f"Earthquakes in Oregon: {len(local_earthquakes)}")

    nearby = earthquake_db.find_nearby(44.565720, -123.278931, 100.0)
    print(f"Earthquakes within 100 km of Corvallis: {len(nearby)}")

    duplicate = earthquake_db.find_duplicate()
    print(f"Duplicate earthquake is: {duplicate}")

    k = 5
    k_strongest = earthquake_db.find_k_strongest(k)
    print(f"Top {k} strongest earthquakes:")
    for i, strongest in enumerate(k_strongest):
        print(f"{i + 1}. {strongest}")

    busiest = earthquake_db.find_busiest_day()
    print(f"Busiest 24-hour window contains: {busiest} earthquakes")


if __name__ == "__main__":
    main()
