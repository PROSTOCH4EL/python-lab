
import unittest
import os
from AutoCity_3 import Car, Customer, JsonStorage


class TestAutoCity(unittest.TestCase):

    def test_car_availability(self):
        car = Car("BMW", "M5", 2022, 2500000, "Чорний", "Справний")
        self.assertTrue(car.is_available())

    def test_car_repair(self):
        car = Car("Audi", "RS7", 2023, 3200000, "Сірий",
                  "Потребує ремонту")
        car.repair()
        self.assertEqual(car.condition, "Справний")

    def test_customer_buy_car(self):
        car = Car("BMW", "M5", 2022, 100000, "Чорний", "Справний")
        customer = Customer("Денис", 20, 200000, "111", "Вінниця", "BMW")
        self.assertTrue(customer.buy_car(car))
        self.assertTrue(car.sold)

    def test_storage(self):
        filename = "test_data.json"
        storage = JsonStorage(filename)
        data = {"name": "AutoCity"}

        storage.save(data)
        result = storage.load()

        self.assertEqual(result, data)

        if os.path.exists(filename):
            os.remove(filename)


if __name__ == "__main__":
    unittest.main()
