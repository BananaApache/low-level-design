
"""
Elevator System

s1
> system with elevator
> starts with a number of floors

s2
> model an elevator status

s3
> report all floor, status, destination if busy
> track all pending requests
> track total trips per elevator
> summary report: total trips per elevator, total requests pending, idle count and busy count

Status(Enum): WAITING, BUSY
Elevator: floor, going_to, status, total_trips
ElevatorSystem: elevators, floors, requests
    - closest, call, complete_trip

"""

from dataclasses import dataclass, field
from collections import deque
from enum import Enum
import unittest


class Status(Enum):
    WAITING = 1
    BUSY = 2


@dataclass
class Elevator:
    floor: int = 1
    going_to: int = field(init=False, default=None)
    status: Status = field(init=False, default=Status.WAITING)
    total_trips: int = field(init=False, default=0)


class ElevatorSystem:
    def __init__(self, floors: int, elevators: list[Elevator]):
        self.floors: int = floors
        self.elevators: list[Elevator] = elevators
        self.requests: deque[tuple[int, int]] = deque() # (from_floor, to_floor)
        
    def closest(self, floor: int) -> Elevator | None:
        min_delta = self.floors + 1
        closest_elevator = None
        for elevator in self.elevators:
            if elevator.status == Status.WAITING and abs(floor - elevator.floor) < min_delta:
                min_delta = abs(floor - elevator.floor)
                closest_elevator = elevator
        return closest_elevator
    
    def call(self, from_floor: int, to_floor: int) -> tuple[bool, Elevator | None]:
        if not (1 <= from_floor <= self.floors):
            raise ValueError(f"{from_floor} not in range")
        if not (1 <= to_floor <= self.floors):
            raise ValueError(f"{to_floor} not in range")
        if from_floor == to_floor:
            raise ValueError(f"already at floor")
        
        elevator = self.closest(from_floor)
        if elevator:
            elevator.status = Status.BUSY
            elevator.floor = from_floor
            elevator.going_to = to_floor
            return (True, elevator)
        else:
            self.requests.append( (from_floor, to_floor) )
            return (False, None)
    
    def complete_trip(self, elevator: Elevator):
        if elevator.status != Status.BUSY:
            raise ValueError(f"Status was not busy")
        
        elevator.floor = elevator.going_to
        elevator.status = Status.WAITING
        elevator.going_to = None
        elevator.total_trips += 1
        
        if self.requests:
            from_floor, to_floor = self.requests.popleft()
            self.call(from_floor, to_floor)

    def get_summary_report(self) -> dict:
        total_trips = sum( e.total_trips for e in self.elevators )
        waiting_count = sum( 1 for e in self.elevators if e.status == Status.WAITING )
        busy_count = sum( 1 for e in self.elevators if e.status == Status.BUSY )
        return {
            "total_trips": total_trips,
            "requests": len(self.requests),
            "waiting": waiting_count,
            "busy": busy_count
        }


class TestClass(unittest.TestCase):
    def setUp(self):
        self.elevator1 = Elevator()
        self.elevator2 = Elevator()
        self.elevator3 = Elevator()
        self.elevator_system = ElevatorSystem(10, [self.elevator1, self.elevator2, self.elevator3])
    
    def test_closest(self):
        elevator_system, [e1, e2, e3] = self.elevator_system, self.elevator_system.elevators
        elevator_system.call(1, 2)
        elevator_system.complete_trip(e1)
        elevator_system.call(1, 5)
        elevator_system.complete_trip(e2)
        elevator_system.call(1, 10)
        elevator_system.complete_trip(e3)
        
        self.assertEqual(elevator_system.closest(6).floor, 5)
        
    def test_call(self):
        elevator_system, [e1, e2, e3] = self.elevator_system, self.elevator_system.elevators
        
        elevator_system.call(10, 1)
        elevator_system.complete_trip(e1)
        self.assertEqual(e1.floor, 1)
        elevator_system.call(9, 10)
        elevator_system.complete_trip(e1)
        self.assertEqual(e1.floor, 10)
        with self.assertRaises(ValueError):
            elevator_system.call(10, 10)
        elevator_system.call(1, 8)
        with self.assertRaises(ValueError):
            elevator_system.call(0, 5)
        with self.assertRaises(ValueError):
            elevator_system.call(5, 11)

    def test_complete_trip(self):
        elevator_system, [e1, e2, e3] = self.elevator_system, self.elevator_system.elevators
        
        elevator_system.call(1, 3)
        elevator_system.call(2, 5)
        elevator_system.call(5, 10)
        
        self.assertFalse(elevator_system.call(3, 6)[0])
        self.assertEqual(len(elevator_system.requests), 1)
        self.assertEqual(elevator_system.requests[0], (3, 6))
        elevator_system.complete_trip(e1)
        self.assertEqual(e1.status, Status.BUSY)
        self.assertEqual(e1.going_to, 6)
        self.assertEqual(len(elevator_system.requests), 0)
        elevator_system.complete_trip(e1)
        with self.assertRaises(ValueError):
            elevator_system.complete_trip(e1)
        
    def test_total_trips(self):
        elevator_system, [e1, e2, e3] = self.elevator_system, self.elevator_system.elevators
        _, elevator = elevator_system.call(1, 3)
        elevator_system.complete_trip(elevator)
        self.assertEqual(elevator.total_trips, 1)
        _, elevator = elevator_system.call(1, 3)
        elevator_system.complete_trip(elevator)
        self.assertEqual(elevator.total_trips, 1)
        _, elevator = elevator_system.call(1, 3)
        elevator_system.complete_trip(elevator)
        self.assertEqual(elevator.total_trips, 1)
        _, elevator = elevator_system.call(4, 6)
        elevator_system.complete_trip(elevator)
        self.assertEqual(elevator.total_trips, 2)
        
    def test_elevator_system_requests(self):
        elevator_system, [e1, e2, e3] = self.elevator_system, self.elevator_system.elevators
        
        elevator_system.call(1, 3)
        elevator_system.call(2, 5)
        elevator_system.call(5, 10)

        elevator_system.call(5, 10)
        elevator_system.call(6, 10)
        
        self.assertEqual(len(elevator_system.requests), 2)
        self.assertEqual(elevator_system.requests[0], (5, 10))
        self.assertEqual(elevator_system.requests[1], (6, 10))
        
    def test_elevator_system_elevators(self):
        elevator_system = self.elevator_system
        
        _, e1 = elevator_system.call(1, 3)
        _, e2 = elevator_system.call(2, 5)
        _, e3 = elevator_system.call(5, 10)
        
        self.assertIn(e1, elevator_system.elevators)
        self.assertIn(e2, elevator_system.elevators)
        self.assertIn(e3, elevator_system.elevators)
        self.assertEqual(e1.status, Status.BUSY)
        self.assertEqual(e2.status, Status.BUSY)
        self.assertEqual(e3.status, Status.BUSY)
        self.assertEqual(e1.going_to, 3)
        self.assertEqual(e2.going_to, 5)
        self.assertEqual(e3.going_to, 10)
        self.assertEqual(e1.floor, 1)
        self.assertEqual(e2.floor, 2)
        self.assertEqual(e3.floor, 5)
    
    def test_get_summary_report(self):
        elevator_system = self.elevator_system
        
        _, e1 = elevator_system.call(1, 3)
        _, e2 = elevator_system.call(2, 5)
        _, e3 = elevator_system.call(5, 10)
        _, _ = elevator_system.call(5, 10)
        _, _ = elevator_system.call(5, 10)

        summary_report = elevator_system.get_summary_report()
        self.assertEqual(summary_report["total_trips"], 0)
        self.assertEqual(summary_report["requests"], 2)
        self.assertEqual(summary_report["waiting"], 0)
        self.assertEqual(summary_report["busy"], 3)
        
        elevator_system.complete_trip(e1)
        elevator_system.complete_trip(e2)
        elevator_system.complete_trip(e3)
        
        summary_report = elevator_system.get_summary_report()
        self.assertEqual(summary_report["total_trips"], 3)
        self.assertEqual(summary_report["requests"], 0)
        self.assertEqual(summary_report["waiting"], 1)
        self.assertEqual(summary_report["busy"], 2)
        

    

if __name__ == "__main__":
    unittest.main()
