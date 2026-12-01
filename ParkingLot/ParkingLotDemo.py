
"""
Parking Lot System

Vehicle: license_plate, is_parked
Spot: number, vehicle
ParkingLot: vehicles, spots
    - park, leave, report_available, report_taken

"""

import unittest
from dataclasses import dataclass, field


@dataclass
class Vehicle:
    license_plate: int
    is_parked: bool = False


@dataclass
class Spot:
    number: int
    vehicle: Vehicle | None = None


class ParkingLotSystem:
    def __init__(self, spots: list[Spot], vehicles: list[Vehicle]):
        spots_map = {}
        for spot in spots:
            spots_map[spot.number] = spot
        vehicles_map = {}
        for vehicle in vehicles:
            vehicles_map[vehicle.license_plate] = vehicle

        self.spots_map: dict[int, Spot] = spots_map
        self.vehicles_map: dict[int, Vehicle] = vehicles_map
    
    def park(self, vehicle: Vehicle, spot: Spot):
        if spot.vehicle:
            raise ValueError(f"SPOT {spot.number} is already taken")
        if vehicle.is_parked:
            raise ValueError(f"VEHICLE {vehicle.license_plate} is already parked")

        spot.vehicle = vehicle
        vehicle.is_parked = True
    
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
        self.vehicles = [Vehicle(1), Vehicle(2), Vehicle(3)]
        self.spots = [Spot(1), Spot(2), Spot(3), Spot(4)]
        self.parking_lot = ParkingLotSystem(self.spots, self.vehicles)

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
        parking_lot.park(v2, s2)
        spots = parking_lot.report_available_spots()
        self.assertIn(s3, spots)
        self.assertIn(s4, spots)
        self.assertNotIn(s1, spots)
        self.assertNotIn(s2, spots)
        
    def test_report_taken_spots(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1)
        parking_lot.park(v2, s2)
        spots = parking_lot.report_taken_spots()
        self.assertIn(s1, spots)
        self.assertIn(s2, spots)
        self.assertNotIn(s3, spots)
        self.assertNotIn(s4, spots)


if __name__ == "__main__":
    unittest.main()

