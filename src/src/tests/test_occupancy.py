import unittest

from src.occupancy import (
    calculate_occupancy,
    calculate_crowding_percentage
)

from src.crowding import (
    classify_crowding,
    identify_crowded_buses,
    identify_crowded_stops
)


class TestOccupancy(unittest.TestCase):

    def test_calculate_occupancy(self):
        data = [{
            "previous_occupancy": 20,
            "boarding": 15,
            "alighting": 5
        }]

        result = calculate_occupancy(data)

        self.assertEqual(result[0]["occupancy"], 30)

    def test_crowding_percentage(self):
        result = calculate_crowding_percentage(30, 40)

        self.assertEqual(result, 75.0)

    def test_crowding_level(self):
        self.assertEqual(classify_crowding(30), "Low")
        self.assertEqual(classify_crowding(60), "Moderate")
        self.assertEqual(classify_crowding(75), "High")
        self.assertEqual(classify_crowding(95), "Very high")
        self.assertEqual(classify_crowding(110), "Over capacity")

    def test_negative_occupancy(self):
        data = [{
            "previous_occupancy": 5,
            "boarding": 0,
            "alighting": 10
        }]

        with self.assertRaises(ValueError):
            calculate_occupancy(data)

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            calculate_crowding_percentage(20, 0)

    def test_invalid_passenger_count(self):
        data = [{
            "previous_occupancy": -5,
            "boarding": 10,
            "alighting": 2
        }]

        with self.assertRaises(ValueError):
            calculate_occupancy(data)

    def test_identify_crowded_buses(self):
        data = [{
            "previous_occupancy": 20,
            "boarding": 15,
            "alighting": 5,
            "capacity": 40
        }]

        result = identify_crowded_buses(data)

        self.assertEqual(result[0]["crowding_level"], "High")

    def test_identify_crowded_stops(self):
        data = [
            {"stop_id": "S1", "boarding": 20},
            {"stop_id": "S2", "boarding": 10},
            {"stop_id": "S1", "boarding": 15}
        ]

        result = identify_crowded_stops(data)

        self.assertEqual(result[0]["stop_id"], "S1")
        self.assertEqual(result[0]["total_boarding"], 35)


if __name__ == "__main__":
    unittest.main()
