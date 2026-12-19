
from datetime import date
from abc import ABC, abstractmethod
import json
import logging


# Налаштування логування.
logging.basicConfig(
    filename="autocity.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


# Перевірка введення числа.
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


# Інтерфейс сховища.
class StorageInterface(ABC):

    @abstractmethod
    def save(self, data: dict) -> None:
        pass

    @abstractmethod
    def load(self) -> dict:
        pass


# Інтерфейс логування.
class LoggerInterface(ABC):

    @abstractmethod
    def info(self, message: str) -> None:
        pass

    @abstractmethod
    def error(self, message: str) -> None:
        pass

    @abstractmethod
    def warning(self, message: str) -> None:
        pass


# Реалізація логування.
class AppLogger(LoggerInterface):

    def info(self, message: str) -> None:
        logging.info(message)

    def error(self, message: str) -> None:
        logging.error(message)

    def warning(self, message: str) -> None:
        logging.warning(message)


# Робота з JSON-файлом.
class JsonStorage(StorageInterface):

    def __init__(self, filename: str):
        self.filename = filename

    def save(self, data: dict) -> None:
        try:
            with open(self.filename, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
        except OSError as error:
            logging.error("Помилка збереження: %s", error)
            raise

    def load(self) -> dict:
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                return json.load(file)
        except FileNotFoundError:
            return {}
        except (OSError, json.JSONDecodeError) as error:
            logging.error("Помилка читання файлу: %s", error)
            return {}


# Клас автомобіля.
class Car:

    def __init__(self, brand: str, model: str, year: int,
                 price: float, color: str, condition: str):
        self.brand = brand
        self.model = model
        self.year = year
        self.price = price
        self.color = color
        self.condition = condition
        self.sold = False

    def show_info(self) -> None:
        status = "Продано" if self.sold else "У продажу"
        print(f"{self.brand} {self.model} | {self.year} | "
              f"{self.price:.0f} грн | {self.condition} | {status}")

    def repair(self) -> None:
        self.condition = "Справний"

    def is_available(self) -> bool:
        return not self.sold and self.condition == "Справний"


# Клас клієнта.
class Customer:

    def __init__(self, name: str, age: int, balance: float,
                 phone: str, city: str, favorite_brand: str):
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
        return (self.age >= 18 and self.__balance >= car.price
                and car.is_available())

    def buy_car(self, car: Car) -> bool:
        if not self.can_buy(car):
            return False

        self.__balance -= car.price
        self.purchased_cars.append(car)
        car.sold = True
        return True

    def show_info(self) -> None:
        print(f"{self.name} | {self.age} років | {self.city} | "
              f"Баланс: {self.__balance:.0f} грн")


# Абстрактний клас працівника.
class Employee(ABC):

    def __init__(self, name: str, position: str, salary: float,
                 phone: str, experience: int, commission: float):
        self.name = name
        self.position = position
        self._salary = salary
        self.phone = phone
        self.experience = experience
        self.commission = commission
        self.sales_count = 0
        self.skills: set[str] = {"Продаж", "Консультація"}

    def register_sale(self) -> None:
        self.sales_count += 1

    def calculate_bonus(self) -> float:
        return self.sales_count * self.commission

    @abstractmethod
    def show_info(self) -> None:
        pass


class Manager(Employee):

    def show_info(self) -> None:
        print(f"Менеджер: {self.name} | "
              f"Зарплата: {self._salary:.0f} грн | "
              f"Продажів: {self.sales_count}")

    def sell_car(self) -> None:
        print(f"Менеджер {self.name} оформив продаж.")


class Salesperson(Employee):

    def show_info(self) -> None:
        print(f"Продавець: {self.name} | "
              f"Зарплата: {self._salary:.0f} грн | "
              f"Продажів: {self.sales_count}")

    def sell_car(self) -> None:
        print(f"Продавець {self.name} оформив продаж.")


class Mechanic(Employee):

    def show_info(self) -> None:
        print(f"Механік: {self.name} | "
              f"Зарплата: {self._salary:.0f} грн | "
              f"Досвід: {self.experience} років")

    def repair_car(self, car: Car) -> None:
        car.repair()
        print(f"Механік {self.name} відремонтував "
              f"{car.brand} {car.model}.")


# Клас гаража.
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
        self.__total_cost = 0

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
        elif car in self.queue:
            print("Автомобіль уже є в черзі.")
        elif len(self.queue) >= self.capacity:
            print("Гараж заповнений.")
        else:
            self.queue.append(car)
            print("Автомобіль додано до черги.")

    def repair_next(self, employees: list[Employee]) -> None:
        mechanic: Mechanic | None = None

        for employee in employees:
            if isinstance(employee, Mechanic) and employee.name in self.mechanics:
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


# Клас продажу.
class Sale:

    def __init__(self, number: int, car: Car,
                 customer: Customer, employee: Employee):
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
        return (f"Чек №{self.number}: {self.car.brand} "
                f"{self.car.model} — {self.price:.0f} грн")

    def show_info(self) -> None:
        print(f"Продаж №{self.number} | {self.customer.name} | "
              f"{self.car.brand} {self.car.model} | "
              f"Оплачено: {self.is_paid}")


# Головний клас автосалону.
class Showroom:

    def __init__(self, name: str, address: str,
                 storage: StorageInterface,
                 logger: LoggerInterface):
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

    # Збереження даних автомобілів.
    def save_data(self) -> None:
        data = {
            "name": self.name,
            "address": self.address,
            "cars": [
                {
                    "brand": car.brand,
                    "model": car.model,
                    "year": car.year,
                    "price": car.price,
                    "color": car.color,
                    "condition": car.condition,
                    "sold": car.sold
                }
                for car in self.cars
            ]
        }

        self.storage.save(data)
        self.logger.info("Дані автосалону збережено.")

    # Завантаження даних автомобілів.
    def load_data(self) -> None:
        data = self.storage.load()

        if not data or "cars" not in data:
            return

        self.cars = []

        for item in data["cars"]:
            car = Car(
                item["brand"], item["model"], item["year"],
                item["price"], item["color"], item["condition"]
            )
            car.sold = item.get("sold", False)
            self.cars.append(car)

        self.logger.info("Дані автосалону завантажено.")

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

    def sell_car(self, car_index: int, customer_index: int) -> None:
        car = self.cars[car_index]
        customer = self.customers[customer_index]

        sales_staff = [
            employee for employee in self.employees
            if isinstance(employee, (Manager, Salesperson))
        ]

        if not sales_staff:
            print("Немає працівників для оформлення продажу.")
            return

        employee = min(sales_staff, key=lambda item: item.sales_count)

        if not customer.buy_car(car):
            print("Продаж неможливий: перевірте вік, баланс і стан авто.")
            self.logger.warning("Продаж автомобіля не відбувся.")
            return

        employee.register_sale()
        employee.sell_car()

        sale = Sale(len(self.sales) + 1, car, customer, employee)
        sale.mark_paid()
        self.sales.append(sale)

        print(sale.make_receipt())
        print(f"Клієнт: {customer.name} | Працівник: {employee.name}")
        self.logger.info(
            f"Продано автомобіль {car.brand} {car.model}"
        )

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
            print(f"Премія {employee.name}: "
                  f"{employee.calculate_bonus():.0f} грн")

        print(f"Витрати на ремонт: {garage.total_cost:.0f} грн")


# Головна функція програми.
def main() -> None:
    storage = JsonStorage("autocity_data.json")
    logger = AppLogger()

    # Передача залежностей через Dependency Injection.
    showroom = Showroom("AutoCity", "Вінниця", storage, logger)
    garage = Garage("AutoCity Garage", "Вінниця", 5, 2000, True)

    showroom.cars = [
        Car("BMW", "M5", 2022, 2500000, "Чорний", "Справний"),
        Car("Toyota", "Camry", 2021, 1100000, "Білий", "Справний"),
        Car("Audi", "RS7", 2023, 3200000, "Сірий", "Потребує ремонту"),
        Car("Mercedes", "E63", 2022, 2800000, "Синій", "Справний")
    ]

    showroom.customers = [
        Customer("Денис", 20, 3000000, "111111", "Вінниця", "BMW"),
        Customer("Саша", 19, 1500000, "222222", "Київ", "Toyota"),
        Customer("Макс", 17, 4000000, "333333", "Львів", "Mercedes")
    ]

    showroom.employees = [
        Manager("Артем", "Менеджер", 25000, "444444", 3, 5000),
        Salesperson("Олег", "Продавець", 20000, "555555", 2, 4000),
        Mechanic("Іван", "Механік", 22000, "666666", 4, 0)
    ]

    garage.add_mechanic("Іван")

    # Завантаження попередньо збережених даних.
    showroom.load_data()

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
                showroom.save_data()
                print("Дані збережено. До побачення!")
                break

            else:
                print("Невідома команда.")

        except (IndexError, ValueError, OSError) as error:
            print("Сталася помилка:", error)
            logger.error(f"Помилка виконання: {error}")


if __name__ == "__main__":
    main()
