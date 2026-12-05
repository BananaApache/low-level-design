
"""
Elevator System

s1
> system with elevator
> starts with a number of floors

s2
> model an elevator status

Status(Enum): WAITING, BUSY
Elevator: floor, going_to, status
ElevatorSystem: elevators, floors, requests
    - closest, call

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
    
    def call(self, from_floor: int, to_floor: int) -> bool:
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
            return True
        else:
            self.requests.append( (from_floor, to_floor) )
            return False
    
    def complete_trip(self, elevator: Elevator):
        if elevator.status != Status.BUSY:
            raise ValueError(f"Status was not busy")
        
        elevator.floor = elevator.going_to
        elevator.status = Status.WAITING
        elevator.going_to = None
        
        if self.requests:
            from_floor, to_floor = self.requests.popleft()
            self.call(from_floor, to_floor)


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

    def test_complete_trip(self):
        elevator_system, [e1, e2, e3] = self.elevator_system, self.elevator_system.elevators
        
        elevator_system.call(1, 3)
        elevator_system.call(2, 5)
        elevator_system.call(5, 10)
        
        self.assertFalse(elevator_system.call(3, 6))
        self.assertEqual(len(elevator_system.requests), 1)
        self.assertEqual(elevator_system.requests[0], (3, 6))
        elevator_system.complete_trip(e1)
        self.assertEqual(e1.status, Status.BUSY)
        self.assertEqual(e1.going_to, 6)
        self.assertEqual(len(elevator_system.requests), 0)
        elevator_system.complete_trip(e1)
        with self.assertRaises(ValueError):
            elevator_system.complete_trip(e1)
        

if __name__ == "__main__":
    unittest.main()
