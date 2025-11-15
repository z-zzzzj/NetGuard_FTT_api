import os
import pickle
from django.core.management.base import BaseCommand
from django.conf import settings


class CaptureUnpickler(pickle.Unpickler):
    def __init__(self, file):
        super().__init__(file)
        self.seen = []
    def find_class(self, module, name):
        self.seen.append((module, name))
        class Dummy:
            pass
        return Dummy


class Command(BaseCommand):
    help = 'Inspect preprocessor pickle to list required module/class pairs'

    def handle(self, *args, **options):
        path = getattr(settings, 'PREPROCESSOR_PATH', None)
        if not path or not os.path.exists(path):
            self.stdout.write(self.style.ERROR('Preprocessor artifact not found'))
            return
        with open(path, 'rb') as f:
            up = CaptureUnpickler(f)
            try:
                up.load()
            except Exception:
                pass
        seen = []
        uniq = set()
        for mod, name in getattr(up, 'seen', []):
            key = f'{mod}.{name}'
            if key in uniq:
                continue
            uniq.add(key)
            seen.append(key)
        if not seen:
            self.stdout.write(self.style.WARNING('No classes captured'))
        for item in seen:
            self.stdout.write(item)
