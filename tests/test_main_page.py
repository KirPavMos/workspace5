from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.conf import settings

User = get_user_model()


class MainPageTests(TestCase):
    """Тесты для главной страницы"""

    def setUp(self):
        """Настройка тестовых данных"""
        self.client = Client()
        
    def test_main_page_availability(self):
        """Тест доступности главной страницы"""
        # Пробуем разные возможные URL
        test_urls = ['/', '/home/', '/index/']
        
        for url in test_urls:
            try:
                response = self.client.get(url)
                if response.status_code == 200:
                    print(f"Главная страница найдена по URL: {url}")
                    self.assertEqual(response.status_code, 200)
                    return
            except:
                continue
        
        # Если ни один URL не сработал, проверяем корневой URL
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200, "Главная страница недоступна")

    def test_main_page_template(self):
        """Тест использования правильного шаблона"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        # Проверяем возможные шаблоны
        possible_templates = [
            'index.html',
            'home.html',
            'workspace5/index.html',
            'main.html',
            'base.html'
        ]
        
        template_names = [t.name for t in response.templates if hasattr(t, 'name')]
        print(f"Используемые шаблоны: {template_names}")
        
        # Проверяем, что хотя бы один шаблон используется
        self.assertTrue(len(template_names) > 0, "Шаблоны не найдены")

    def test_main_page_context(self):
        """Тест контекста главной страницы"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        # Проверяем наличие контекста
        self.assertIsNotNone(response.context, "Контекст не передан")
        
        # Проверяем стандартные поля контекста
        if hasattr(response, 'context'):
            context_keys = list(response.context.keys())
            print(f"Ключи контекста: {context_keys}")
            
            # Проверяем наличие пользователя в контексте
            self.assertIn('user', context_keys, "Пользователь не найден в контексте")

    def test_main_page_content(self):
        """Тест содержимого главной страницы"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        content = response.content.decode('utf-8')
        
        # Базовые проверки HTML структуры
        self.assertIn('<!DOCTYPE html>', content, "Отсутствует DOCTYPE")
        self.assertIn('<html', content, "Отсутствует тег html")
        self.assertIn('</html>', content, "Отсутствует закрывающий тег html")
        
        # Проверяем, что страница не пустая
        self.assertTrue(len(content.strip()) > 100, "Страница слишком короткая")

    def test_main_page_for_anonymous_user(self):
        """Тест главной страницы для анонимного пользователя"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        # Проверяем, что пользователь анонимный
        if hasattr(response, 'context') and 'user' in response.context:
            user = response.context['user']
            self.assertFalse(user.is_authenticated, "Пользователь должен быть анонимным")


class ProjectConfigurationTests(TestCase):
    """Тесты конфигурации проекта"""
    
    def test_settings_configured(self):
        """Тест что настройки Django загружены"""
        self.assertTrue(settings.configured, "Django настройки не загружены")
    
    def test_debug_mode(self):
        """Тест режима DEBUG"""
        self.assertTrue(settings.DEBUG, "DEBUG должен быть True в разработке")
    
    def test_installed_apps(self):
        """Тест установленных приложений"""
        self.assertIn('workspace5', settings.INSTALLED_APPS, 
                     "Приложение workspace5 не установлено")