
"""
s1
> Owner can submit request (plumbing, electrical, appliance)
> each home has list of requests
> get list of requests by home

s2
> contractors to solve requests
> contractor has one category
> assign a contractor to request of same category
> assign contractor, request finish
> check which requests a contractor is working on

s3
> summary report of total dict of request categories to open requests, total assigned requests, total done requests
> sorted homes by len(home.requests)

s4
> contractor has max requests
> if contractor for category is at max, append request to waitlist
> that request from waitlist is popped once contractor not at max
> check current waitlist

Category(Enum): PLUMBING, ELECTRICAL, APPLIANCE
Status(Enum): OPEN
Contractor: id, requests, category, capacity
Owner: id, name
Home: id, address, owner, requests
Request: description, category, status
RequestSystem: homes, owners, contractors, waitlist
    - sell, submit_request, get_requests, assign_contractor, resolve_request, get_contractor_requests, get_summary_report

"""

from dataclasses import dataclass, field
from collections import deque
from enum import Enum, auto
import unittest


class Category(Enum):
    PLUMBING = auto()
    ELECTRICAL = auto()
    APPLIANCE = auto()
    

class Status(Enum):
    OPEN = auto()
    ASSIGNED = auto()
    DONE = auto()
    

@dataclass
class Owner:
    id: int
    name: str
    

@dataclass
class Request:
    description: str
    category: Category
    status: Status


@dataclass
class Contractor:
    id: int
    category: Category
    capacity: int
    requests: list[Request] = field(init=False, default_factory=list)


@dataclass
class Home:
    id: int
    address: str
    owner: Owner | None = field(init=False, default=None)
    requests: list[Request] = field(init=False, default_factory=list)


class RequestSystem:
    def __init__(self, homes: list[Home], owners: list[Owner], contractors: list[Contractor]):
        self.homes_map: dict[int, Home] = {}
        for home in homes:
            self.homes_map[home.id] = home
        self.owners_map: dict[int, Owner] = {}
        for owner in owners:
            self.owners_map[owner.id] = owner
        self.contractors_map: dict[int, Contractor] = { contractor.id : contractor for contractor in contractors }
        self.waitlist: dict[Category, deque[Request]] = { Category.PLUMBING: deque(), Category.ELECTRICAL: deque(), Category.APPLIANCE: deque() }

    def sell(self, home_id: int, owner_id: int):
        if home_id not in self.homes_map:
            raise ValueError(f"HOME {home_id} does not exist")
        if owner_id not in self.owners_map:
            raise ValueError(f"OWNER {owner_id} does not exist")
        home = self.homes_map[home_id]
        owner = self.owners_map[owner_id]
        home.owner = owner
        
    def submit_request(self, home_id: int, description: str, category: Category, status: Status = Status.OPEN) -> Request:
        if home_id not in self.homes_map:
            raise ValueError(f"HOME {home_id} does not exist")
        home = self.homes_map[home_id]
        if home.owner is None:
            raise ValueError(f"HOME {home_id} has no owner")
        
        request = Request(description, category, status)
        home.requests.append(request)
        return request

    def get_requests(self, home_id: int) -> list[Request]:
        if home_id not in self.homes_map:
            raise ValueError(f"HOME {home_id} does not exist")
        home = self.homes_map[home_id]
        return home.requests
    
    def assign_contractor(self, request: Request) -> bool:
        if request.status != Status.OPEN:
            raise ValueError(f"STATUS needs to be OPEN")
        
        for contractor in self.contractors_map.values():
            
            if contractor.category == request.category and len(list(filter(lambda r: r.status == Status.ASSIGNED, contractor.requests))) != contractor.capacity:
                request.status = Status.ASSIGNED
                contractor.requests.append(request)
                return True
            
        self.waitlist[request.category].append(request)
        return False
        
    def resolve_request(self, request: Request):
        if request.status != Status.ASSIGNED:
            raise ValueError(f"STATUS needs to be ASSIGNED")
        
        request.status = Status.DONE
        
        if self.waitlist[request.category]:
            self.assign_contractor(self.waitlist[request.category].popleft())
            
    def get_contractor_requests(self, contractor_id: int) -> list[Request]:
        contractor = self.contractors_map[contractor_id]
        return list(filter(lambda r: r.status == Status.ASSIGNED, contractor.requests))
    
    def get_summary_report(self):
        requests_map = {
            Category.PLUMBING: {Status.OPEN: 0, Status.ASSIGNED: 0, Status.DONE: 0},
            Category.ELECTRICAL: {Status.OPEN: 0, Status.ASSIGNED: 0, Status.DONE: 0},
            Category.APPLIANCE: {Status.OPEN: 0, Status.ASSIGNED: 0, Status.DONE: 0}
        }
        for home in self.homes_map.values():
            for request in home.requests:
                requests_map[request.category][request.status] += 1
                
        sorted_homes = sorted(self.homes_map.values(), key=lambda h: len(h.requests), reverse=True)
        
        return {
            "requests": requests_map,
            "homes": sorted_homes
        }
        

class TestClass(unittest.TestCase):    
    def setUp(self):
        self.homes = [Home(1, "1"), Home(2, "2"), Home(3, "3"), Home(4, "4")]
        self.owners = [Owner(1, "1"), Owner(2, "2"), Owner(3, "3")]
        self.contractors = [Contractor(1, Category.PLUMBING, 1), Contractor(2, Category.ELECTRICAL, 1), Contractor(3, Category.APPLIANCE, 1)]
        self.request_system = RequestSystem(self.homes, self.owners, self.contractors)
    
    def test_sell(self):
        self.request_system.sell(1, 1)
        self.assertEqual(self.request_system.homes_map[1].owner, self.request_system.owners_map[1])
        with self.assertRaises(ValueError):
            self.request_system.sell(1, 10)
        with self.assertRaises(ValueError):
            self.request_system.sell(10, 1)
        
    def test_submit_request(self):
        self.request_system.sell(1, 1)
        request = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.assertEqual(len(self.request_system.homes_map[1].requests), 1)
        self.assertEqual(request.description, "a")
        self.assertEqual(request.category, Category.PLUMBING)
        self.assertEqual(request.status, Status.OPEN)
    
    def test_get_requests(self):
        self.request_system.sell(1, 1)
        self.request_system.submit_request(1, "a", Category.PLUMBING)
        requests = self.request_system.get_requests(1)
        self.assertEqual(len(requests), 1)
        
    def test_assign_contractor(self):
        self.request_system.sell(1, 1)
        request = self.request_system.submit_request(1, "a", Category.PLUMBING)
        contractor1 = self.request_system.contractors_map[1]
        self.request_system.assign_contractor(request)
        self.assertEqual(len(contractor1.requests), 1)
        self.assertEqual(contractor1.requests[0], request)
        with self.assertRaises(ValueError):
            self.request_system.assign_contractor(request)
            
    def test_resolve_request(self):
        self.request_system.sell(1, 1)
        request = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.request_system.assign_contractor(request)
        self.request_system.resolve_request(request)
        self.assertEqual(request.status, Status.DONE)
        
    def test_get_contractor_requests(self):
        self.request_system.sell(1, 1)
        request = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.request_system.assign_contractor(request)
        
        requests = self.request_system.get_contractor_requests(1)
        self.assertEqual(len(requests), 1)
        
        self.request_system.resolve_request(request)
        
        requests = self.request_system.get_contractor_requests(1)
        self.assertEqual(len(requests), 0)
        
    def test_get_summary_report(self):
        self.request_system.sell(1, 1)
        self.request_system.sell(2, 2)
        self.request_system.sell(3, 3)
        self.request_system.sell(4, 3)
        request = self.request_system.submit_request(1, "a", Category.PLUMBING) # done
        self.request_system.assign_contractor(request)
        self.request_system.resolve_request(request)
        request = self.request_system.submit_request(1, "a", Category.ELECTRICAL) # assigned
        self.request_system.assign_contractor(request)
        request = self.request_system.submit_request(1, "a", Category.APPLIANCE) # open
        
        request = self.request_system.submit_request(2, "a", Category.APPLIANCE) # open

        report = self.request_system.get_summary_report()
        self.assertEqual(report["requests"][Category.PLUMBING][Status.DONE], 1)
        self.assertEqual(report["requests"][Category.ELECTRICAL][Status.ASSIGNED], 1)
        self.assertEqual(report["requests"][Category.APPLIANCE][Status.OPEN], 2)
        self.assertEqual(report["homes"][0], self.request_system.homes_map[1])
        
    def test_contractor_capacity(self):
        self.request_system.sell(1, 1)
        self.request_system.sell(2, 2)
        self.request_system.sell(3, 3)
        self.request_system.sell(4, 3)
        request = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.request_system.assign_contractor(request)
        request = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.assertFalse(self.request_system.assign_contractor(request))
        self.assertEqual(len(self.request_system.waitlist[Category.PLUMBING]), 1)

    def test_assign_after_resolving(self):
        self.request_system.sell(1, 1)
        self.request_system.sell(2, 2)
        self.request_system.sell(3, 3)
        self.request_system.sell(4, 3)
        request1 = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.request_system.assign_contractor(request1)
        request2 = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.request_system.assign_contractor(request2)
        self.request_system.resolve_request(request1)
        self.assertEqual(len(self.request_system.contractors_map[1].requests), 2)
        self.assertIn(request2, self.request_system.contractors_map[1].requests)
        self.assertEqual(len(self.request_system.waitlist[Category.PLUMBING]), 0)

    def test_waitlist(self):
        self.request_system.sell(1, 1)
        self.request_system.sell(2, 2)
        self.request_system.sell(3, 3)
        self.request_system.sell(4, 3)
        request1 = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.request_system.assign_contractor(request1)
        request2 = self.request_system.submit_request(1, "a", Category.PLUMBING)
        self.request_system.assign_contractor(request2)
        
        self.assertEqual(len(self.request_system.waitlist[Category.PLUMBING]), 1)


if __name__ == "__main__":
    unittest.main()
