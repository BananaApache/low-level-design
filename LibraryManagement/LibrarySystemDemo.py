
import unittest

class Book:
    def __init__(self, title: str, isbn: int):
        self.title = title
        self.isbn = isbn
        self.is_available = True
        self.loaned_to = None
        
    def __repr__(self):
        return f"Book({self.title}, {self.isbn})"
        
    def __str__(self):
        return f"{self.title} (ISBN #{self.isbn})"


class Member:
    def __init__(self, name: str, member_id: int):
        self.name = name
        self.member_id = member_id
        self.loans: dict[int, Book] = dict()
        
    def get_loans(self):
        return ", ".join(str(self.loans[member_id]) for member_id in self.loans.keys())
    
    def __str__(self):
        return f"{self.name} (#{self.member_id})"
    

class LibrarySystem:
    def __init__(self, books: list[Book] = None, members: list[Member] = None):
        books_map: dict[int, Book] = {}
        if books is None: books = []
        for book in books:
            books_map[book.isbn] = book
        
        members_map: dict[int, Member] = {}
        if members is None: members = []
        for member in members:
            members_map[member.member_id] = member
        
        self.books_map = books_map
        self.members_map = members_map
    
    def add_book(self, book: Book):
        self.books_map[book.isbn] = book # assuming only 1 copy of every book is added and existing
    
    def checkout_book(self, book: Book, member: Member): # assume book is in catalog and member is registered
        if len(member.loans) >= 3:
            raise ValueError(f"{member.name} has already checked out 3 books")
        elif not book.is_available:
            raise ValueError(f"{book.title} ({book.isbn}) is not available")
        else:
            book.is_available = False
            book.loaned_to = member
            member.loans.update({book.isbn : book})

    def return_book(self, book: Book, member: Member):
        if book.isbn in member.loans:
            book.is_available = True
            book.loaned_to = None
            member.loans.pop(book.isbn)
        
    def search(self, book: Book) -> Member | None:
        if not book.is_available:
            return book.loaned_to
        
    def __str__(self):
        output = ""
        for id in self.members_map.keys():
            output += f"{self.members_map[id]} is checking out: [{self.members_map[id].get_loans()}]\n"
        return output


def main():
    books = [Book("1", 1), Book("2", 2), Book("3", 3), Book("4", 4)]
    members = [Member("1", 1), Member("2", 2), Member("3", 3)]
    library_system = LibrarySystem(books, members)
    
    # checkout 1 book
    library_system.checkout_book(books[0], members[0])
    assert (len(members[0].loans) == 1)
    
    # return that 1 book
    library_system.return_book(books[0], members[0])
    assert (len(members[0].loans) == 0)

    # checkout same book
    try:
        library_system.checkout_book(books[0], members[0])
        library_system.checkout_book(books[0], members[0])
        assert False
    except ValueError:
        assert True
        library_system.return_book(books[0], members[0])

    # checkout 4 books
    library_system.checkout_book(books[0], members[0])
    library_system.checkout_book(books[1], members[0])
    library_system.checkout_book(books[2], members[0])
    try:
        library_system.checkout_book(books[3], members[0])
        assert False
    except ValueError:
        assert True
        
    # return a book that hasnt been checked out
    library_system.return_book(books[1], members[1])
    assert (len(members[1].loans) == 0)
    
    # test search
    assert (str(library_system.search(books[0])) == str(members[0]))

    print("All tests passed")
    

if __name__ == "__main__":
    main()
    
# class TestLibrarySystem(unittest.TestCase):
#     def setUp(self):
#         self.books = [Book("1", 1), Book("2", 2), Book("3", 3), Book("4", 4)]
#         self.members = [Member("1", 1), Member("2", 2), Member("3", 3)]
#         self.library_system = LibrarySystem(self.books, self.members)
    
#     def test_checkout_one_book(self):
#         self.library_system.checkout_book(self.books[0], self.members[0])
#         self.assertEqual(len(self.members[0].loans), 1)
        
#     def test_return_one_book(self):
#         self.library_system.return_book(self.books[0], self.members[0])
#         self.assertEqual(len(self.members[0].loans), 0)
        
#     def test_checkout_same_book(self):
#         with self.assertRaises(ValueError):
#             self.library_system.checkout_book(self.books[0], self.members[0])
#             self.library_system.checkout_book(self.books[0], self.members[0])
#         self.library_system.return_book(self.books[0], self.members[0])

#     def test_checkout_four_books(self):
#         self.library_system.checkout_book(self.books[0], self.members[0])
#         self.library_system.checkout_book(self.books[1], self.members[0])
#         self.library_system.checkout_book(self.books[2], self.members[0])
#         with self.assertRaises(ValueError):
#             self.library_system.checkout_book(self.books[3], self.members[0])

#     def test_return_available_book(self):
#         self.library_system.return_book(self.books[1], self.members[1])
#         self.assertEqual(len(self.members[1].loans), 0)
    
#     def test_search(self):
#         self.library_system.checkout_book(self.books[0], self.members[0])
#         self.assertEqual(str(self.library_system.search(self.books[0])), str(self.members[0]))


# if __name__ == "__main__":
#     unittest.main()

