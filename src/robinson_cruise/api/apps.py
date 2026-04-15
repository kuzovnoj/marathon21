# src/api/apps.py
from django.apps import AppConfig

class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
    
    def ready(self):
        # При старте приложения загружаем константы из star_key.rs
        from .star_key import StarKey
        StarKey()._load_constants()