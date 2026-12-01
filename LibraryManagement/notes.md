
# LIBRARY MANAGEMENT

## NOTES

- member can checkout multiple books (MAX 3)
- member cannot checkout a book that is checked out by another member
- library has one copy of every book

- Book: availability status, who is checking out, name, isbn                             
- Member: currently checked out books (max 3), name
- Library: map of isbn to Book (i dont know too much about isbn so i will say they are unique integers), id to Member, list of checked out books

## CLASSES

- LibrarySystem
    - LibraryCatalog
    - Members
    - Books
- Book
    - title
    - isbn
    - availability status
- Member
    - name
    - member ID
    - borrowing


