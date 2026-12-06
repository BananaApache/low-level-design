
"""
s1
> hotel with list of rooms and guests
> no rooms can have overlap dates
> guests request their own room type
> 

RoomType(Enum): SINGLE, DOUBLE, SUITE
Reservation: guest, room, start, end
Room: id, type, reservations
Guest: id, reservations
Hotel: rooms, guests
    - reserve, cancel, list_reservations

"""

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
import unittest


class RoomType(Enum):
    SINGLE = 1
    DOUBLE = 2
    SUITE = 3
    

@dataclass
class Reservation:
    id: int
    guest: "Guest"
    room: "Room"
    start: date
    end: date
    

@dataclass
class Room:
    id: int
    type: RoomType
    reservations: dict[int, Reservation] = field(init=False, default_factory=dict[int, Reservation])


@dataclass
class Guest:
    id: int
    reservations: dict[int, Reservation] = field(init=False, default_factory=dict[int, Reservation])

    
class HotelSystem:
    def __init__(self, rooms: list[Room]):
        self.rooms_map: dict[RoomType, dict[int, Room]] = {
            RoomType.SINGLE: {},
            RoomType.DOUBLE: {},
            RoomType.SUITE: {}
        }
        for room in rooms:
            self.rooms_map[room.type].update({room.id : room})
        self.reservation_count = 1
        
    def reserve(self, guest: Guest, room_type: RoomType, start: date, end: date) -> Reservation | None:
        if start >= end:
            raise ValueError("Start date must be before end date")
        if not self.rooms_map[room_type]:
            raise ValueError(f"None of that room type")
        
        def has_overlap(r: Reservation):
            return r.start < end and start < r.end
        
        for room in self.rooms_map[room_type].values():
            if any(has_overlap(r) for r in room.reservations.values()):
              continue
                
            reservation = Reservation(self.reservation_count, guest, room, start, end)
            guest.reservations.update( {reservation.id : reservation} )
            room.reservations.update( {reservation.id : reservation} )
            self.reservation_count += 1
            return reservation

        raise ValueError(f"No room available for those dates")

    def cancel(self, today: date, reservation: Reservation):
        if today >= reservation.start:
            raise ValueError(f"Cannot cancel")
        
        room = reservation.room
        room.reservations.pop(reservation.id)
        guest = reservation.guest
        guest.reservations.pop(reservation.id)

    def get_reservations(self) -> list[Reservation]:
        reservations = []
        for room_type in [RoomType.SINGLE, RoomType.DOUBLE, RoomType.SUITE]:
            for room_id in self.rooms_map[room_type]:
                reservations.extend(list(self.rooms_map[room_type][room_id].reservations.values()))
        return reservations
    

class TestClass(unittest.TestCase):
    def setUp(self):
        self.rooms = [Room(1, RoomType.SINGLE), Room(2, RoomType.SINGLE), Room(3, RoomType.DOUBLE), Room(4, RoomType.SUITE)]
        self.hotel_system = HotelSystem(self.rooms)
    
    def test_reserve(self):
        hotel_system, [r1, r2, r3, r4], g1, g2 = self.hotel_system, self.rooms, Guest(1), Guest(2)

        hotel_system.reserve(g1, RoomType.SINGLE, date(2026, 1, 1), date(2026, 1, 15))
        self.assertEqual(len(g1.reservations), 1)
        self.assertEqual(len(r1.reservations), 1)
        hotel_system.reserve(g2, RoomType.SINGLE, date(2026, 1, 2), date(2026, 1, 15))
        with self.assertRaises(ValueError):
            hotel_system.reserve(g2, RoomType.SINGLE, date(2026, 1, 2), date(2026, 1, 15))
        hotel_system.reserve(g2, RoomType.DOUBLE, date(2026, 1, 2), date(2026, 1, 15))
        self.assertEqual(len(g2.reservations), 2)
        self.assertEqual(len(r2.reservations), 1)
                
    def test_cancel(self):
        hotel_system, [r1, r2, r3, r4], g1, g2 = self.hotel_system, self.rooms, Guest(1), Guest(2)
        
        rsv1 = hotel_system.reserve(g1, RoomType.SINGLE, date(2026, 1, 1), date(2026, 1, 15))
        with self.assertRaises(ValueError):
            hotel_system.cancel(date(2026, 1, 1), rsv1)
        self.assertEqual(len(g1.reservations), 1)
        self.assertEqual(len(r1.reservations), 1)
        hotel_system.cancel(date(2025, 1, 1), rsv1)
        self.assertEqual(len(g1.reservations), 0)
        self.assertEqual(len(r1.reservations), 0)
                
    def test_get_reservations(self):
        hotel_system, [r1, r2, r3, r4], g1, g2 = self.hotel_system, self.rooms, Guest(1), Guest(2)

        hotel_system.reserve(g1, RoomType.SINGLE, date(2026, 1, 1), date(2026, 1, 15))
        hotel_system.reserve(g2, RoomType.DOUBLE, date(2026, 1, 2), date(2026, 1, 15))
        
        reservations = hotel_system.get_reservations()
        self.assertEqual(reservations[0].room, r1)
        self.assertEqual(reservations[1].room, r3)


if __name__ == "__main__":
    unittest.main()
