import json
from argparse import ArgumentParser

from django.core.management.base import BaseCommand

import polyline
from shapely.geometry import shape


class Command(BaseCommand):
    help = """Converts an OSM GeoJSON string/dict into a Google-encoded polyline string. `tolerance` simplifies the path (0.0005 deg is ~50 meters, ideal for intercity bus routes).
    """

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument("geojson_file_path", type=str)
        parser.add_argument("--tolerance", default=0.0005, type=float)

    def handle(self, *args, **options) -> str:
        file_path = options["geojson_file_path"]
        tolerance = options["tolerance"]

        self.stdout.write(f"reading file at {file_path}")
        self.stdout.write(f"tolerance {tolerance}")
        with open(file_path, "r") as f:
            data = json.load(f)

        line = self.geojson_to_polyline(data, tolerance)
        self.stdout.write("here is encoded polyline string...")
        self.success(line)
        return "Done"

    def geojson_to_polyline(self, data: dict, tolerance: float) -> str:

        if data.get("type") == "FeatureCollection":
            geom = data["features"][0]["geometry"]
        elif data.get("type") == "Feature":
            geom = data["geometry"]
        else:
            geom = data

        # Simplify geometry using shapely
        line = shape(geom)
        simplified_line = line.simplify(tolerance, preserve_topology=True)

        # Encode using Google's algorithm (default precision=5)
        return polyline.encode(simplified_line.coords, geojson=True)

    def success(self, msg) -> None:
        self.stdout.write(self.style.SUCCESS(msg))
