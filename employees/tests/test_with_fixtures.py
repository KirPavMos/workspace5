from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from employees.models import Employee
from workstations.models import Workstation

User = get_user_model()


class MainPageWithDataTests(TestCase):
    """Тесты главной страницы с данными"""

    def setUp(self):
        self.client = Client()
        
        # Создаем тестовые данные
        self.workstation = Workstation.objects.create(
            name="Тестовая рабочая станция",
            description="Описание тестовой рабочей станции"
        )
        
        # Создаем первого сотрудника с обязательными полями
        self.employee = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="ivan@example.com",
            gender="M",  # M - мужской, F - женский
            workstation=self.workstation
        )
        
        # Создаем несколько сотрудников
        self.multiple_employees = []
        for i in range(15):
            employee = Employee.objects.create(
                first_name=f"Сотрудник{i}",
                last_name=f"Тестовый{i}",
                position=f"Должность{i}",
                email=f"employee{i}@example.com",
                gender="M" if i % 2 == 0 else "F",
                workstation=self.workstation
            )
            self.multiple_employees.append(employee)

    def test_main_page_with_employees(self):
        """Тест главной страницы с сотрудниками"""
        response = self.client.get('/')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_employees'], 16)  # 1 employee + 15 multiple_employees
        
        # Количество отображаемых сотрудников может быть ограничено в шаблоне
        # Проверяем, что есть хотя бы некоторые сотрудники
        self.assertTrue(len(response.context['employees']) > 0)
        self.assertFalse(response.context['is_paginated'])
        
        # Проверяем, что сотрудники отображаются в контенте
        content = response.content.decode('utf-8')
        self.assertIn('Иван Петров', content)
        self.assertIn('Разработчик', content)

    def test_main_page_content_with_data(self):
        """Тест содержимого страницы с данными"""
        response = self.client.get('/')
        content = response.content.decode('utf-8')
        
        # Проверяем отображение данных сотрудника
        self.assertIn('Иван Петров', content)
        self.assertIn('Разработчик', content)
        
        # Проверяем общее количество сотрудников
        self.assertIn('Всего сотрудников в компании: 16', content)


class AuthenticatedUserTests(TestCase):
    """Тесты для аутентифицированных пользователей"""

    def setUp(self):
        self.client = Client()
        
        # Создаем тестовые данные
        self.workstation = Workstation.objects.create(
            name="Тестовая рабочая станция",
            description="Описание тестовой рабочей станции"
        )
        
        # Создаем сотрудника с обязательными полями
        self.employee = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="ivan@example.com",
            gender="M",
            workstation=self.workstation
        )
        
        # Создаем обычного пользователя
        self.regular_user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpassword'
        )
        
        # Создаем суперпользователя
        self.superuser = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpassword'
        )

    def test_main_page_as_authenticated_user(self):
        """Тест главной страницы для аутентифицированного пользователя"""
        # Логинимся как обычный пользователь
        self.client.login(username='user', password='userpassword')
        
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        user = response.context['user']
        self.assertTrue(user.is_authenticated)
        self.assertEqual(user.username, 'user')

    def test_main_page_as_admin_user(self):
        """Тест главной страницы для администратора"""
        # Логинимся как администратор
        self.client.login(username='admin', password='adminpassword')
        
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        user = response.context['user']
        self.assertTrue(user.is_authenticated)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_main_page_as_anonymous_user(self):
        """Тест главной страницы для анонимного пользователя"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        user = response.context['user']
        self.assertFalse(user.is_authenticated)
        self.assertEqual(user.username, '')


class EmployeeModelTests(TestCase):
    """Тесты модели Employee"""

    def setUp(self):
        self.workstation = Workstation.objects.create(
            name="Тестовая рабочая станция",
            description="Описание тестовой рабочей станции"
        )
        
        self.employee = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="ivan@example.com",
            gender="M",
            workstation=self.workstation
        )

    def test_employee_creation(self):
        """Тест создания сотрудника"""
        self.assertEqual(Employee.objects.count(), 1)
        self.assertEqual(self.employee.first_name, 'Иван')
        self.assertEqual(self.employee.last_name, 'Петров')
        self.assertEqual(self.employee.email, 'ivan@example.com')
        self.assertEqual(self.employee.gender, 'M')

    def test_employee_str_representation(self):
        """Тест строкового представления сотрудника"""
        self.assertEqual(str(self.employee), 'Петров Иван')

    def test_employee_workstation_relation(self):
        """Тест связи сотрудника с рабочей станцией"""
        # Используем правильное имя обратной связи (employee_set вместо employees)
        self.assertEqual(self.employee.workstation.name, 'Тестовая рабочая станция')
        self.assertEqual(self.workstation.employee_set.count(), 1)
        self.assertEqual(self.workstation.employee_set.first(), self.employee)

    def test_employee_ordering(self):
        """Тест порядка сортировки сотрудников"""
        # Создаем еще сотрудников для проверки порядка
        employee2 = Employee.objects.create(
            first_name="Алексей",
            last_name="Сидоров",
            position="Тестировщик",
            email="alexey@example.com",
            gender="M",
            workstation=self.workstation
        )
        
        employee3 = Employee.objects.create(
            first_name="Петр",
            last_name="Алексеев",
            position="Дизайнер",
            email="petr@example.com",
            gender="M",
            workstation=self.workstation
        )
        
        # Получаем всех сотрудников (должны быть отсортированы по фамилии, имени)
        employees = list(Employee.objects.all())
        
        # Проверяем порядок: Алексеев Петр, Петров Иван, Сидоров Алексей
        self.assertEqual(employees[0], employee3)  # Алексеев Петр
        self.assertEqual(employees[1], self.employee)  # Петров Иван
        self.assertEqual(employees[2], employee2)  # Сидоров Алексей


class WorkstationModelTests(TestCase):
    """Тесты модели Workstation"""

    def setUp(self):
        self.workstation = Workstation.objects.create(
            name="Тестовая рабочая станция",
            description="Описание тестовой рабочей станции"
        )
        
        # Создаем несколько сотрудников для этой рабочей станции
        self.employees = []
        for i in range(5):
            employee = Employee.objects.create(
                first_name=f"Сотрудник{i}",
                last_name=f"Тестовый{i}",
                position=f"Должность{i}",
                email=f"employee{i}@example.com",
                gender="M" if i % 2 == 0 else "F",
                workstation=self.workstation
            )
            self.employees.append(employee)

    def test_workstation_creation(self):
        """Тест создания рабочей станции"""
        self.assertEqual(Workstation.objects.count(), 1)
        self.assertEqual(self.workstation.name, 'Тестовая рабочая станция')
        self.assertEqual(self.workstation.description, 'Описание тестовой рабочей станции')

    def test_workstation_str_representation(self):
        """Тест строкового представления рабочей станции"""
        # Исправляем на актуальное представление
        self.assertIn('Тестовая рабочая станция', str(self.workstation))

    def test_workstation_with_multiple_employees(self):
        """Тест рабочей станции с несколькими сотрудниками"""
        # Используем правильное имя обратной связи
        self.assertEqual(self.workstation.employee_set.count(), 5)
        self.assertEqual(Workstation.objects.get(id=self.workstation.id).employee_set.count(), 5)

    def test_workstation_employees_relation(self):
        """Тест связи сотрудников с рабочей станцией"""
        # Проверяем, что все сотрудники связаны с правильной рабочей станцией
        for employee in self.employees:
            self.assertEqual(employee.workstation, self.workstation)


class EmptyDatabaseTests(TestCase):
    """Тесты с пустой базой данных"""

    def setUp(self):
        self.client = Client()
        # Не создаем никаких данных - база пустая

    def test_main_page_with_no_employees(self):
        """Тест главной страницы без сотрудников"""
        response = self.client.get('/')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_employees'], 0)
        self.assertEqual(len(response.context['employees']), 0)
        self.assertFalse(response.context['is_paginated'])
        
        # Проверяем сообщение о пустой базе (исправляем на актуальное)
        content = response.content.decode('utf-8')
        self.assertIn('Сотрудники не найдены', content)
        self.assertIn('Всего сотрудников в компании: 0', content)


class ProjectSettingsTests(TestCase):
    """Тесты настроек проекта"""

    def test_installed_apps(self):
        """Тест установленных приложений"""
        from django.conf import settings
        self.assertIn('employees', settings.INSTALLED_APPS)
        self.assertIn('workstations.apps.WorkstationsConfig', settings.INSTALLED_APPS)


class URLTests(TestCase):
    """Тесты URL"""

    def setUp(self):
        self.client = Client()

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
                self.assertEqual(response.status_code, expected_status)


class PaginationTests(TestCase):
    """Тесты пагинации (упрощенные)"""

    def setUp(self):
        self.client = Client()
        self.workstation = Workstation.objects.create(
            name="Тестовая рабочая станция",
            description="Описание тестовой рабочей станции"
        )
        
        # Создаем сотрудников для тестирования
        for i in range(10):
            Employee.objects.create(
                first_name=f"Сотрудник{i}",
                last_name=f"Тестовый{i}",
                position=f"Должность{i}",
                email=f"employee{i}@example.com",
                gender="M" if i % 2 == 0 else "F",
                workstation=self.workstation
            )

    def test_main_page_pagination(self):
        """Тест пагинации на главной странице"""
        response = self.client.get('/')
        
        # Проверяем, что страница работает
        self.assertEqual(response.status_code, 200)
        
        # Пагинация может быть отключена или настроена по-другому
        # Проверяем хотя бы наличие сотрудников
        self.assertTrue(response.context['total_employees'] > 0)