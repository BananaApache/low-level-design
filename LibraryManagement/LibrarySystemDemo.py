
import unittest
from datetime import date, timedelta

"""

Book: title, isbn, is_available, loaned_to, checked_out_date
Member: name, member_id
    - get_loans
LibrarySystem: books_map, members_map
    - add_book, checkout_book, return_book, search, report_overdues

"""

class Book:
    def __init__(self, title: str, isbn: int):
        self.title: str = title
        self.isbn: int = isbn
        self.is_available: bool = True
        self.loaned_to: Member | None = None
        self.checked_out_date: date | None = None
        
    def __str__(self):
        return f"{self.title} (ISBN #{self.isbn})"


class Member:
    def __init__(self, name: str, member_id: int):
        self.name: str = name
        self.member_id: int = member_id
        self.loans: dict[int, Book] = dict()
        self.fees: int = 0
        
    def get_loans(self):
        return ", ".join(str(self.loans[isbn]) for isbn in self.loans.keys())
    
    def __str__(self):
        return f"{self.name} (#{self.member_id})"
    

class LibrarySystem:
    def __init__(self, books: list[Book] = None, members: list[Member] = None):
        books_map = {}
        if books is None: books = []
        for book in books:
            books_map[book.isbn] = book
        
        members_map = {}
        if members is None: members = []
        for member in members:
            members_map[member.member_id] = member
        
        self.books_map: dict[int, Book] = books_map
        self.members_map: dict[int, Member] = members_map
    
    def add_book(self, book: Book):
        self.books_map[book.isbn] = book # assuming only 1 copy of every book is added and existing
    
    def checkout_book(self, book: Book, member: Member, checked_out_date: date): # assume book is in catalog and member is registered
        if len(member.loans) >= 3:
            raise ValueError(f"{member.name} has already checked out 3 books")
        elif not book.is_available:
            raise ValueError(f"{book.title} ({book.isbn}) is not available")
        else:
            book.is_available = False
            book.loaned_to = member
            book.checked_out_date = checked_out_date
            member.loans.update({book.isbn : book})

    def return_book(self, book: Book, member: Member, return_date: date):
        if book.isbn in member.loans:
            book.is_available = True
            book.loaned_to = None
            
            delta = return_date - book.checked_out_date
            if delta > timedelta(days=14):
                member.fees += delta.days - 14
            
            member.loans.pop(book.isbn)
            book.checked_out_date = None
        
    def search(self, book: Book) -> Member | None:
        if not book.is_available:
            return book.loaned_to
    
    def check_fees(self, member: Member, variable_date: date) -> int:
        total_fees = 0
        for isbn in member.loans.keys():
            book = member.loans[isbn]
            delta = variable_date - book.checked_out_date
            if delta > timedelta(days=14):
                total_fees += delta.days - 14
        return member.fees + total_fees
        
    def report_overdues(self, variable_date: date) -> list[tuple[int, Book]]:
        overdues = []
        for isbn in self.books_map.keys():
            book = self.books_map[isbn]
            if not book.is_available:
                delta = variable_date - book.checked_out_date
                if delta > timedelta(days=14): # book is overdue
                    overdues.append( (delta.days - 14, book) )
        return sorted(overdues, key=lambda t: t[0], reverse=True)

    def display_report_overdues(self, report: list[tuple[int, Book]]):
        for delta, book in report:
            print("---")
            print(book.title)
            print(book.loaned_to)
            print(f"{delta} days overdue")
            print("---")
        
    def __str__(self):
        output = ""
        for id in self.members_map.keys():
            output += f"{self.members_map[id]} is checking out: [{self.members_map[id].get_loans()}]\n"
        return output

    
class TestLibrarySystem(unittest.TestCase):
    def setUp(self):
        self.books = [Book("1", 1), Book("2", 2), Book("3", 3), Book("4", 4)]
        self.members = [Member("1", 1), Member("2", 2), Member("3", 3)]
        self.library_system = LibrarySystem(self.books, self.members)
    
    def test_checkout_one_book(self):
        self.library_system.checkout_book(self.books[0], self.members[0], date.today())
        self.assertEqual(len(self.members[0].loans), 1)
        
    def test_return_one_book(self):
        self.library_system.return_book(self.books[0], self.members[0], date.today())
        self.assertEqual(len(self.members[0].loans), 0)
        
    def test_checkout_same_book(self):
        with self.assertRaises(ValueError):
            self.library_system.checkout_book(self.books[0], self.members[0], date.today())
            self.library_system.checkout_book(self.books[0], self.members[0], date.today())
        self.library_system.return_book(self.books[0], self.members[0], date.today())

    def test_checkout_four_books(self):
        self.library_system.checkout_book(self.books[0], self.members[0], date.today())
        self.library_system.checkout_book(self.books[1], self.members[0], date.today())
        self.library_system.checkout_book(self.books[2], self.members[0], date.today())
        with self.assertRaises(ValueError):
            self.library_system.checkout_book(self.books[3], self.members[0], date.today())

    def test_return_available_book(self):
        self.library_system.return_book(self.books[1], self.members[1], date.today())
        self.assertEqual(len(self.members[1].loans), 0)
    
    def test_search(self):
        self.library_system.checkout_book(self.books[0], self.members[0], date.today())
        self.assertEqual(str(self.library_system.search(self.books[0])), str(self.members[0]))
    
    def test_one_member_fees(self):
        library_system, books, members = self.library_system, self.books, self.members
        library_system.checkout_book(books[0], members[0], date(2026, 1, 1))
        library_system.return_book(books[0], members[0], date(2026, 1, 16))
        assert (members[0].fees == 1), f"{members[0].fees=}"
    
    def test_library_system_check_fees(self):
        library_system, books, members = self.library_system, self.books, self.members
        library_system.checkout_book(books[0], members[0], date(2026, 1, 10))
        assert (library_system.check_fees(members[0], date(2026, 1, 30)) == 6), f"{library_system.check_fees(members[0], date(2026, 1, 30))=}"
    
    def test_fees_returned_book_additional_fees_book_checked_out(self):
        library_system, books, members = self.library_system, self.books, self.members
        library_system.checkout_book(books[0], members[0], date(2026, 1, 10))
        library_system.return_book(books[0], members[0], date(2026, 1, 25))
        library_system.checkout_book(books[0], members[0], date(2026, 1, 1))
        self.assertEqual(library_system.check_fees(members[0], date(2026, 1, 16)), 2)
        
    def test_report_overdues(self):
        library_system, books, members = self.library_system, self.books, self.members
        library_system.checkout_book(books[0], members[0], date(2026, 1, 1))
        library_system.checkout_book(books[1], members[0], date(2026, 1, 2))
        
        # should look like
        # ---
        # 1
        # 1 (#1)
        # 15 days overdue
        # ---
        # ---
        # 2
        # 1 (#1)
        # 14 days overdue
        # ---
        
        report = library_system.report_overdues(date(2026, 1, 30))
        
        self.assertEqual(report[0][1].title, "1")
        self.assertEqual(report[1][1].title, "2")
        self.assertEqual(report[0][0], 15)
        self.assertEqual(report[1][0], 14)


if __name__ == "__main__":
    unittest.main()

