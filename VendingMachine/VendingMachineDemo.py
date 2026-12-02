
"""
Vending Machine

s1
# products accept payment
# products can be added or bought out
# vending machine need states: idle, selected item and waiting for payment

VendingMachine: items, state, selected, inserted
    - select, buy, cancel
Item: number, cost

"""

from dataclasses import dataclass
from enum import Enum
import unittest


class State(Enum):
    IDLE = 1
    WAITING = 2


@dataclass
class Item:
    code: int
    cost: float


class VendingMachine:
    def __init__(self, items: list[Item]):
        items_map = {}
        for item in items:
            if item.code not in items_map:
                items_map[item.code] = [item]
            else:
                items_map[item.code].append(item)
        self.items_map: dict[int, list[Item]] = items_map
        self.state: State = State.IDLE
        self.selected: int | None = None
        self.inserted: float = 0.0
    
    def select(self, code: int):
        if self.state == State.WAITING:
            raise ValueError(f"STATE is waiting")
        if code not in self.items_map:
            raise ValueError(f"ITEM {code} does not exist")
        if len(self.items_map[code]) == 0:
            raise ValueError(f"ITEM {code} is out of stock")
        
        self.state = State.WAITING
        self.selected = code

    def buy(self, money: float) -> float | None:
        if self.state == State.IDLE:
            raise ValueError(f"STATE is idle")

        item = self.items_map[self.selected][0]
        self.inserted += money
        if self.inserted < item.cost:
            self.state = State.WAITING
            return None
        
        self.items_map[self.selected].pop()        
        change = self.inserted - item.cost
        self.state = State.IDLE
        self.selected = None
        self.inserted = 0.0
        return change
    
    def cancel(self):
        if self.state == State.IDLE:
            raise ValueError(f"STATE is idle")
        self.state = State.IDLE
        self.selected = None
        change = self.inserted
        self.inserted = 0.0
        return change
        

class TestClass(unittest.TestCase):
    def setUp(self):
        self.items = [Item(1, 1.0), Item(1, 1.0), Item(1, 1.0), Item(2, 2.0), Item(2, 2.0), Item(3, 3.0)]
        self.vending_machine = VendingMachine(self.items)
    
    def test_select(self):
        vending_machine = self.vending_machine
        vending_machine.select(1)
        self.assertEqual(vending_machine.state, State.WAITING)
        self.assertEqual(vending_machine.selected, 1)
        with self.assertRaises(ValueError):
            vending_machine.select(1)
    
    def test_select_multiple_times(self):
        vending_machine = self.vending_machine
        vending_machine.select(1)
        with self.assertRaises(ValueError):
            vending_machine.select(10)
    
    def test_buy(self):
        vending_machine = self.vending_machine
        with self.assertRaises(ValueError):
            vending_machine.buy(1)
        vending_machine.select(1)
        change = vending_machine.buy(10.0)
        self.assertEqual(change, 9.0)
        self.assertEqual(len(vending_machine.items_map[1]), 2)
        vending_machine.select(2)
        change = vending_machine.buy(2.0)
        self.assertEqual(change, 0.0)
        vending_machine.select(3)
        self.assertIsNone(vending_machine.buy(1.0))
        self.assertIsNone(vending_machine.buy(1.0))
        self.assertEqual(vending_machine.buy(1.0), 0.0)

    def test_select_when_out_of_stock(self):
        vending_machine = self.vending_machine
        vending_machine.select(3)
        vending_machine.buy(3.0)
        with self.assertRaises(ValueError):
            vending_machine.select(3)
    
    def test_cancel(self):
        vending_machine = self.vending_machine
        vending_machine.select(1)
        vending_machine.cancel()
        self.assertEqual(vending_machine.state, State.IDLE)
        vending_machine.select(3)
        vending_machine.buy(1.0)
        vending_machine.buy(1.0)
        change = vending_machine.cancel()
        self.assertEqual(change, 2.0)

if __name__ == "__main__":
    unittest.main()
