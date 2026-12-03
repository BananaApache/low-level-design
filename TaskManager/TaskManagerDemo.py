
"""
Task Manager

s1
> users create task
> task: title, description, status (default is open)

s2
> task need priorities (low, medium, high)
> user assign priority when creating
> need filter tasks by priority
> change priority

Status(Enum): OPEN, IN_PROGRESS, COMPLETED
Priority(Enum): LOW, MEDIUM, HIGH
User: id
Task: id, title, description, status, created_by, priority
TaskManager: tasks_map, users_map, count
    - get_all_tasks, filter_tasks_by_status, sort_tasks_by_priority, change_priority


"""

from dataclasses import dataclass, field
from enum import Enum
import unittest


class Priority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class Status(Enum):
    OPEN = 1
    IN_PROGRESS = 2
    COMPLETED = 3
    

@dataclass
class User:
    id: int
    

@dataclass
class Task:
    id: int
    title: str
    description: str
    created_by: User
    priority: Priority = field(default=Priority.MEDIUM)
    status: Status = field(init=False, default=Status.OPEN)


class TaskManager:
    def __init__(self, users_map: dict[int, User]):
        self.users_map = users_map
        self.tasks_map: dict[int, Task] = {}
        self.count = 1
        
    def create_task(self, user: User, title: str, description: str, priority: Priority = Priority.MEDIUM) -> Task:
        if user.id not in self.users_map:
            self.users_map[user.id] = user
        
        task = Task(self.count, title, description, user, priority)
        self.count += 1
        self.tasks_map[task.id] = task
        return task
    
    def change_priority(self, task: Task, new_priority: Priority):
        if task.id not in self.tasks_map:
            raise ValueError(f"TASK {task.id} does not exist")
        if task.status == Status.COMPLETED:
            raise ValueError(f"STATUS is already COMPLETED")

        task.priority = new_priority
        
    def start_task(self, user: User, task: Task):
        if user.id not in self.users_map:
            self.users_map[user.id] = user
        if task.id not in self.tasks_map:
            raise ValueError(f"TASK {task.id} does not exist")
        if task.status != Status.OPEN:
            raise ValueError(f"STATUS needs to be OPEN")

        self.tasks_map[task.id].status = Status.IN_PROGRESS
    
    def complete_task(self, user: User, task: Task):
        if user.id not in self.users_map:
            self.users_map[user.id] = user
        if task.id not in self.tasks_map:
            raise ValueError(f"TASK {task.id} does not exist")
        if task.status != Status.IN_PROGRESS:
            raise ValueError(f"STATUS needs to be IN_PROGRESS")

        self.tasks_map[task.id].status = Status.COMPLETED
        
    def get_all_tasks(self) -> list[Task]:
        return list(self.tasks_map.values())
    
    def filter_tasks_by_status(self, status: Status, tasks: list[Task] = None) -> list[Task]:
        if not tasks:
            tasks = list(self.tasks_map.values())
        return list(filter(lambda t: t.status == status, tasks))
    
    def sort_tasks_by_priority(self, tasks: list[Task] = None) -> list[Task]:
        if not tasks:
            tasks = list(self.tasks_map.values())
        return sorted(tasks, key=lambda t: t.priority.value, reverse=True)
    

class TestClass(unittest.TestCase):
    def setUp(self):
        self.users_map = {1: User(1), 2: User(2), 3: User(3), 4: User(4)}
        self.task_manager = TaskManager(self.users_map)
    
    def test_create_task(self):
        task_manager, users_map = self.task_manager, self.users_map
        
        task_manager.create_task(users_map[1], "1", "1")
        self.assertIn(1, task_manager.tasks_map)
        self.assertEqual(task_manager.tasks_map[1].title, "1")
        self.assertEqual(task_manager.tasks_map[1].description, "1")
        self.assertEqual(task_manager.tasks_map[1].created_by, users_map[1])
        self.assertEqual(task_manager.tasks_map[1].status, Status.OPEN)

    def test_start_task(self):
        task_manager, users_map, tasks_map = self.task_manager, self.users_map, self.task_manager.tasks_map
        task_manager.create_task(users_map[1], "1", "1")
        task_manager.start_task(users_map[1], tasks_map[1])
        self.assertEqual(task_manager.tasks_map[1].status, Status.IN_PROGRESS)
        with self.assertRaises(ValueError):
            task_manager.start_task(users_map[1], Task(5, "", "", User(5)))
    
    def test_complete_task(self):
        task_manager, users_map, tasks_map = self.task_manager, self.users_map, self.task_manager.tasks_map
        task_manager.create_task(users_map[1], "1", "1")
        task_manager.start_task(users_map[1], tasks_map[1])
        task_manager.complete_task(users_map[1], tasks_map[1])
        self.assertEqual(task_manager.tasks_map[1].status, Status.COMPLETED)
        with self.assertRaises(ValueError):
            task_manager.complete_task(users_map[1], tasks_map[1])
        task_manager.create_task(users_map[2], "2", "2")
        with self.assertRaises(ValueError):
            task_manager.complete_task(users_map[1], tasks_map[2])
        with self.assertRaises(ValueError):
            task_manager.complete_task(users_map[1], Task(5, "", "", User(5)))

    def test_get_all_tasks(self):
        task_manager, users_map, tasks_map = self.task_manager, self.users_map, self.task_manager.tasks_map
        task_manager.create_task(users_map[1], "1", "1")
        all_tasks = task_manager.get_all_tasks()
        self.assertEqual(len(all_tasks), 1)
        self.assertEqual(all_tasks[0].id, 1)
        task_manager.create_task(users_map[2], "2", "2")
        all_tasks = task_manager.get_all_tasks()
        self.assertEqual(len(all_tasks), 2)
        self.assertEqual(all_tasks[1].id, 2)
        
    def test_filter_tasks_by_status(self):
        task_manager, users_map, tasks_map = self.task_manager, self.users_map, self.task_manager.tasks_map
        task_manager.create_task(users_map[1], "1", "1")
        task_manager.create_task(users_map[2], "2", "2")
        task_manager.start_task(users_map[2], tasks_map[2])
        open_tasks = task_manager.filter_tasks_by_status(Status.OPEN)
        self.assertEqual(len(open_tasks), 1)
        self.assertEqual(open_tasks[0].id, 1)
        in_progress_tasks = task_manager.filter_tasks_by_status(Status.IN_PROGRESS)
        self.assertEqual(len(in_progress_tasks), 1)
        self.assertEqual(in_progress_tasks[0].id, 2)
        
    def test_create_task_with_priority(self):
        task_manager, users_map, tasks_map = self.task_manager, self.users_map, self.task_manager.tasks_map
        t1 = task_manager.create_task(users_map[1], "1", "1", Priority.LOW)
        self.assertEqual(t1.priority, Priority.LOW)
        t2 = task_manager.create_task(users_map[2], "2", "2")
        self.assertEqual(t2.priority, Priority.MEDIUM)
        
    def test_change_priority(self):
        task_manager, users_map, tasks_map = self.task_manager, self.users_map, self.task_manager.tasks_map
        t1 = task_manager.create_task(users_map[1], "1", "1", Priority.LOW)
        task_manager.change_priority(t1, Priority.HIGH)
        self.assertEqual(t1.priority, Priority.HIGH)
    
    def test_sort_tasks_by_priority(self):
        task_manager, users_map, tasks_map = self.task_manager, self.users_map, self.task_manager.tasks_map
        t1 = task_manager.create_task(users_map[1], "1", "1", Priority.LOW)
        t2 = task_manager.create_task(users_map[2], "2", "2")
        t3 = task_manager.create_task(users_map[2], "2", "2")
        t4 = task_manager.create_task(users_map[2], "2", "2", Priority.HIGH)
        tasks_sorted_by_priority = task_manager.sort_tasks_by_priority()
        self.assertEqual(tasks_sorted_by_priority[0], t4)
        self.assertEqual(tasks_sorted_by_priority[3], t1)
        

if __name__ == "__main__":
    unittest.main()
    