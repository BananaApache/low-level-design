
"""
Vending Machine

s1
# products accept payment
# products can be added or bought out
# vending machine need states: idle, selected item and waiting for payment

s2
# restock by code
# check current quantity from code √
# get total revenue √
# reject coins that are below quarter √

# s3 
> dev mode
> DEV mode rejects buy and select
> DEV mode view log
> new TRANSACTION class with time_bought, item_bought, money_paid, change

State: DEV, IDLE, WAITING
VendingMachine: ACCEPTED_MONEY, items, state, selected, inserted, revenue, log
    - select, buy, cancel, restock, get_quantity, dev_mode, get_log
Item: number, cost
Transaction: time_bought, item, money, change

"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import unittest


class State(Enum):
    IDLE = 1
    WAITING = 2
    DEV = 3


@dataclass
class Item:
    code: int
    cost: float


@dataclass
class Transaction:
    time_bought: datetime
    item: Item
    money: float
    change: float


class VendingMachine:
    ACCEPTED_MONEY = {0.25, 0.50, 1.00, 5.00}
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
        self.revenue: float = 0.0
        self.log: list[Transaction] = []
    
    def select(self, code: int):
        if self.state != State.IDLE:
            raise ValueError(f"STATE needs to be idle")
        if code not in self.items_map:
            raise ValueError(f"ITEM {code} does not exist")
        if len(self.items_map[code]) == 0:
            raise ValueError(f"ITEM {code} is out of stock")
        
        self.state = State.WAITING
        self.selected = code

    def buy(self, money: float, some_datetime: datetime | None = None) -> float | None:
        if self.state != State.WAITING:
            raise ValueError(f"STATE needs to be waiting")
        if money not in self.ACCEPTED_MONEY:
            raise ValueError(f"MONEY {money} is not accepted")
        if not some_datetime:
            some_datetime = datetime.now()

        item = self.items_map[self.selected][0]
        self.inserted += money
        if self.inserted < item.cost:
            self.state = State.WAITING
            return None
        
        self.items_map[self.selected].pop()
        self.revenue += item.cost
        change = self.inserted - item.cost
        
        self.log.append(Transaction(some_datetime, item, self.inserted, change))
        
        self.state = State.IDLE
        self.selected = None
        self.inserted = 0.0
        return change
    
    def cancel(self):
        if self.state != State.WAITING:
            raise ValueError(f"STATE needs to be waiting")
        self.state = State.IDLE
        self.selected = None
        change = self.inserted
        self.inserted = 0.0
        return change
    
    def get_quantity(self, code: int) -> int:
        if code not in self.items_map:
            raise ValueError(f"ITEM {code} does not exist")
        
        return len(self.items_map[code])
    
    def restock(self, item: Item):
        if item.code not in self.items_map:
            raise ValueError(f"ITEM {item.code} does not exist")

        self.items_map[item.code].append(item)
        
    def toggle_dev_mode(self):
        if self.state == State.WAITING:
            raise ValueError(f"STATE is waiting")
        
        if self.state == State.IDLE:
            self.state = State.DEV
        elif self.state == State.DEV:
            self.state = State.IDLE
        else:
            raise ValueError(f"STATE unknown")
    
    def get_log(self):
        if self.state != State.DEV:
            raise ValueError(f"STATE needs to be dev")

        return self.log
        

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
        vending_machine.cancel()
        with self.assertRaises(ValueError):
            vending_machine.select(10)
    
    def test_select_multiple_times(self):
        vending_machine = self.vending_machine
        vending_machine.select(1)
        with self.assertRaises(ValueError):
            vending_machine.select(10)
    
    def test_buy(self):
        vending_machine = self.vending_machine
        with self.assertRaises(ValueError):
            vending_machine.buy(1.0)
        vending_machine.select(1)
        change = vending_machine.buy(5.0)
        self.assertEqual(change, 4.0)
        self.assertEqual(len(vending_machine.items_map[1]), 2)
        vending_machine.select(2)
        change = vending_machine.buy(1.0)
        change = vending_machine.buy(1.0)
        self.assertEqual(change, 0.0)
        vending_machine.select(3)
        self.assertIsNone(vending_machine.buy(1.0))
        self.assertIsNone(vending_machine.buy(1.0))
        self.assertEqual(vending_machine.buy(1.0), 0.0)
        
    def test_buy_with_rejected(self):
        vending_machine = self.vending_machine
        with self.assertRaises(ValueError):
            vending_machine.buy(0.01)
        with self.assertRaises(ValueError):
            vending_machine.buy(0.05)
        with self.assertRaises(ValueError):
            vending_machine.buy(0.10)
        with self.assertRaises(ValueError):
            vending_machine.buy(20.00)

    def test_select_when_out_of_stock(self):
        vending_machine = self.vending_machine
        vending_machine.select(3)
        vending_machine.buy(1.0)
        vending_machine.buy(1.0)
        vending_machine.buy(1.0)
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
        
    def test_revenue(self):
        vending_machine = self.vending_machine
        vending_machine.select(1)
        vending_machine.buy(1.0)
        self.assertEqual(vending_machine.revenue, 1.0)
        vending_machine.select(3)
        vending_machine.buy(1.0)
        vending_machine.buy(1.0)
        vending_machine.buy(1.0)
        self.assertEqual(vending_machine.revenue, 4.0)
        
    def test_revenue_after_cancel(self):
        vending_machine = self.vending_machine
        vending_machine.select(1)
        vending_machine.cancel()
        self.assertEqual(vending_machine.revenue, 0.0)
    
    def test_revenue_returning_change(self):
        vending_machine = self.vending_machine
        vending_machine.select(1)
        vending_machine.buy(5.0)
        self.assertEqual(vending_machine.revenue, 1.0)
        
    def test_get_quantity(self):
        vending_machine = self.vending_machine
        self.assertEqual(vending_machine.get_quantity(1), 3)
        self.assertEqual(vending_machine.get_quantity(2), 2)
        self.assertEqual(vending_machine.get_quantity(3), 1)
        vending_machine.select(1)
        vending_machine.buy(1.0)
        self.assertEqual(vending_machine.get_quantity(1), 2)
        
    def test_restock(self):
        vending_machine = self.vending_machine
        self.assertEqual(vending_machine.get_quantity(1), 3)
        vending_machine.restock(Item(1, 1.0))
        self.assertEqual(vending_machine.get_quantity(1), 4)
        
    def test_toggle_dev_mode(self):
        vending_machine = self.vending_machine
        vending_machine.toggle_dev_mode() # on
        self.assertEqual(vending_machine.state, State.DEV)
        vending_machine.toggle_dev_mode() # off
        self.assertEqual(vending_machine.state, State.IDLE)
        vending_machine.select(1)
        with self.assertRaises(ValueError):
            vending_machine.toggle_dev_mode() # on (FAILS)
        vending_machine.cancel()
        vending_machine.toggle_dev_mode() # on
        with self.assertRaises(ValueError):
            vending_machine.select(1)
        with self.assertRaises(ValueError):
            vending_machine.buy(1.0)
    
    def test_get_log(self):
        vending_machine = self.vending_machine
        with self.assertRaises(ValueError):
            vending_machine.get_log()
        vending_machine.select(1)
        with self.assertRaises(ValueError):
            vending_machine.get_log()
        vending_machine.buy(1.0, datetime(2026, 1, 1, 1, 0))
        vending_machine.toggle_dev_mode() # on
        log = vending_machine.get_log()
        vending_machine.toggle_dev_mode() # off
        self.assertEqual(log[0].item, Item(1, 1.0))
        self.assertEqual(log[0].money, 1.0)
        self.assertEqual(log[0].change, 0.0)
        self.assertEqual(log[0].time_bought, datetime(2026, 1, 1, 1, 0))
        

if __name__ == "__main__":
    unittest.main()
