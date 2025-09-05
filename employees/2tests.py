"""
Диагностический тест для определения структуры моделей
"""
from django.test import TestCase
from django.apps import apps

class ModelDiagnosticsTests(TestCase):
    """Тесты для диагностики структуры моделей"""
    
    def test_показать_все_модели_приложения(self):
        """Показать все модели в приложении employees"""
        try:
            models = apps.get_app_config('employees').get_models()
            print("Модели в приложении employees:")
            for model in models:
                print(f"- {model.__name__}")
                print(f"  Поля: {[field.name for field in model._meta.fields]}")
        except Exception as e:
            print(f"Ошибка при получении моделей: {e}")
            
    def test_показать_все_модели_проекта(self):
        """Показать все модели проекта"""
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            print(f"Модель пользователя: {User.__name__}")
        except Exception as e:
            print(f"Ошибка при получении модели пользователя: {e}")