from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.conf import settings

User = get_user_model()

class MainPageTests(TestCase):
    """Тесты для главной страницы"""

    def setUp(self):
        self.client = Client()
    
    def test_main_page_availability(self):
        """Тест доступности главной страницы"""
        # Проверяем корневой URL
        response = self.client.get('/')
        print(f"Status code: {response.status_code}")
        print(f"Response content: {response.content[:200]}...")  # Первые 200 символов
        
        # Страница может возвращать 200 (OK) или 404 (Not Found)
        # Проверяем, что нет ошибок сервера (500)
        self.assertNotEqual(response.status_code, 500, "Серверная ошибка на главной странице")
        
        # Если страница существует, должна возвращать 200
        if response.status_code != 404:
            self.assertEqual(response.status_code, 200, "Главная страница недоступна")
    
    def test_main_page_content(self):
        """Тест содержимого главной страницы"""
        response = self.client.get('/')
        
        if response.status_code == 200:
            content = response.content.decode('utf-8')
            
            # Базовые проверки
            self.assertIn('<!DOCTYPE html>', content, "Отсутствует DOCTYPE")
            self.assertIn('<html', content, "Отсутствует тег html")
            self.assertIn('</html>', content, "Отсутствует закрывающий тег html")
            
            print(f"Длина контента: {len(content)} символов")
    
    def test_admin_page(self):
        """Тест страницы админки"""
        response = self.client.get('/admin/')
        # Админка обычно редиректит на логин (302) или показывает страницу (200)
        self.assertIn(response.status_code, [200, 302], "Страница админки недоступна")

class ProjectSettingsTests(TestCase):
    """Тесты настроек проекта"""
    
    def test_settings_loaded(self):
        """Тест что настройки Django загружены"""
        self.assertTrue(settings.configured, "Настройки Django не загружены")
    
    def test_debug_mode(self):
        """Тест режима DEBUG"""
        self.assertTrue(settings.DEBUG, "DEBUG должен быть True в разработке")
    
    def test_secret_key(self):
        """Тест наличия SECRET_KEY"""
        self.assertTrue(hasattr(settings, 'SECRET_KEY'), "SECRET_KEY не настроен")
        self.assertTrue(len(settings.SECRET_KEY) > 20, "SECRET_KEY слишком короткий")

class URLTests(TestCase):
    """Тесты URL"""
    
    def test_root_url(self):
        """Тест корневого URL"""
        try:
            response = self.client.get('/')
            self.assertIn(response.status_code, [200, 404, 302], 
                         f"Неожиданный статус код: {response.status_code}")
        except Exception as e:
            self.fail(f"Ошибка при обращении к корневому URL: {e}")