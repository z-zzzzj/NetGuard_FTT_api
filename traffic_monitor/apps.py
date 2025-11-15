from django.apps import AppConfig


class TrafficMonitorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'traffic_monitor'

    def ready(self):
        try:
            from .services.inference_service import InferenceService
            InferenceService.get_instance()
        except Exception:
            pass

