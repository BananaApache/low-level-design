
# LIBRARY MANAGEMENT

## NOTES

- STAGE 1
- member can checkout multiple books (MAX 3)
- member cannot checkout a book that is checked out by another member
- library has one copy of every book

- Book: availability status, who is checking out, name, isbn                             
- Member: currently checked out books (max 3), name
- Library: map of isbn to Book, id to Member, list of checked out books

- STAGE 2
- system track dates books are checked out
- book only checked out for 14 days
- if late, member is charged $1 per day
- check members outstanding fees

- STAGE 3
- report for all overdue books (sorted by date)
    - book title, member who borrowed it, overdue date

## CLASSES

- LibrarySystem
    - LibraryCatalog
    - Members
    - Books
- Book
    - title
    - isbn
    - availability status
    - 
- Member
    - name
    - member ID
    - borrowing


