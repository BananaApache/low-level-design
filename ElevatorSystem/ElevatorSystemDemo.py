
"""
Elevator System

s1
> system with elevator
> starts with a number of floors

Elevator: floor
ElevatorSystem: elevators, floors
    - closest, call

"""

from dataclasses import dataclass, field
import unittest


@dataclass
class Elevator:
    floor: int = 1


class ElevatorSystem:
    def __init__(self, floors: int, elevators: list[Elevator]):
        self.floors = floors
        self.elevators = elevators
        
    def closest(self, floor: int):
        min_delta = self.floors + 1
        closest_elevator = self.elevators[0]
        for elevator in self.elevators:
            if abs(floor - elevator.floor) < min_delta:
                min_delta = abs(floor - elevator.floor)
                closest_elevator = elevator
        return closest_elevator
    
    def call(self, from_floor: int, to_floor: int):
        if not (from_floor in range(1, self.floors + 1)):
            raise ValueError(f"{from_floor} not in range")
        if not (to_floor in range(1, self.floors + 1)):
            raise ValueError(f"{to_floor} not in range")
        if from_floor == to_floor:
            raise ValueError(f"already at floor")
        
        elevator = self.closest(from_floor)
        elevator.floor = from_floor
        elevator.floor = to_floor


class TestClass(unittest.TestCase):
    def setUp(self):
        self.elevator1 = Elevator()
        self.elevator_system = ElevatorSystem(10, [self.elevator1])
    
    def test_call(self):
        elevator_system, elevator1 = self.elevator_system, self.elevator1
        
        elevator_system.call(10, 1)
        self.assertEqual(elevator1.floor, 1)
        elevator_system.call(9, 10)
        self.assertEqual(elevator1.floor, 10)
        with self.assertRaises(ValueError):
            elevator_system.call(10, 10)
        

if __name__ == "__main__":
    unittest.main()
