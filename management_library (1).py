import datetime
import json
from typing import List, Dict, Optional

class Book:
    def __init__(self, book_id: str, title: str, author: str, isbn: str, total_copies: int):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.total_copies = total_copies
        self.available_copies = total_copies
    
    def to_dict(self):
        return {
            'book_id': self.book_id,
            'title': self.title,
            'author': self.author,
            'isbn': self.isbn,
            'total_copies': self.total_copies,
            'available_copies': self.available_copies
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        book = cls(data['book_id'], data['title'], data['author'], data['isbn'], data['total_copies'])
        book.available_copies = data['available_copies']
        return book

class Member:
    def __init__(self, member_id: str, name: str, email: str, phone: str):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.phone = phone
        self.borrowed_books = []
    
    def to_dict(self):
        return {
            'member_id': self.member_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'borrowed_books': self.borrowed_books
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        member = cls(data['member_id'], data['name'], data['email'], data['phone'])
        member.borrowed_books = data['borrowed_books']
        return member

class Transaction:
    def __init__(self, transaction_id: str, book_id: str, member_id: str, issue_date: str, due_date: str):
        self.transaction_id = transaction_id
        self.book_id = book_id
        self.member_id = member_id
        self.issue_date = issue_date
        self.due_date = due_date
        self.return_date = None
    
    def to_dict(self):
        return {
            'transaction_id': self.transaction_id,
            'book_id': self.book_id,
            'member_id': self.member_id,
            'issue_date': self.issue_date,
            'due_date': self.due_date,
            'return_date': self.return_date
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        transaction = cls(data['transaction_id'], data['book_id'], data['member_id'], 
                         data['issue_date'], data['due_date'])
        transaction.return_date = data['return_date']
        return transaction

class Library:
    def __init__(self):
        self.books: List[Book] = []
        self.members: List[Member] = []
        self.transactions: List[Transaction] = []
        self.next_book_id = 1
        self.next_member_id = 1
        self.next_transaction_id = 1
        self.load_data()
    
    def generate_book_id(self) -> str:
        book_id = f"BK{self.next_book_id:04d}"
        self.next_book_id += 1
        return book_id
    
    def generate_member_id(self) -> str:
        member_id = f"MB{self.next_member_id:04d}"
        self.next_member_id += 1
        return member_id
    
    def generate_transaction_id(self) -> str:
        transaction_id = f"TX{self.next_transaction_id:04d}"
        self.next_transaction_id += 1
        return transaction_id
    
    # Book Management
    def add_book(self, title: str, author: str, isbn: str, total_copies: int):
        book_id = self.generate_book_id()
        book = Book(book_id, title, author, isbn, total_copies)
        self.books.append(book)
        self.save_data()
        print(f"✅ Book '{title}' added successfully with ID: {book_id}")
    
    def search_books(self, query: str) -> List[Book]:
        query = query.lower()
        return [book for book in self.books if 
                query in book.title.lower() or 
                query in book.author.lower() or
                query in book.isbn]
    
    def display_books(self, books: List[Book]):
        if not books:
            print("❌ No books found!")
            return
        print("\n📚 Available Books:")
        print("-" * 80)
        print(f"{'ID':<8} {'Title':<30} {'Author':<20} {'Available':<10} {'Total':<5}")
        print("-" * 80)
        for book in books:
            print(f"{book.book_id:<8} {book.title[:29]:<30} {book.author[:19]:<20} "
                  f"{book.available_copies:<10} {book.total_copies:<5}")
    
    # Member Management
    def add_member(self, name: str, email: str, phone: str):
        member_id = self.generate_member_id()
        member = Member(member_id, name, email, phone)
        self.members.append(member)
        self.save_data()
        print(f"✅ Member '{name}' added successfully with ID: {member_id}")
    
    def find_member(self, member_id: str) -> Optional[Member]:
        for member in self.members:
            if member.member_id == member_id:
                return member
        return None
    
    # Transaction Management
    def issue_book(self, book_id: str, member_id: str):
        book = next((b for b in self.books if b.book_id == book_id), None)
        member = self.find_member(member_id)
        
        if not book:
            print("❌ Book not found!")
            return
        if not member:
            print("❌ Member not found!")
            return
        if book.available_copies == 0:
            print("❌ No available copies of this book!")
            return
        
        # Create transaction
        issue_date = datetime.datetime.now().strftime("%Y-%m-%d")
        due_date = (datetime.datetime.now() + datetime.timedelta(days=14)).strftime("%Y-%m-%d")
        transaction_id = self.generate_transaction_id()
        
        transaction = Transaction(transaction_id, book_id, member_id, issue_date, due_date)
        self.transactions.append(transaction)
        
        # Update book and member
        book.available_copies -= 1
        member.borrowed_books.append({
            'transaction_id': transaction_id,
            'book_id': book_id,
            'issue_date': issue_date,
            'due_date': due_date
        })
        
        self.save_data()
        print(f"✅ Book '{book.title}' issued to {member.name}")
        print(f"📅 Due date: {due_date}")
    
    def return_book(self, transaction_id: str):
        transaction = next((t for t in self.transactions if t.transaction_id == transaction_id), None)
        if not transaction:
            print("❌ Transaction not found!")
            return
        
        if transaction.return_date:
            print("❌ Book already returned!")
            return
        
        # Update transaction
        transaction.return_date = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # Update book availability
        book = next((b for b in self.books if b.book_id == transaction.book_id), None)
        if book:
            book.available_copies += 1
        
        # Update member
        member = self.find_member(transaction.member_id)
        if member:
            member.borrowed_books = [b for b in member.borrowed_books 
                                   if b['transaction_id'] != transaction_id]
        
        self.save_data()
        print("✅ Book returned successfully!")
    
    def overdue_books(self):
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        overdue = []
        for transaction in self.transactions:
            if not transaction.return_date and transaction.due_date < today:
                overdue.append(transaction)
        return overdue
    
    # Data Persistence
    def save_data(self):
        data = {
            'books': [book.to_dict() for book in self.books],
            'members': [member.to_dict() for member in self.members],
            'transactions': [transaction.to_dict() for transaction in self.transactions],
            'next_book_id': self.next_book_id,
            'next_member_id': self.next_member_id,
            'next_transaction_id': self.next_transaction_id
        }
        with open('library_data.json', 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_data(self):
        try:
            with open('library_data.json', 'r') as f:
                data = json.load(f)
                self.books = [Book.from_dict(b) for b in data.get('books', [])]
                self.members = [Member.from_dict(m) for m in data.get('members', [])]
                self.transactions = [Transaction.from_dict(t) for t in data.get('transactions', [])]
                self.next_book_id = data.get('next_book_id', 1)
                self.next_member_id = data.get('next_member_id', 1)
                self.next_transaction_id = data.get('next_transaction_id', 1)
        except FileNotFoundError:
            pass
    
    # Reports
    def generate_report(self):
        print("\n📊 LIBRARY REPORT")
        print("=" * 50)
        print(f"Total Books: {len(self.books)}")
        print(f"Total Members: {len(self.members)}")
        print(f"Active Transactions: {len([t for t in self.transactions if not t.return_date])}")
        print(f"Overdue Books: {len(self.overdue_books())}")
        
        print("\n📈 Top Borrowed Books:")
        book_borrow_count = {}
        for t in self.transactions:
            if t.book_id not in book_borrow_count:
                book_borrow_count[t.book_id] = 0
            book_borrow_count[t.book_id] += 1
        
        sorted_books = sorted(book_borrow_count.items(), key=lambda x: x[1], reverse=True)[:5]
        for book_id, count in sorted_books:
            book = next((b for b in self.books if b.book_id == book_id), None)
            if book:
                print(f"  {book.title[:40]}: {count} times")

def main():
    library = Library()
    
    while True:
        print("\n" + "="*50)
        print("🏛️  LIBRARY MANAGEMENT SYSTEM")
        print("="*50)
        print("1.  Add Book")
        print("2.  Add Member")
        print("3.  Search Books")
        print("4.  Issue Book")
        print("5.  Return Book")
        print("6.  View All Books")
        print("7.  View Member Details")
        print("8.  Overdue Books")
        print("9.  Generate Report")
        print("0.  Exit")
        print("-"*50)
        
        choice = input("Enter your choice: ").strip()
        
        if choice == '1':
            title = input("Enter book title: ").strip()
            author = input("Enter author: ").strip()
            isbn = input("Enter ISBN: ").strip()
            copies = int(input("Enter total copies: "))
            library.add_book(title, author, isbn, copies)
        
        elif choice == '2':
            name = input("Enter member name: ").strip()
            email = input("Enter email: ").strip()
            phone = input("Enter phone: ").strip()
            library.add_member(name, email, phone)
        
        elif choice == '3':
            query = input("Enter search term (title/author/isbn): ").strip()
            books = library.search_books(query)
            library.display_books(books)
        
        elif choice == '4':
            book_id = input("Enter book ID: ").strip()
            member_id = input("Enter member ID: ").strip()
            library.issue_book(book_id, member_id)
        
        elif choice == '5':
            trans_id = input("Enter transaction ID: ").strip()
            library.return_book(trans_id)
        
        elif choice == '6':
            library.display_books(library.books)
        
        elif choice == '7':
            member_id = input("Enter member ID: ").strip()
            member = library.find_member(member_id)
            if member:
                print(f"\n👤 Member: {member.name}")
                print(f"Email: {member.email}")
                print(f"Phone: {member.phone}")
                if member.borrowed_books:
                    print("\nCurrently borrowed books:")
                    for book_info in member.borrowed_books:
                        book = next((b for b in library.books if b.book_id == book_info['book_id']), None)
                        if book:
                            print(f"  - {book.title} (Due: {book_info['due_date']})")
                else:
                    print("No borrowed books.")
            else:
                print("❌ Member not found!")
        
        elif choice == '8':
            overdue = library.overdue_books()
            if overdue:
                print("\n⏰ OVERDUE BOOKS:")
                print("-" * 60)
                for trans in overdue:
                    book = next((b for b in library.books if b.book_id == trans.book_id), None)
                    member = library.find_member(trans.member_id)
                    if book and member:
                        print(f"Book: {book.title}")
                        print(f"Member: {member.name}")
                        print(f"Issue Date: {trans.issue_date}, Due: {trans.due_date}")
                        print("-" * 60)
            else:
                print("✅ No overdue books!")
        
        elif choice == '9':
            library.generate_report()
        
        elif choice == '0':
            print("👋 Thank you for using Library Management System!")
            break
        
        else:
            print("❌ Invalid choice! Please try again.")

if __name__ == "__main__":
    main()
