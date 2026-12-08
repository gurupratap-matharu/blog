import random
from argparse import ArgumentParser

from django.core.management.base import BaseCommand

from locations.models import RoutePage, StationPage
from trips.models import Stop


class Command(BaseCommand):
    help = "Programmatically add inbound outbound route links to Station / terminal pages."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument("stop_code", type=str)

    def handle(self, *args, **options) -> str:
        self.created = 0
        code = options["stop_code"]

        self.stop_obj = Stop.objects.get(code=code)
        self.stop_name = self.stop_obj.name
        self.station_page = StationPage.objects.get(code=code)

        self.station_page.routes = [self.get_routes()]

        revision = self.station_page.save_revision()
        if self.station_page.live:
            revision.publish()

        self.success(f"Added {self.created} links")

        return "Done"

    def get_routes(self) -> tuple[str, dict]:

        title = random.choice(
            (
                f"Horarios y pasajes de micro desde y hacía {self.stop_name}",
                f"Rutas y horarios más buscadas desde y hacía {self.stop_name}",
                f"Consultá horarios de micros desde y hacía {self.stop_name}",
                f"Rutas populares desde y hacía {self.stop_name}",
            )
        )
        items = [
            self.get_outbound_routes(),
            self.get_inbound_routes(),
            self.get_nearby_routes(),
        ]
        items = [x for x in items if x is not None]

        data = {"title": title, "item": items}
        return ("Routes", data)

    def get_outbound_routes(self) -> list[dict]:
        # this gives us route objects not route pages
        qs = self.stop_obj.routes_outbound.all()
        codes = [x.code for x in qs]

        # we extract all route pages
        pages = RoutePage.objects.filter(code__in=codes)
        self.created += pages.count()

        items = [
            {
                "title": f"Micros de {page.title.split(':')[0]}",
                "page": page,
            }
            for page in pages
        ]
        data = {"title": f"Salidas desde {self.stop_name}", "item": items}
        return data

    def get_inbound_routes(self) -> list[dict]:
        qs = self.stop_obj.routes_inbound.all()
        codes = [x.code for x in qs]

        # we extract all route pages
        pages = RoutePage.objects.filter(code__in=codes)
        self.created += pages.count()

        items = [
            {
                "title": f"Horarios de {page.title.split(':')[0]}",
                "page": page,
            }
            for page in pages
        ]
        data = {"title": f"Llegadas a {self.stop_name}", "item": items}
        return data

    def get_nearby_routes(self) -> list[dict]:
        # just a placeholder. we leave upto the editor to add routes here
        title = random.choice(("Rutas en la región", "Destinos cercanos", "Rutas relacionadas"))
        data = {"title": title, "item": []}
        return data

    def success(self, msg) -> None:
        self.stdout.write(self.style.SUCCESS(msg))
