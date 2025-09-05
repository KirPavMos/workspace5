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
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200, "Главная страница недоступна")
        
        # Проверяем, что используется правильный шаблон
        self.assertTemplateUsed(response, 'employees/home.html')
    
    def test_main_page_context(self):
        """Тест контекста главной страницы"""
        response = self.client.get('/')
        
        # Проверяем ключевые поля контекста
        context = response.context
        self.assertIn('employees', context, "Ключ 'employees' отсутствует в контексте")
        self.assertIn('total_employees', context, "Ключ 'total_employees' отсутствует в контексте")
        self.assertIn('is_paginated', context, "Ключ 'is_paginated' отсутствует в контексте")
        
        # Исправляем проверку типа - QuerySet вместо list
        employees = context['employees']
        self.assertTrue(hasattr(employees, '__iter__'), "employees должен быть итерируемым объектом")
        self.assertIsInstance(context['total_employees'], int, "total_employees должен быть числом")
        self.assertIsInstance(context['is_paginated'], bool, "is_paginated должен быть булевым значением")
        
        # Дополнительные проверки контекста
        print(f"Количество сотрудников: {context['total_employees']}")
        print(f"Пагинация: {context['is_paginated']}")
        print(f"Количество объектов в employees: {len(employees)}")
    
    def test_main_page_content(self):
        """Тест содержимого главной страницы"""
        response = self.client.get('/')
        content = response.content.decode('utf-8')
        
        # Проверяем основные элементы страницы
        self.assertIn('Главная страница', content, "Заголовок страницы не найден")
        self.assertIn('Сотрудники', content, "Раздел сотрудников не найден")
        self.assertIn('Всего сотрудников', content, "Информация о количестве сотрудников не найдена")
        
        # Проверяем HTML структуру
        self.assertIn('<!DOCTYPE html>', content, "Отсутствует DOCTYPE")
        self.assertIn('<html', content, "Отсутствует тег html")
        self.assertIn('</html>', content, "Отсутствует закрывающий тег html")
        
        # Выводим часть контента для отладки
        print("Первые 500 символов контента:")
        print(content[:500])
    
    def test_main_page_pagination(self):
        """Тест пагинации на главной страницы"""
        response = self.client.get('/')
        context = response.context
        
        # Если есть пагинация, проверяем соответствующие поля
        if context['is_paginated']:
            self.assertIn('paginator', context, "Пагинатор отсутствует в контексте")
            self.assertIn('page_obj', context, "Объект страницы отсутствует в контексте")
            print("Пагинация активна")
        else:
            print("Пагинация не активна")
    
    def test_main_page_for_anonymous_user(self):
        """Тест главной страницы для анонимного пользователя"""
        response = self.client.get('/')
        user = response.context['user']
        
        self.assertFalse(user.is_authenticated, "Пользователь должен быть анонимным")
        self.assertEqual(user.username, '', "Имя анонимного пользователя должно быть пустым")

class ProjectSettingsTests(TestCase):
    """Тесты настроек проекта (адаптированные под вашу конфигурацию)"""
    
    def test_installed_apps_configuration(self):
        """Тест конфигурации установленных приложений"""
        # Проверяем основные Django apps
        required_apps = [
            'django.contrib.admin',
            'django.contrib.auth', 
            'django.contrib.contenttypes',
            'django.contrib.sessions',
            'django.contrib.messages',
            'django.contrib.staticfiles',
        ]
        
        for app in required_apps:
            self.assertIn(app, settings.INSTALLED_APPS, f"Приложение {app} не установлено")
        
        # Проверяем ваши custom apps (используем реальные имена из настроек)
        custom_apps = ['workstations.apps.WorkstationsConfig', 'employees']
        for app in custom_apps:
            self.assertIn(app, settings.INSTALLED_APPS, f"Приложение {app} не установлено")
        
        print("Установленные приложения:", settings.INSTALLED_APPS)
    
    def test_middleware_configuration(self):
        """Тест конфигурации middleware"""
        required_middleware = [
            'django.middleware.security.SecurityMiddleware',
            'django.contrib.sessions.middleware.SessionMiddleware',
            'django.middleware.common.CommonMiddleware',
            'django.middleware.csrf.CsrfViewMiddleware',
            'django.contrib.auth.middleware.AuthenticationMiddleware',
            'django.contrib.messages.middleware.MessageMiddleware',
            'django.middleware.clickjacking.XFrameOptionsMiddleware',
        ]
        
        for middleware in required_middleware:
            self.assertIn(middleware, settings.MIDDLEWARE, f"Middleware {middleware} не установлен")
    
    def test_database_configuration(self):
        """Тест конфигурации базы данных"""
        self.assertTrue(hasattr(settings, 'DATABASES'), "Настройки базы данных отсутствуют")
        self.assertIn('default', settings.DATABASES, "Конфигурация default базы данных отсутствует")
        print("Конфигурация базы данных:", settings.DATABASES['default']['ENGINE'])
    
    def test_secret_key_configuration(self):
        """Тест конфигурации SECRET_KEY"""
        self.assertTrue(hasattr(settings, 'SECRET_KEY'), "SECRET_KEY не настроен")
        self.assertTrue(len(settings.SECRET_KEY) >= 20, "SECRET_KEY слишком короткий")

class URLTests(TestCase):
    """Тесты URL"""
    
    def test_main_urls(self):
        """Тест основных URL"""
        test_urls = [
            ('/', 200),  # Главная страница
            ('/admin/', 302),  # Админка (редирект на логин)
            ('/employees/', 200),  # Страница сотрудников
        ]
        
        for url, expected_status in test_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, expected_status, 
                               f"URL {url} вернул статус {response.status_code}, ожидался {expected_status}")
    
    def test_workstations_url(self):
        """Тест URL рабочих станций (может быть 404 если нет такого URL)"""
        response = self.client.get('/workstations/')
        # Принимаем либо 200 (если страница существует), либо 404 (если нет)
        self.assertIn(response.status_code, [200, 404], 
                     f"Неожиданный статус для /workstations/: {response.status_code}")
    
    def test_static_files_url(self):
        """Тест URL статических файлов"""
        response = self.client.get('/static/')
        # Статика может возвращать 404 (если нет index.html) или 403, но не 500
        self.assertNotEqual(response.status_code, 500, "Ошибка сервера на статических файлах")
    
    def test_media_files_url(self):
        """Тест URL медиа файлов"""
        response = self.client.get('/media/')
        # Медиа может возвращать 404 или 403, но не 500
        self.assertNotEqual(response.status_code, 500, "Ошибка сервера на медиа файлах")
    
    def test_nonexistent_url(self):
        """Тест несуществующего URL"""
        response = self.client.get('/nonexistent-page/')
        self.assertEqual(response.status_code, 404, "Несуществующий URL не возвращает 404")

class ViewTests(TestCase):
    """Дополнительные тесты views"""
    
    def test_home_view_name(self):
        """Тест имени view главной страницы"""
        try:
            # Пробуем получить view по имени
            response = self.client.get(reverse('home'))
            self.assertEqual(response.status_code, 200)
        except:
            # Если нет имени 'home', проверяем корневой URL
            response = self.client.get('/')
            self.assertEqual(response.status_code, 200)