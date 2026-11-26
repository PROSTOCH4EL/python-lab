from datetime import date


def read_number(message: str, minimum: int = 1) -> int:
    while True:
        try:
            number = int(input(message))
            if number >= minimum:
                return number
            print(f"Введіть число не менше {minimum}.")
        except ValueError:
            print("Потрібно ввести ціле число.")


# Дані автомобіля та основні дії з ним.
class Car:
    def __init__(self, brand: str, model: str, year: int,
                 price: float, color: str, condition: str):
        self.brand: str = brand
        self.model: str = model
        self.year: int = year
        self.price: float = price
        self.color: str = color
        self.condition: str = condition
        self.sold: bool = False

    def show_info(self) -> None:
        status = "Продано" if self.sold else "У продажу"
        print(f"{self.brand} {self.model} | {self.year} | "
              f"{self.price:.0f} грн | {self.condition} | {status}")

    def repair(self) -> None:
        self.condition = "Справний"

    def is_available(self) -> bool:
        return not self.sold and self.condition == "Справний"


# Клієнт, його кошти та придбані автомобілі.
class Customer:
    def __init__(self, name: str, age: int, balance: float,
                 phone: str, city: str, favorite_brand: str):
        self.name: str = name
        self.age: int = age
        self.balance: float = balance
        self.phone: str = phone
        self.city: str = city
        self.favorite_brand: str = favorite_brand
        self.purchased_cars: list[Car] = []

    def can_buy(self, car: Car) -> bool:
        return self.age >= 18 and self.balance >= car.price and car.is_available()

    def buy_car(self, car: Car) -> bool:
        if not self.can_buy(car):
            return False
        self.balance -= car.price
        self.purchased_cars.append(car)
        car.sold = True
        return True

    def show_info(self) -> None:
        print(f"{self.name} | {self.age} років | {self.city} | "
              f"Баланс: {self.balance:.0f} грн")


# Працівник автосалону та його робочі показники.
class Employee:
    def __init__(self, name: str, position: str, salary: float,
                 phone: str, experience: int, commission: float):
        self.name: str = name
        self.position: str = position
        self.salary: float = salary
        self.phone: str = phone
        self.experience: int = experience
        self.commission: float = commission
        self.sales_count: int = 0
        self.skills: set[str] = {"Продаж", "Консультація"}

    def register_sale(self) -> None:
        self.sales_count += 1

    @staticmethod
    def repair_car(car: Car) -> None:
        car.repair()

    def calculate_bonus(self) -> float:
        return self.sales_count * self.commission


# Гараж з чергою автомобілів на ремонт.
class Garage:
    # Створюємо гараж, задаємо місткість і список механіків.
    def __init__(self, name: str, address: str, capacity: int,
                 repair_cost: float, is_open: bool):
        self.name: str = name
        self.address: str = address
        self.capacity: int = capacity
        self.repair_cost: float = repair_cost
        self.is_open: bool = is_open
        self.mechanics: set[str] = set()
        self.queue: list[Car] = []
        self.total_cost: float = 0

    # Додаємо механіка до множини, щоб імена не повторювалися.
    def add_mechanic(self, name: str) -> None:
        self.mechanics.add(name)

    # Перевіряємо автомобіль і додаємо його в чергу на ремонт.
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

    # Беремо перше авто з черги та автоматично призначаємо механіка.
    def repair_next(self, employees: list[Employee]) -> None:
        mechanic = next(
            (employee for employee in employees
             if employee.position == "Механік" and employee.name in self.mechanics),
            None
        )
        if not self.is_open:
            print("Гараж зачинений.")
        elif not self.queue:
            print("Черга ремонту порожня.")
        elif mechanic is None:
            print("Зареєстрованого механіка не знайдено.")
        else:
            car = self.queue.pop(0)
            mechanic.repair_car(car)
            self.total_cost += self.repair_cost
            print(f"Механік {mechanic.name} відремонтував {car.brand} {car.model}.")


# Інформація про оформлений продаж.
class Sale:
    # Зберігаємо всі дані конкретного продажу.
    def __init__(self, number: int, car: Car,
                 customer: Customer, employee: Employee):
        self.number: int = number
        self.car: Car = car
        self.customer: Customer = customer
        self.employee: Employee = employee
        self.price: float = car.price
        self.sale_date: date = date.today()
        self.is_paid: bool = False

    # Позначаємо, що клієнт оплатив автомобіль.
    def mark_paid(self) -> None:
        self.is_paid = True

    # Формуємо короткий текст чека для виведення на екран.
    def make_receipt(self) -> str:
        return (f"Чек №{self.number}: {self.car.brand} "
                f"{self.car.model} — {self.price:.0f} грн")

    # Виводимо інформацію про продаж.
    def show_info(self) -> None:
        print(f"Продаж №{self.number} | {self.customer.name} | "
              f"{self.car.brand} {self.car.model} | Оплачено: {self.is_paid}")


# Головний клас: каталог, клієнти, працівники, продажі та граф.
class Showroom:
    # Створюємо автосалон і готуємо його основні дані.
    def __init__(self, name: str, address: str):
        self.name: str = name
        self.address: str = address
        self.is_open: bool = True
        # Списки зберігають основні об’єкти автосалону.
        self.cars: list[Car] = []
        self.customers: list[Customer] = []
        self.employees: list[Employee] = []
        self.sales: list[Sale] = []
        self.working_hours: tuple[str, str] = ("09:00", "18:00")  # Час роботи.
        # Граф: місця та відстані між ними в кілометрах.
        self.graph: dict[str, dict[str, int]] = {
            "AutoCity": {"Garage": 2, "PartsShop": 4},
            "Garage": {"AutoCity": 2, "CarWash": 5},
            "PartsShop": {"AutoCity": 4, "CarWash": 1},
            "CarWash": {"Garage": 5, "PartsShop": 1}
        }

    # Показуємо працівників разом з їхніми посадами.
    def show_employees(self) -> None:
        print("\nПрацівники автосалону:")
        for number, employee in enumerate(self.employees, 1):
            print(f"{number}. {employee.name} — {employee.position}")

    # Виводимо всі автомобілі, які є в каталозі.
    def show_catalog(self) -> None:
        if not self.cars:
            print("Каталог порожній.")
            return
        for number, car in enumerate(self.cars, 1):
            print(f"{number}. ", end="")
            car.show_info()

    # Оформлюємо продаж; працівник вибирається автоматично.
    def sell_car(self, car_index: int, customer_index: int) -> None:
        car = self.cars[car_index]
        customer = self.customers[customer_index]

        # Менеджер або продавець призначається автоматично за кількістю продажів.
        sales_staff = [employee for employee in self.employees
                       if employee.position in ("Менеджер", "Продавець")]
        if not sales_staff:
            print("Немає працівників для оформлення продажу.")
            return
        employee = min(sales_staff, key=lambda item: item.sales_count)

        if not customer.buy_car(car):
            print("Продаж неможливий: перевірте вік, баланс і стан авто.")
            return

        employee.register_sale()
        sale = Sale(len(self.sales) + 1, car, customer, employee)
        sale.mark_paid()
        self.sales.append(sale)
        print(sale.make_receipt())
        print(f"Клієнт: {customer.name} | Працівник: {employee.name} ({employee.position})")

    # Знаходимо найкоротший шлях від автосалону до обраного місця.
    def shortest_route(self, destination: str) -> None:
        if destination not in self.graph:
            print("Такого місця немає.")
            return

        # Спочатку всі відстані невідомі, крім початкової точки.
        distances = {place: float("inf") for place in self.graph}
        previous: dict[str, str] = {}
        distances["AutoCity"] = 0
        unvisited = set(self.graph)

        # Послідовно обираємо найближчу ще не відвідану точку.
        while unvisited:
            current = min(unvisited, key=lambda place: distances[place])
            unvisited.remove(current)

            if distances[current] == float("inf") or current == destination:
                break

            # Перевіряємо, чи можна дістатися до сусіда коротшим шляхом.
            for neighbor, distance in self.graph[current].items():
                new_distance = distances[current] + distance
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    previous[neighbor] = current

        if distances[destination] == float("inf"):
            print("Маршрут не знайдено.")
            return

        # Відновлюємо маршрут у зворотному напрямку та розвертаємо його.
        route = [destination]
        while route[-1] != "AutoCity":
            route.append(previous[route[-1]])
        route.reverse()

        print("Маршрут:", " -> ".join(route))
        print("Відстань:", distances[destination], "км")

    # Підраховуємо продажі, дохід, марки авто та премії працівників.
    def show_report(self) -> None:
        income = sum(sale.price for sale in self.sales)
        brands = {car.brand for car in self.cars}

        print("\n--- ЗВІТ АВТОСАЛОНУ ---")
        print("Продажів:", len(self.sales))
        print("Автомобілів у каталозі:", len(self.cars))
        print("Клієнтів:", len(self.customers))
        print("Працівників:", len(self.employees))
        print("Марки автомобілів:", ", ".join(sorted(brands)))
        print(f"Дохід: {income:.0f} грн")
        for employee in self.employees:
            print(f"Премія {employee.name}: {employee.calculate_bonus():.0f} грн")


def main() -> None:
    # Створюємо автосалон і гараж.
    showroom = Showroom("AutoCity", "Вінниця")
    garage = Garage("AutoCity Garage", "Вінниця", 5, 2000, True)

    # Початковий список автомобілів для демонстрації програми.
    showroom.cars = [
        Car("BMW", "M5", 2022, 2500000, "Чорний", "Справний"),
        Car("Toyota", "Camry", 2021, 1100000, "Білий", "Справний"),
        Car("Audi", "RS7", 2023, 3200000, "Сірий", "Потребує ремонту"),
        Car("Mercedes", "E63", 2022, 2800000, "Синій", "Справний")
    ]

    # Початкові дані клієнтів: вік, баланс і вподобання.
    showroom.customers = [
        Customer("Денис", 20, 3000000, "111111", "Вінниця", "BMW"),
        Customer("Саша", 19, 1500000, "222222", "Київ", "Toyota"),
        Customer("Макс", 17, 4000000, "333333", "Львів", "Mercedes")
    ]

    # Працівники автосалону: менеджер, продавець і механік.
    showroom.employees = [
        Employee("Артем", "Менеджер", 25000, "444444", 3, 5000),
        Employee("Олег", "Продавець", 20000, "555555", 2, 4000),
        Employee("Іван", "Механік", 22000, "666666", 4, 0)
    ]

    # Реєструємо механіка, який виконуватиме ремонт.
    garage.add_mechanic("Іван")

    # Головне меню працює, доки користувач не вибере вихід.
    while True:
        print("\n===== АВТОСАЛОН =====")
        print("1. Каталог автомобілів")
        print("2. Переглянути клієнтів")
        print("3. Працівники автосалону")
        print("4. Продати автомобіль")
        print("5. Додати авто на ремонт")
        print("6. Відремонтувати авто")
        print("7. Найкоротший маршрут (граф)")
        print("8. Звіт")
        print("0. Вихід")

        # Отримуємо команду та виконуємо відповідний пункт меню.
        choice = input("Ваш вибір: ")

        if choice == "1":
            showroom.show_catalog()

        elif choice == "2":
            for customer in showroom.customers:
                customer.show_info()

        elif choice == "3":
            showroom.show_employees()

        # Для продажу користувач обирає авто та клієнта.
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

        # Додаємо вибраний автомобіль до черги ремонту.
        elif choice == "5":
            showroom.show_catalog()
            index = read_number("Номер автомобіля: ") - 1
            if index < len(showroom.cars):
                garage.add_to_queue(showroom.cars[index])
            else:
                print("Неправильний номер автомобіля.")

        # Ремонтуємо наступний автомобіль без ручного вибору механіка.
        elif choice == "6":
            garage.repair_next(showroom.employees)

        # Користувач обирає місце, до якого потрібно знайти шлях.
        elif choice == "7":
            print("1. Garage")
            print("2. PartsShop")
            print("3. CarWash")
            destinations = {"1": "Garage", "2": "PartsShop", "3": "CarWash"}
            destination = input("Куди прокласти маршрут? ")
            if destination in destinations:
                showroom.shortest_route(destinations[destination])
            else:
                print("Неправильний вибір.")

        elif choice == "8":
            showroom.show_report()

        elif choice == "0":
            print("Дякуємо за користування автосалоном!")
            break

        else:
            print("Невідома команда.")


if __name__ == "__main__":
    main()
