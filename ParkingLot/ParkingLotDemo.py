
"""
Parking Lot System

Vehicle: license_plate, is_parked, size
Spot: number, vehicle, size
ParkingLot: spots
    - park, leave, report_available, report_taken

"""

import unittest
from dataclasses import dataclass, field
from enum import Enum

class Size(Enum):
    COMPACT = 1
    REGULAR = 2
    LARGE = 3

@dataclass
class Vehicle:
    license_plate: int
    size: Size
    is_parked: bool = False


@dataclass
class Spot:
    number: int
    size: Size
    vehicle: Vehicle | None = None


class ParkingLotSystem:
    def __init__(self, spots: list[Spot]):
        spots_map = {}
        for spot in spots:
            spots_map[spot.number] = spot

        self.spots_map: dict[int, Spot] = spots_map
    
    def park(self, vehicle: Vehicle, spot: Spot):
        if spot.vehicle:
            raise ValueError(f"SPOT {spot.number} is already taken")
        if vehicle.is_parked:
            raise ValueError(f"VEHICLE {vehicle.license_plate} is already parked")
        if vehicle.size.value > spot.size.value:
            raise ValueError(f"VEHICLE {vehicle.license_plate} cannot fit in SPOT {spot.number}")
        
        spot.vehicle = vehicle
        vehicle.is_parked = True
    
    def auto_park(self, vehicle: Vehicle) -> Spot | None:
        ordered_spots: list[Spot] = sorted(list(self.spots_map.values()), key=lambda s: s.size.value)
        for spot in ordered_spots:
            if vehicle.size.value <= spot.size.value and not spot.vehicle:
                self.park(vehicle, spot)
                return spot
        return None
    
    def leave(self, spot: Spot):
        if not spot.vehicle:
            raise ValueError(f"SPOT {spot.number} was never taken")

        spot.vehicle.is_parked = False
        spot.vehicle = None
    
    def report_available_spots(self) -> list[Spot]:
        return list(filter(lambda s: s.vehicle is None, self.spots_map.values()))
    
    def report_taken_spots(self) -> list[Spot]:
        return list(filter(lambda s: s.vehicle is not None, self.spots_map.values()))


class TestParkingLotSystem(unittest.TestCase):
    def setUp(self):
        self.vehicles = [Vehicle(1, Size(1)), Vehicle(2, Size(2)), Vehicle(3, Size(3))]
        self.spots = [Spot(1, Size(1)), Spot(2, Size(1)), Spot(3, Size(2)), Spot(4, Size(3))]
        self.parking_lot = ParkingLotSystem(self.spots)

    def test_park(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        
        parking_lot.park(v1, s1)
        self.assertEqual(s1.vehicle, v1)
        
        with self.assertRaises(ValueError):
            parking_lot.park(v1, s2)
        with self.assertRaises(ValueError):
            parking_lot.park(v2, s1)
        with self.assertRaises(ValueError):
            parking_lot.park(v1, s1)
        with self.assertRaises(ValueError):
            parking_lot.park(v3, s2)
        
    def test_leave(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1)
        parking_lot.leave(s1)
        self.assertIsNone(s1.vehicle)
        
        with self.assertRaises(ValueError):
            parking_lot.leave(s2)
            
        parking_lot.park(v1, s2)
        self.assertEqual(s2.vehicle, v1)
    
    def test_report_available_spots(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1)
        parking_lot.park(v2, s3)
        spots = parking_lot.report_available_spots()
        self.assertIn(s2, spots)
        self.assertIn(s4, spots)
        self.assertNotIn(s1, spots)
        self.assertNotIn(s3, spots)
        
    def test_report_taken_spots(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1)
        parking_lot.park(v2, s3)
        spots = parking_lot.report_taken_spots()
        self.assertIn(s1, spots)
        self.assertIn(s3, spots)
        self.assertNotIn(s2, spots)
        self.assertNotIn(s4, spots)

    def test_auto_park(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        s = parking_lot.auto_park(v1)
        self.assertEqual(s, s1)
        s = parking_lot.auto_park(v2)
        self.assertEqual(s, s3)
        with self.assertRaises(ValueError):
            parking_lot.auto_park(v1)
        s = parking_lot.auto_park(v3)
        self.assertEqual(s, s4)
        parking_lot.leave(s1)
        parking_lot.park(Vehicle(10, Size(1)), s1)
        parking_lot.park(Vehicle(11, Size(1)), s2)
        self.assertIsNone(parking_lot.auto_park(v1))

if __name__ == "__main__":
    unittest.main()

