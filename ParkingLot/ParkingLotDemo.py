

"""
Parking Lot System

Vehicle: license_plate, is_parked, size
Spot: number, vehicle, size
ParkingLot: spots, revenue, revenue_map
    - park, leave, report_available, report_taken

s1
s2
s3
$2/hr fee, nearest hour
check total revenues

spot: +start_time
ParkingLot: +revenue

s4
prcing change
change to enum
COMPACT = 1/hr
REGULAR = 2/hr
LARGE   = 3/hr

generate summary
for each size, show number of spots, number of taken, total revenue earned
ParkingLot: +revenue_map
"""

import unittest
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import math


class Size(Enum):
    COMPACT = 1
    REGULAR = 2
    LARGE = 3
    
    def hourly_rate(self) -> int:
        return {
            Size.COMPACT: 1,
            Size.REGULAR: 2,
            Size.LARGE: 3
        }[self]
        
        
@dataclass
class Vehicle:
    license_plate: int
    size: Size
    is_parked: bool = False


@dataclass
class Spot:
    number: int
    size: Size
    start_time: datetime | None = None
    vehicle: Vehicle | None = None


class ParkingLotSystem:
    def __init__(self, spots: list[Spot]):
        spots_map = {}
        for spot in spots:
            spots_map[spot.number] = spot

        self.spots_map: dict[int, Spot] = spots_map
        self.revenue = 0
        self.revenue_map: dict[Size, int] = {Size.COMPACT: 0, Size.REGULAR: 0, Size.LARGE: 0}
    
    def park(self, vehicle: Vehicle, spot: Spot, start_time: datetime):
        if spot.vehicle:
            raise ValueError(f"SPOT {spot.number} is already taken")
        if vehicle.is_parked:
            raise ValueError(f"VEHICLE {vehicle.license_plate} is already parked")
        if vehicle.size.value > spot.size.value:
            raise ValueError(f"VEHICLE {vehicle.license_plate} cannot fit in SPOT {spot.number}")
        
        spot.vehicle = vehicle
        spot.start_time = start_time
        vehicle.is_parked = True
    
    def auto_park(self, vehicle: Vehicle, start_time: datetime) -> Spot | None:
        ordered_spots: list[Spot] = sorted(list(self.spots_map.values()), key=lambda s: s.size.value)
        for spot in ordered_spots:
            if vehicle.size.value <= spot.size.value and not spot.vehicle:
                self.park(vehicle, spot, start_time)
                return spot
        return None
    
    def leave(self, spot: Spot, end_time: datetime):
        if not spot.vehicle:
            raise ValueError(f"SPOT {spot.number} was never taken")

        spot.vehicle.is_parked = False
        spot.vehicle = None
        revenue = math.ceil((end_time - spot.start_time).total_seconds() / 3600) * spot.size.hourly_rate()
        self.revenue += revenue
        self.revenue_map[spot.size] += revenue
        spot.start_time = None
    
    def report_available_spots(self) -> list[Spot]:
        return list(filter(lambda s: s.vehicle is None, self.spots_map.values()))
    
    def report_taken_spots(self) -> list[Spot]:
        return list(filter(lambda s: s.vehicle is not None, self.spots_map.values()))
    
    def report_summary(self):
        """for each size, show how many spots, how many are occupied, total revenue earned from that size"""
        occupied = {Size.COMPACT: 0, Size.REGULAR: 0, Size.LARGE: 0}
        spots = {Size.COMPACT: 0, Size.REGULAR: 0, Size.LARGE: 0}
        for number in self.spots_map.keys():
            spot = self.spots_map[number]
            occupied[spot.size] += 1 if spot.vehicle is not None else 0
            spots[spot.size] += 1
        return {"occupied": occupied, "spots": spots, "revenue": self.revenue_map}
        

class TestParkingLotSystem(unittest.TestCase):
    def setUp(self):
        self.vehicles = [Vehicle(1, Size(1)), Vehicle(2, Size(2)), Vehicle(3, Size(3))]
        self.spots = [Spot(1, Size(1)), Spot(2, Size(1)), Spot(3, Size(2)), Spot(4, Size(3))]
        self.parking_lot = ParkingLotSystem(self.spots)

    def test_park(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        
        parking_lot.park(v1, s1, datetime(2026, 1, 1, 1, 0))
        self.assertEqual(s1.vehicle, v1)
        
        with self.assertRaises(ValueError):
            parking_lot.park(v1, s2, datetime(2026, 1, 1, 1, 0))
        with self.assertRaises(ValueError):
            parking_lot.park(v2, s1, datetime(2026, 1, 1, 1, 0))
        with self.assertRaises(ValueError):
            parking_lot.park(v1, s1, datetime(2026, 1, 1, 1, 0))
        with self.assertRaises(ValueError):
            parking_lot.park(v3, s2, datetime(2026, 1, 1, 1, 0))
        
    def test_leave(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1, datetime(2026, 1, 1, 1, 0))
        parking_lot.leave(s1, datetime(2026, 1, 1, 1, 0))
        self.assertIsNone(s1.vehicle)
        
        with self.assertRaises(ValueError):
            parking_lot.leave(s2, datetime(2026, 1, 1, 1, 0))
            
        parking_lot.park(v1, s2, datetime(2026, 1, 1, 1, 0))
        self.assertEqual(s2.vehicle, v1)
    
    def test_report_available_spots(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1, datetime(2026, 1, 1, 1, 0))
        parking_lot.park(v2, s3, datetime(2026, 1, 1, 1, 0))
        spots = parking_lot.report_available_spots()
        self.assertIn(s2, spots)
        self.assertIn(s4, spots)
        self.assertNotIn(s1, spots)
        self.assertNotIn(s3, spots)
        
    def test_report_taken_spots(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1, datetime(2026, 1, 1, 1, 0))
        parking_lot.park(v2, s3, datetime(2026, 1, 1, 1, 0))
        spots = parking_lot.report_taken_spots()
        self.assertIn(s1, spots)
        self.assertIn(s3, spots)
        self.assertNotIn(s2, spots)
        self.assertNotIn(s4, spots)

    def test_auto_park(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        s = parking_lot.auto_park(v1, datetime(2026, 1, 1, 1, 0))
        self.assertEqual(s, s1)
        s = parking_lot.auto_park(v2, datetime(2026, 1, 1, 1, 0))
        self.assertEqual(s, s3)
        with self.assertRaises(ValueError):
            parking_lot.auto_park(v1, datetime(2026, 1, 1, 1, 0))
        s = parking_lot.auto_park(v3, datetime(2026, 1, 1, 1, 0))
        self.assertEqual(s, s4)
        parking_lot.leave(s1, datetime(2026, 1, 1, 1, 0))
        parking_lot.park(Vehicle(10, Size(1)), s1, datetime(2026, 1, 1, 1, 0))
        parking_lot.park(Vehicle(11, Size(1)), s2, datetime(2026, 1, 1, 1, 0))
        self.assertIsNone(parking_lot.auto_park(v1, datetime(2026, 1, 1, 1, 0)))
        
    def test_revenue(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1, datetime(2026, 1, 1, 1, 0))
        parking_lot.leave(s1, datetime(2026, 1, 1, 3, 0))
        self.assertEqual(parking_lot.revenue, 2)
        parking_lot.park(v2, s3, datetime(2026, 1, 1, 1, 0))
        self.assertEqual(parking_lot.revenue, 2)
        parking_lot.leave(s3, datetime(2026, 1, 1, 3, 30))
        self.assertEqual(parking_lot.revenue, 8)
        parking_lot.park(v3, s4, datetime(2026, 1, 1, 1, 0))
        parking_lot.leave(s4, datetime(2026, 1, 1, 3, 30))
        self.assertEqual(parking_lot.revenue, 17)

    def test_report_summary(self):
        [v1,v2,v3], [s1,s2,s3,s4], parking_lot = self.vehicles, self.spots, self.parking_lot
        parking_lot.park(v1, s1, datetime(2026, 1, 1, 1, 0))
        parking_lot.leave(s1, datetime(2026, 1, 1, 3, 0))
        parking_lot.park(v2, s3, datetime(2026, 1, 1, 1, 0))
        parking_lot.leave(s3, datetime(2026, 1, 1, 3, 30))
        parking_lot.park(v3, s4, datetime(2026, 1, 1, 1, 0))
        parking_lot.leave(s4, datetime(2026, 1, 1, 3, 30))
        parking_lot.park(v1, s1, datetime(2026, 1, 1, 1, 0))
        parking_lot.park(v2, s3, datetime(2026, 1, 1, 1, 0))

        report_summary = parking_lot.report_summary()
        self.assertEqual(report_summary["occupied"][Size.COMPACT], 1)
        self.assertEqual(report_summary["occupied"][Size.REGULAR], 1)
        self.assertEqual(report_summary["revenue"][Size.COMPACT], 2)
        self.assertEqual(report_summary["revenue"][Size.REGULAR], 6)
        self.assertEqual(report_summary["revenue"][Size.LARGE], 9)
        self.assertEqual(report_summary["spots"][Size.COMPACT], 2)
        self.assertEqual(report_summary["spots"][Size.REGULAR], 1)
        self.assertEqual(report_summary["spots"][Size.LARGE], 1)

if __name__ == "__main__":
    unittest.main()

