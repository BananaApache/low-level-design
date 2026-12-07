# Interview Checklist

## When you get the prompt
- Ask 3-5 clarifying questions before anything else (limits, uniqueness, edge cases)
- Don't assume — if it's ambiguous, ask

## Before coding
- Describe your classes, their fields, and who owns the logic — out loud
- Say WHY you're making a choice, don't wait to be asked
- Keep a quick notes block at the top of your file (classes + key fields)

## While coding
- Give every entity an ID — every class the system tracks should be identifiable
- System class methods take IDs, not objects — look up internally, validate existence
- Store entities in `dict[int, Entity]` maps for O(1) lookup
- Validate inputs: check existence before access, check state before transitions
- Build the simplest version first, then extend
- Test each method right after writing it — don't batch
- Raise exceptions for invalid operations, not print
- Check order of validations — e.g., check if key exists before checking its value
- Use None + guard for mutable defaults, never [] or list()
- When looping to search/validate, check ALL items before acting — don't return or raise on the first one

## When you finish a stage
- Run your tests
- Check: did I miss part of the requirements?
- Check: am I testing both inclusion AND exclusion?
- Check: am I testing the error/failure cases, not just the happy path?

## Communication
- Think out loud — say what you're considering and why
- When stuck, talk through what you know before going silent
- Mention trade-offs unprompted: "I put X here because Y"

---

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

## Date range overlap

```python
# two ranges overlap if: start_a < end_b AND start_b < end_a
def has_overlap(start_a, end_a, start_b, end_b):
    return start_a < end_b and start_b < end_a
```

## Iterating over an Enum

```python
# iterate all members — useful for initializing maps
{cat: [] for cat in Category}       # instead of hardcoding each value
```

## collections.deque

```python
from collections import deque

q = deque()          # FIFO queue
q.append(item)       # add to right
q.popleft()          # remove from left
len(q)               # length
q[0]                 # peek at front (no pop)
```

## Forward references in dataclasses

```python
@dataclass
class Reservation:
    guest: "Guest"    # quotes when Guest is defined later in the file
    room: "Room"
```

## Common gotchas

- Mutable default args: `def f(x=[])` shares the same list. Use `None` + guard.
- `id` is a builtin — don't use as a variable name. Use `member_id`, `spot_id`.
- `int()` truncates, `math.ceil()` rounds up — know the difference.
- `filter()` returns an iterator, not a list — wrap in `list()` if needed.
- `assertRaises` block exits on the first exception — isolate the call you expect to fail.
- `set()` needs hashable objects — custom classes are hashable by default (by identity, not fields).
- Float precision: `0.1 + 0.2 != 0.3` — use `round(x, 2)` for money.
- `datetime.now()` as a default arg is evaluated once at definition time — use `None` + guard.

## Discussion question prep

- **Database tables:** one table per entity, FK goes on the "many" side, nullable FK for optional relationships
- **What you'd improve:** mention missing IDs, better lookup structures, extracting repeated logic
- **REST API:** each entity maps to a resource, use HTTP verbs (POST to create, GET to read, PUT/PATCH to update)
