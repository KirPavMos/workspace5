from django.test import TestCase
from django.core.exceptions import ValidationError
from employees.models import Employee
from workstations.models import Workstation


class ValidatorTests(TestCase):
    """Тесты валидатора соседних столов для тестировщиков и разработчиков"""

    def setUp(self):
        # Создаем рабочие столы
        self.table1 = Workstation.objects.create(
            name="Стол 1",
            table_number="1",
            description="Первый стол"
        )
        self.table2 = Workstation.objects.create(
            name="Стол 2", 
            table_number="2",
            description="Второй стол"
        )
        self.table3 = Workstation.objects.create(
            name="Стол 3",
            table_number="3", 
            description="Третий стол"
        )
        self.table4 = Workstation.objects.create(
            name="Стол 4",
            table_number="4",
            description="Четвертый стол"
        )

    def test_developer_and_tester_adjacent_tables_validation_error(self):
        """Тест: ошибка при размещении разработчика и тестировщика на соседних столах"""
        # Создаем разработчика на первом столе
        developer = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="developer@example.com",
            gender="M",
            workstation=self.table1
        )
        
        # Пытаемся создать тестировщика на соседнем столе - должно вызвать ошибку
        tester = Employee(
            first_name="Мария",
            last_name="Сидорова", 
            position="Тестировщик",
            email="tester@example.com",
            gender="F",
            workstation=self.table2  # Соседний стол
        )
        
        with self.assertRaises(ValidationError) as context:
            tester.full_clean()  # Вызываем валидацию
        
        error_message = str(context.exception)
        self.assertIn('не могут сидеть за соседними столами', error_message)
        self.assertIn('Разработчик', error_message)
        self.assertIn('Тестировщик', error_message)

    def test_tester_and_developer_adjacent_tables_validation_error(self):
        """Тест: ошибка при размещении тестировщика и разработчика на соседних столах (обратный случай)"""
        # Создаем тестировщика на первом столе
        tester = Employee.objects.create(
            first_name="Мария",
            last_name="Сидорова",
            position="Тестировщик",
            email="tester@example.com",
            gender="F",
            workstation=self.table1
        )
        
        # Пытаемся создать разработчика на соседнем столе - должно вызвать ошибку
        developer = Employee(
            first_name="Иван",
            last_name="Петров", 
            position="Разработчик",
            email="developer@example.com",
            gender="M",
            workstation=self.table2  # Соседний стол
        )
        
        with self.assertRaises(ValidationError) as context:
            developer.full_clean()  # Вызываем валидацию
        
        error_message = str(context.exception)
        self.assertIn('не могут сидеть за соседними столами', error_message)

    def test_developer_and_developer_adjacent_tables_allowed(self):
        """Тест: разрешено размещение двух разработчиков на соседних столах"""
        # Создаем первого разработчика
        developer1 = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="developer1@example.com",
            gender="M",
            workstation=self.table1
        )
        
        # Второй разработчик на соседнем столе - должно быть разрешено
        developer2 = Employee(
            first_name="Петр",
            last_name="Иванов",
            position="Разработчик",
            email="developer2@example.com", 
            gender="M",
            workstation=self.table2
        )
        
        # Не должно вызывать ошибку
        try:
            developer2.full_clean()
        except ValidationError:
            self.fail("Два разработчика должны иметь возможность занимать соседние столы")

    def test_tester_and_tester_adjacent_tables_allowed(self):
        """Тест: разрешено размещение двух тестировщиков на соседних столах"""
        # Создаем первого тестировщика
        tester1 = Employee.objects.create(
            first_name="Мария",
            last_name="Сидорова",
            position="Тестировщик",
            email="tester1@example.com",
            gender="F",
            workstation=self.table1
        )
        
        # Второй тестировщик на соседнем столе - должно быть разрешено
        tester2 = Employee(
            first_name="Ольга",
            last_name="Петрова",
            position="Тестировщик",
            email="tester2@example.com", 
            gender="F",
            workstation=self.table2
        )
        
        # Не должно вызывать ошибку
        try:
            tester2.full_clean()
        except ValidationError:
            self.fail("Два тестировщика должны иметь возможность занимать соседние столы")

    def test_developer_and_manager_adjacent_tables_allowed(self):
        """Тест: разрешено размещение разработчика и менеджера на соседних столах"""
        # Создаем разработчика
        developer = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="developer@example.com",
            gender="M",
            workstation=self.table1
        )
        
        # Менеджер на соседнем столе - должно быть разрешено
        manager = Employee(
            first_name="Анна",
            last_name="Смирнова",
            position="Менеджер проекта",
            email="manager@example.com", 
            gender="F",
            workstation=self.table2
        )
        
        # Не должно вызывать ошибку
        try:
            manager.full_clean()
        except ValidationError:
            self.fail("Разработчик и менеджер должны иметь возможность занимать соседние столы")

    def test_non_adjacent_tables_allowed(self):
        """Тест: разрешено размещение разработчика и тестировщика на несоседних столах"""
        # Создаем разработчика на первом столе
        developer = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="developer@example.com",
            gender="M",
            workstation=self.table1
        )
        
        # Тестировщик на несоседнем столе - должно быть разрешено
        tester = Employee(
            first_name="Мария",
            last_name="Сидорова",
            position="Тестировщик",
            email="tester@example.com", 
            gender="F",
            workstation=self.table3  # Не соседний стол
        )
        
        # Не должно вызывать ошибку
        try:
            tester.full_clean()
        except ValidationError:
            self.fail("Разработчик и тестировщик должны иметь возможность занимать несоседние столы")

    def test_different_position_variations(self):
        """Тест: валидатор работает с различными вариациями названий должностей"""
        # Создаем backend разработчика
        backend_dev = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Backend разработчик",
            email="backend@example.com",
            gender="M",
            workstation=self.table1
        )
        
        # QA тестировщик на соседнем столе - должно вызвать ошибку
        qa_tester = Employee(
            first_name="Мария",
            last_name="Сидорова",
            position="QA тестировщик",
            email="qa@example.com", 
            gender="F",
            workstation=self.table2
        )
        
        with self.assertRaises(ValidationError) as context:
            qa_tester.full_clean()
        
        error_message = str(context.exception)
        self.assertIn('не могут сидеть за соседними столами', error_message)

    def test_no_workstation_no_validation_error(self):
        """Тест: отсутствие рабочего места не вызывает ошибку валидации"""
        employee = Employee(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="developer@example.com",
            gender="M",
            workstation=None  # Нет рабочего места
        )
        
        # Не должно вызывать ошибку
        try:
            employee.full_clean()
        except ValidationError as e:
            self.fail(f"Отсутствие рабочего места не должно вызывать ошибку: {e}")

    def test_string_table_numbers_validation(self):
        """Тест: валидация работает со строковыми номерами столов"""
        # Создаем столы с строковыми номерами
        table_a = Workstation.objects.create(
            name="Стол A",
            table_number="A1",
            description="Стол с буквенным номером"
        )
        table_b = Workstation.objects.create(
            name="Стол B",
            table_number="A2", 
            description="Соседний стол с буквенным номером"
        )
        
        # Создаем разработчика
        developer = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="developer@example.com",
            gender="M",
            workstation=table_a
        )
        
        # Тестировщик на "соседнем" столе - не должно вызывать ошибку для нечисловых номеров
        tester = Employee(
            first_name="Мария",
            last_name="Сидорова",
            position="Тестировщик",
            email="tester@example.com", 
            gender="F",
            workstation=table_b
        )
        
        # Не должно вызывать ошибку для нечисловых номеров
        try:
            tester.full_clean()
        except ValidationError:
            self.fail("Строковые номера столов не должны вызывать ошибку валидации")

    def test_employee_update_with_conflict(self):
        """Тест: ошибка при обновлении сотрудника с созданием конфликта"""
        # Создаем разработчика на столе 1
        developer = Employee.objects.create(
            first_name="Иван",
            last_name="Петров",
            position="Разработчик",
            email="developer@example.com",
            gender="M",
            workstation=self.table1
        )
        
        # Создаем тестировщика на столе 3 (без конфликта)
        tester = Employee.objects.create(
            first_name="Мария",
            last_name="Сидорова",
            position="Тестировщик",
            email="tester@example.com",
            gender="F",
            workstation=self.table3
        )
        
        # Пытаемся переместить тестировщика на соседний стол - должно вызвать ошибку
        tester.workstation = self.table2
        
        with self.assertRaises(ValidationError) as context:
            tester.save()  # Сохранение вызовет валидацию
        
        error_message = str(context.exception)
        self.assertIn('не могут сидеть за соседними столами', error_message)