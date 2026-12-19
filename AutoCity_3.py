
from datetime import date
from abc import ABC, abstractmethod
from typing import Any
import json
import logging


# Налаштування запису подій і помилок у файл журналу.
logging.basicConfig(
    filename="autocity.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
)


# Перевіряє введення та повертає ціле число не менше заданого мінімуму.
def read_number(message: str, minimum: int = 1) -> int:
    while True:
        try:
            number = int(input(message))
            if number >= minimum:
                return number
            print(f"Введіть число не менше {minimum}.")
        except ValueError:
            print("Потрібно ввести ціле число.")
            logging.warning("Введено неправильне число.")


# Абстрактний інтерфейс для збереження та завантаження даних.
class StorageInterface(ABC):
    @abstractmethod
    def save(self, data: dict[str, Any]) -> None:
        raise NotImplementedError

    @abstractmethod
    def load(self) -> dict[str, Any]:
        raise NotImplementedError


# Інтерфейс для єдиного способу ведення журналу програми.
class LoggerInterface(ABC):
    @abstractmethod
    def info(self, message: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def error(self, message: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def warning(self, message: str) -> None:
        raise NotImplementedError


# Реалізація журналювання за допомогою стандартного модуля logging.
class AppLogger(LoggerInterface):
    def info(self, message: str) -> None:
        logging.info(message)

    def error(self, message: str) -> None:
        logging.error(message)

    def warning(self, message: str) -> None:
        logging.warning(message)


# Клас для збереження та читання даних автосалону у форматі JSON.
class JsonStorage(StorageInterface):
    def __init__(self, filename: str):
        self.filename = filename

    def save(self, data: dict[str, Any]) -> None:
        try:
            with open(self.filename, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
        except OSError:
            logging.exception("Помилка збереження JSON.")
            raise

    def load(self) -> dict[str, Any]:
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict):
                raise ValueError("Кореневий елемент JSON має бути об'єктом.")

            return data

        except FileNotFoundError:
            return {}
        except (OSError, json.JSONDecodeError, ValueError):
            logging.exception("Помилка читання JSON.")
            return {}


# Опис автомобіля та основних операцій із ним.
class Car:
    def __init__(self, brand: str, model: str, year: int, price: float,
                 color: str, condition: str):
        self.brand = brand
        self.model = model
        self.year = year
        self.price = price
        self.color = color
        self.condition = condition
        self.sold = False

    def show_info(self) -> None:
        status = "Продано" if self.sold else "У продажу"
        print(
            f"{self.brand} {self.model} | {self.year} | "
            f"{self.price:.0f} грн | {self.condition} | {status}"
        )

    def repair(self) -> None:
        self.condition = "Справний"

    def is_available(self) -> bool:
        return not self.sold and self.condition == "Справний"


# Клієнт автосалону; баланс прихований для реалізації інкапсуляції.
class Customer:
    def __init__(self, name: str, age: int, balance: float, phone: str,
                 city: str, favorite_brand: str):
        self.name = name
        self.age = age
        self.__balance = balance
        self.phone = phone
        self.city = city
        self.favorite_brand = favorite_brand
        self.purchased_cars: list[Car] = []

    @property
    def balance(self) -> float:
        return self.__balance

    def can_buy(self, car: Car) -> bool:
        return (
            self.age >= 18
            and self.__balance >= car.price
            and car.is_available()
        )

    def buy_car(self, car: Car) -> bool:
        if not self.can_buy(car):
            return False

        self.__balance -= car.price
        self.purchased_cars.append(car)
        car.sold = True
        return True

    def show_info(self) -> None:
        print(
            f"{self.name} | {self.age} років | {self.city} | "
            f"Баланс: {self.__balance:.0f} грн"
        )


# Базовий абстрактний клас працівника автосалону.
class Employee(ABC):
    def __init__(self, name: str, position: str, salary: float, phone: str,
                 experience: int, commission: float):
        self.name = name
        self.position = position
        self._salary = salary
        self.phone = phone
        self.experience = experience
        self.commission = commission
        self.sales_count = 0
        self.skills: set[str] = {"Продаж", "Консультація"}

    @property
    def salary(self) -> float:
        return self._salary

    def register_sale(self) -> None:
        self.sales_count += 1

    def calculate_bonus(self) -> float:
        return self.sales_count * self.commission

    @abstractmethod
    def show_info(self) -> None:
        raise NotImplementedError


# Менеджер і продавець успадковують спільні властивості Employee.
class Manager(Employee):
    def show_info(self) -> None:
        print(
            f"Менеджер: {self.name} | Зарплата: {self.salary:.0f} грн | "
            f"Продажів: {self.sales_count}"
        )

    def sell_car(self) -> None:
        print(f"Менеджер {self.name} оформив продаж.")


class Salesperson(Employee):
    def show_info(self) -> None:
        print(
            f"Продавець: {self.name} | Зарплата: {self.salary:.0f} грн | "
            f"Продажів: {self.sales_count}"
        )

    def sell_car(self) -> None:
        print(f"Продавець {self.name} оформив продаж.")


class Mechanic(Employee):
    def show_info(self) -> None:
        print(
            f"Механік: {self.name} | Зарплата: {self.salary:.0f} грн | "
            f"Досвід: {self.experience} років"
        )

    def repair_car(self, car: Car) -> None:
        car.repair()
        print(
            f"Механік {self.name} відремонтував "
            f"{car.brand} {car.model}."
        )


# Гараж керує чергою ремонту та обліком витрат.
class Garage:
    def __init__(self, name: str, address: str, capacity: int,
                 repair_cost: float, is_open: bool):
        self.name = name
        self.address = address
        self.capacity = capacity
        self.repair_cost = repair_cost
        self.is_open = is_open
        self.mechanics: set[str] = set()
        self.queue: list[Car] = []
        self.__total_cost = 0.0

    @property
    def total_cost(self) -> float:
        return self.__total_cost

    def add_mechanic(self, name: str) -> None:
        self.mechanics.add(name)

    def add_to_queue(self, car: Car) -> None:
        if car.sold:
            print("Проданий автомобіль не можна ремонтувати.")
        elif car.condition == "Справний":
            print("Автомобіль не потребує ремонту.")
        elif car.condition != "Потребує ремонту":
            print("Невідомий стан автомобіля.")
        elif car in self.queue:
            print("Автомобіль уже є в черзі.")
        elif len(self.queue) >= self.capacity:
            print("Гараж заповнений.")
        else:
            self.queue.append(car)
            print("Автомобіль додано до черги.")

    # Знаходить зареєстрованого механіка та виконує ремонт.
    def repair_next(self, employees: list[Employee]) -> None:
        mechanic: Mechanic | None = None

        for employee in employees:
            if (
                isinstance(employee, Mechanic)
                and employee.name in self.mechanics
            ):
                mechanic = employee
                break

        if not self.is_open:
            print("Гараж зачинений.")
        elif not self.queue:
            print("Черга ремонту порожня.")
        elif mechanic is None:
            print("Зареєстрованого механіка не знайдено.")
        else:
            car = self.queue.pop(0)
            mechanic.repair_car(car)
            self.__total_cost += self.repair_cost
            print(f"Вартість ремонту: {self.repair_cost:.0f} грн.")

    def restore_state(self, queue: list[Car], total_cost: float,
                      mechanics: set[str], is_open: bool) -> None:
        self.queue = queue
        self.__total_cost = total_cost
        self.mechanics = mechanics
        self.is_open = is_open


# Зберігає інформацію про окремий продаж автомобіля.
class Sale:
    def __init__(self, number: int, car: Car, customer: Customer,
                 employee: Employee):
        self.number = number
        self.car = car
        self.customer = customer
        self.employee = employee
        self.price = car.price
        self.sale_date = date.today()
        self.is_paid = False

    def mark_paid(self) -> None:
        self.is_paid = True

    def make_receipt(self) -> str:
        return (
            f"Чек №{self.number}: {self.car.brand} {self.car.model} "
            f"— {self.price:.0f} грн"
        )

    def show_info(self) -> None:
        print(
            f"Продаж №{self.number} | {self.customer.name} | "
            f"{self.car.brand} {self.car.model} | Оплачено: {self.is_paid}"
        )


# Головний клас: об'єднує автомобілі, клієнтів, працівників і продажі.
class Showroom:
    def __init__(self, name: str, address: str,
                 storage: StorageInterface, logger: LoggerInterface):
        self.name = name
        self.address = address
        self.storage = storage
        self.logger = logger
        self.is_open = True
        self.cars: list[Car] = []
        self.customers: list[Customer] = []
        self.employees: list[Employee] = []
        self.sales: list[Sale] = []
        self.working_hours: tuple[str, str] = ("09:00", "18:00")

    # Формує структуру даних і передає її класу сховища.
    def save_data(self, garage: Garage | None = None) -> None:
        data: dict[str, Any] = {
            "name": self.name,
            "address": self.address,
            "is_open": self.is_open,
            "working_hours": list(self.working_hours),
            "cars": [
                {
                    "brand": c.brand,
                    "model": c.model,
                    "year": c.year,
                    "price": c.price,
                    "color": c.color,
                    "condition": c.condition,
                    "sold": c.sold,
                }
                for c in self.cars
            ],
            "customers": [
                {
                    "name": c.name,
                    "age": c.age,
                    "balance": c.balance,
                    "phone": c.phone,
                    "city": c.city,
                    "favorite_brand": c.favorite_brand,
                }
                for c in self.customers
            ],
            "employees": [
                {
                    "type": type(e).__name__,
                    "name": e.name,
                    "position": e.position,
                    "salary": e.salary,
                    "phone": e.phone,
                    "experience": e.experience,
                    "commission": e.commission,
                    "sales_count": e.sales_count,
                }
                for e in self.employees
            ],
            "sales": [
                {
                    "number": s.number,
                    "car_index": self.cars.index(s.car),
                    "customer_index": self.customers.index(s.customer),
                    "employee_index": self.employees.index(s.employee),
                    "price": s.price,
                    "sale_date": s.sale_date.isoformat(),
                    "is_paid": s.is_paid,
                }
                for s in self.sales
            ],
        }

        if garage is not None:
            data["garage"] = {
                "queue": [
                    self.cars.index(car)
                    for car in garage.queue
                    if car in self.cars
                ],
                "total_cost": garage.total_cost,
                "mechanics": sorted(garage.mechanics),
                "is_open": garage.is_open,
            }

        self.storage.save(data)
        self.logger.info("Дані автосалону збережено.")

    # Відновлює об’єкти з JSON та перевіряє коректність збережених даних.
    def load_data(self, garage: Garage | None = None) -> None:
        data = self.storage.load()

        if not data:
            return

        try:
            cars_data: Any = data.get("cars", [])
            customers_data: Any = data.get("customers", None)
            employees_data: Any = data.get("employees", None)
            sales_data: Any = data.get("sales", [])

            if not isinstance(cars_data, list) or not isinstance(sales_data, list):
                raise ValueError(
                    "Неправильний формат списку автомобілів або продажів."
                )

            if customers_data is not None and not isinstance(customers_data, list):
                raise ValueError("Неправильний формат списку клієнтів.")

            if employees_data is not None and not isinstance(employees_data, list):
                raise ValueError("Неправильний формат списку працівників.")

            new_cars: list[Car] = []

            for item in cars_data:
                if not isinstance(item, dict):
                    raise ValueError("Неправильний запис автомобіля.")

                car = Car(
                    str(item["brand"]),
                    str(item["model"]),
                    int(item["year"]),
                    float(item["price"]),
                    str(item["color"]),
                    str(item["condition"]),
                )
                car.sold = bool(item.get("sold", False))
                new_cars.append(car)

            # Якщо у старому JSON немає клієнтів, залишаємо початковий список.
            new_customers: list[Customer] = (
                list(self.customers) if customers_data is None else []
            )

            for item in ([] if customers_data is None else customers_data):
                if not isinstance(item, dict):
                    raise ValueError("Неправильний запис клієнта.")

                new_customers.append(
                    Customer(
                        str(item["name"]),
                        int(item["age"]),
                        float(item["balance"]),
                        str(item["phone"]),
                        str(item["city"]),
                        str(item["favorite_brand"]),
                    )
                )

            employee_types: dict[str, type[Employee]] = {
                "Manager": Manager,
                "Salesperson": Salesperson,
                "Mechanic": Mechanic,
            }

            # Якщо у старому JSON немає працівників, залишаємо початковий список.
            new_employees: list[Employee] = (
                list(self.employees) if employees_data is None else []
            )

            for item in ([] if employees_data is None else employees_data):
                if not isinstance(item, dict):
                    raise ValueError("Неправильний запис працівника.")

                employee_type = str(item["type"])

                if employee_type not in employee_types:
                    raise ValueError(f"Невідомий тип працівника: {employee_type}")

                employee_class = employee_types[employee_type]

                employee = employee_class(
                    str(item["name"]),
                    str(item["position"]),
                    float(item["salary"]),
                    str(item["phone"]),
                    int(item["experience"]),
                    float(item["commission"]),
                )

                employee.sales_count = int(item.get("sales_count", 0))
                new_employees.append(employee)

            new_sales: list[Sale] = []

            for item in sales_data:
                if not isinstance(item, dict):
                    raise ValueError("Неправильний запис продажу.")

                car_index = int(item["car_index"])
                customer_index = int(item["customer_index"])
                employee_index = int(item["employee_index"])

                if not (
                    0 <= car_index < len(new_cars)
                    and 0 <= customer_index < len(new_customers)
                    and 0 <= employee_index < len(new_employees)
                ):
                    raise ValueError(
                        "Продаж містить неправильні індекси об'єктів."
                    )

                car: Car = new_cars[car_index]
                customer: Customer = new_customers[customer_index]
                employee: Employee = new_employees[employee_index]

                sale = Sale(
                    int(item["number"]),
                    car,
                    customer,
                    employee,
                )
                sale.price = float(item.get("price", sale.price))
                sale.sale_date = date.fromisoformat(str(item["sale_date"]))
                sale.is_paid = bool(item.get("is_paid", False))
                new_sales.append(sale)

            # Готуємо чергу окремо, щоб не змінювати стан гаража при помилці JSON.
            restored_queue: list[Car] = []
            restored_cost = 0.0
            restored_mechanics: set[str] = set()
            restored_open = True

            if garage is not None and "garage" in data:
                garage_data: Any = data["garage"]

                if not isinstance(garage_data, dict):
                    raise ValueError("Неправильні дані гаража.")

                queue_data: Any = garage_data.get("queue", [])
                mechanics_data: Any = garage_data.get("mechanics", [])

                if (
                    not isinstance(queue_data, list)
                    or not isinstance(mechanics_data, list)
                ):
                    raise ValueError("Неправильна черга або список механіків.")

                for raw_index in queue_data:
                    index = int(raw_index)

                    if not 0 <= index < len(new_cars):
                        raise ValueError(
                            "Неправильний індекс авто в черзі ремонту."
                        )

                    restored_queue.append(new_cars[index])

                restored_cost = float(garage_data.get("total_cost", 0))
                restored_mechanics = {
                    str(name) for name in mechanics_data
                }
                restored_open = bool(garage_data.get("is_open", True))

            # Застосовуємо завантажені дані лише після перевірки всіх розділів.
            self.cars = new_cars
            self.customers = new_customers
            self.employees = new_employees
            self.sales = new_sales
            self.name = str(data.get("name", self.name))
            self.address = str(data.get("address", self.address))
            self.is_open = bool(data.get("is_open", True))

            hours = data.get("working_hours", ["09:00", "18:00"])

            if isinstance(hours, list) and len(hours) == 2:
                self.working_hours = (str(hours[0]), str(hours[1]))

            for customer in self.customers:
                customer.purchased_cars.clear()

            for sale in self.sales:
                sale.customer.purchased_cars.append(sale.car)

            if garage is not None and "garage" in data:
                garage.restore_state(
                    restored_queue,
                    restored_cost,
                    restored_mechanics,
                    restored_open,
                )

            self.logger.info("Дані автосалону завантажено.")

        except (
            KeyError,
            IndexError,
            TypeError,
            ValueError,
            OverflowError,
        ) as error:
            self.logger.error(f"Помилка структури JSON: {error}")
            print("Не вдалося завантажити дані. Перевірте JSON-файл.")

    def show_employees(self) -> None:
        print("\nПрацівники автосалону:")

        for number, employee in enumerate(self.employees, 1):
            print(f"{number}. ", end="")
            employee.show_info()

    def show_catalog(self) -> None:
        if not self.cars:
            print("Каталог порожній.")
            return

        for number, car in enumerate(self.cars, 1):
            print(f"{number}. ", end="")
            car.show_info()

    # Перевіряє умови продажу, обирає працівника та створює запис Sale.
    def sell_car(self, car_index: int, customer_index: int) -> None:
        if not 0 <= car_index < len(self.cars):
            print("Неправильний номер автомобіля.")
            return

        if not 0 <= customer_index < len(self.customers):
            print("Неправильний номер клієнта.")
            return

        car = self.cars[car_index]
        customer = self.customers[customer_index]

        sales_staff: list[Employee] = [
            employee
            for employee in self.employees
            if isinstance(employee, (Manager, Salesperson))
        ]

        if not sales_staff:
            print("Немає працівників для оформлення продажу.")
            return

        employee = min(
            sales_staff,
            key=lambda item: item.sales_count,
        )

        if not customer.buy_car(car):
            print("Продаж неможливий: перевірте вік, баланс і стан авто.")
            self.logger.warning("Продаж автомобіля не відбувся.")
            return

        employee.register_sale()

        if isinstance(employee, (Manager, Salesperson)):
            employee.sell_car()

        sale = Sale(
            len(self.sales) + 1,
            car,
            customer,
            employee,
        )
        sale.mark_paid()
        self.sales.append(sale)

        print(sale.make_receipt())
        print(f"Клієнт: {customer.name} | Працівник: {employee.name}")
        self.logger.info(
            f"Продано автомобіль {car.brand} {car.model}"
        )

    # Виводить загальну статистику продажів, премій і витрат на ремонт.
    def show_report(self, garage: Garage) -> None:
        income = sum(sale.price for sale in self.sales)
        brands = {car.brand for car in self.cars}

        print("\n--- ЗВІТ AutoCity ---")
        print("Продажів:", len(self.sales))
        print("Автомобілів у каталозі:", len(self.cars))
        print("Клієнтів:", len(self.customers))
        print("Працівників:", len(self.employees))
        print("Марки автомобілів:", ", ".join(sorted(brands)))
        print(f"Дохід: {income:.0f} грн")

        for employee in self.employees:
            print(
                f"Премія {employee.name}: "
                f"{employee.calculate_bonus():.0f} грн"
            )

        print(f"Витрати на ремонт: {garage.total_cost:.0f} грн")


# Створює початкові дані та запускає головне меню програми.
def main() -> None:
    storage = JsonStorage("autocity_data.json")
    logger = AppLogger()
    showroom = Showroom("AutoCity", "Вінниця", storage, logger)
    garage = Garage("AutoCity Garage", "Вінниця", 5, 2000, True)

    showroom.cars = [
        Car("BMW", "M5", 2022, 2500000, "Чорний", "Справний"),
        Car("Toyota", "Camry", 2021, 1100000, "Білий", "Справний"),
        Car("Audi", "RS7", 2023, 3200000, "Сірий", "Потребує ремонту"),
        Car("Mercedes", "E63", 2022, 2800000, "Синій", "Справний"),
    ]

    showroom.customers = [
        Customer("Денис", 20, 3000000, "111111", "Вінниця", "BMW"),
        Customer("Саша", 19, 1500000, "222222", "Київ", "Toyota"),
        Customer("Макс", 17, 4000000, "333333", "Львів", "Mercedes"),
    ]

    showroom.employees = [
        Manager("Артем", "Менеджер", 25000, "444444", 3, 5000),
        Salesperson("Олег", "Продавець", 20000, "555555", 2, 4000),
        Mechanic("Іван", "Механік", 22000, "666666", 4, 0),
    ]

    garage.add_mechanic("Іван")
    showroom.load_data(garage)

    # Головний цикл меню працює, доки користувач не обере вихід.
    while True:
        print("\n===== AutoCity =====")
        print("1. Каталог автомобілів")
        print("2. Переглянути клієнтів")
        print("3. Працівники автосалону")
        print("4. Продати автомобіль")
        print("5. Додати авто на ремонт")
        print("6. Відремонтувати авто")
        print("7. Звіт")
        print("0. Зберегти та вийти")

        choice = input("Ваш вибір: ")

        try:
            if choice == "1":
                showroom.show_catalog()

            elif choice == "2":
                for customer in showroom.customers:
                    customer.show_info()

            elif choice == "3":
                showroom.show_employees()

            elif choice == "4":
                showroom.show_catalog()

                if not showroom.cars:
                    continue

                car_index = read_number("Номер автомобіля: ") - 1

                if car_index >= len(showroom.cars):
                    print("Неправильний номер автомобіля.")
                    continue

                for number, customer in enumerate(showroom.customers, 1):
                    print(number, customer.name)

                customer_index = read_number("Номер клієнта: ") - 1

                if customer_index >= len(showroom.customers):
                    print("Неправильний номер клієнта.")
                    continue

                showroom.sell_car(car_index, customer_index)

            elif choice == "5":
                showroom.show_catalog()

                if not showroom.cars:
                    continue

                index = read_number("Номер автомобіля: ") - 1

                if index < len(showroom.cars):
                    garage.add_to_queue(showroom.cars[index])
                else:
                    print("Неправильний номер автомобіля.")

            elif choice == "6":
                garage.repair_next(showroom.employees)

            elif choice == "7":
                showroom.show_report(garage)

            elif choice == "0":
                showroom.save_data(garage)
                print("Дані збережено. До побачення!")
                break

            else:
                print("Невідома команда.")

        except (IndexError, ValueError, OSError) as error:
            print("Сталася помилка:", error)
            logger.error(f"Помилка виконання: {error}")


if __name__ == "__main__":
    main()
