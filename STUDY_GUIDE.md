# Python Interview Quick Reference

## datetime

```python
from datetime import date, datetime, timedelta

date(2026, 1, 15)                # year, month, day
datetime(2026, 1, 15, 14, 30)   # year, month, day, hour, minute
date.today()                     # today's date
datetime.now()                   # current date and time

# subtracting two dates/datetimes gives a timedelta
delta = date(2026, 1, 20) - date(2026, 1, 15)   # timedelta(days=5)
delta.days                                        # 5

# subtracting two datetimes
delta = datetime(2026, 1, 1, 3, 30) - datetime(2026, 1, 1, 1, 0)
delta.total_seconds()            # 9000.0
delta.total_seconds() / 3600     # 2.5 (hours)

# timedelta has: .days, .seconds (remaining after days), .total_seconds()
# NO .hours or .minutes attributes
```

## timedelta

```python
timedelta(days=14)
timedelta(hours=2, minutes=30)
timedelta(seconds=3600)

# compare directly
delta > timedelta(days=14)
```

## unittest

```python
import unittest

class TestMySystem(unittest.TestCase):
    def setUp(self):
        # runs before EACH test method — fresh state
        self.thing = MyClass()

    def test_something(self):
        self.assertEqual(a, b)
        self.assertTrue(x)
        self.assertFalse(x)
        self.assertIsNone(x)
        self.assertIsNotNone(x)
        self.assertIn(item, collection)
        self.assertNotIn(item, collection)

    def test_raises(self):
        with self.assertRaises(ValueError):
            # only the line that raises — block exits on first exception
            do_something_bad()

if __name__ == "__main__":
    unittest.main()
```

## Enum

```python
from enum import Enum

class Size(Enum):
    COMPACT = 1
    REGULAR = 2
    LARGE = 3

Size.COMPACT          # access by name
Size(1)               # access by value
Size.COMPACT.value    # 1
Size.COMPACT.name     # "COMPACT"

# compare: Size.COMPACT == Size.COMPACT  (True)
# compare values: s.value > other.value

# add methods to enums
class Size(Enum):
    COMPACT = 1
    REGULAR = 2
    LARGE = 3

    def hourly_rate(self) -> int:
        return {Size.COMPACT: 1, Size.REGULAR: 2, Size.LARGE: 3}[self]
```

## dataclass

```python
from dataclasses import dataclass

@dataclass
class Vehicle:
    license_plate: int           # required
    size: Size                   # required
    is_parked: bool = False      # optional with default

# auto-generates __init__, __repr__, __eq__
# mutable defaults (list, dict) need field():
from dataclasses import dataclass, field

@dataclass
class Member:
    name: str
    loans: dict = field(default_factory=dict)
```

## Common gotchas

- Mutable default args: `def f(x=[])` shares the same list. Use `None` + guard.
- `id` is a builtin — don't use as a variable name. Use `member_id`, `spot_id`.
- `int()` truncates, `math.ceil()` rounds up — know the difference.
- `filter()` returns an iterator, not a list — wrap in `list()` if needed.
- `assertRaises` block exits on the first exception — isolate the call you expect to fail.
- `set()` needs hashable objects — custom classes are hashable by default (by identity, not fields).
