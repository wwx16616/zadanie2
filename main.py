class Book:
    def __init__(self, title: str, author: str, total_copies: int):
        self.title = title
        self.author = author
        self._total_copies = total_copies
        self._available_copies = total_copies

    @property
    def total_copies(self):
        return self._total_copies

    @property
    def available_copies(self):
        return self._available_copies

    @property
    def is_available(self):
        return self._available_copies > 0

    def borrow(self):
        if not self.is_available:
            raise ValueError(f"Brak dostępnych egzemplarzy: {self.title}")
        self._available_copies -= 1

    def return_copy(self):
        if self._available_copies >= self._total_copies:
            raise ValueError(f"Wszystkie egzemplarze są już na miejscu: {self.title}")
        self._available_copies += 1

    def __str__(self):
        return (
            f'"{self.title}" — {self.author}  '
            f"(dostępne: {self._available_copies}/{self._total_copies})"
        )

    def __eq__(self, other):
        if not isinstance(other, Book):
            return False
        return self.title == other.title and self.author == other.author

    def __repr__(self):
        return f"Book({self.title!r}, {self.author!r}, {self._total_copies})"

class User:
    def __init__(self, login: str, password: str, role: str):
        self.login = login
        self._password = password
        self._role = role

    @property
    def role(self):
        return self._role

    def authenticate(self, password: str) -> bool:
        return self._password == password

    def menu(self):
        raise NotImplementedError("Klasy pochodne muszą zaimplementować menu()")

    def __str__(self):
        return f"{self._role.capitalize()}: {self.login}"

class Reader(User):
    def __init__(self, login: str, password: str):
        super().__init__(login, password, role="czytelnik")
        self.borrowed_books: list[Book] = []
        self.extension_requests: list[Book] = []

    def menu(self):
        print(f"\nMenu czytelnika ({self.login})")
        print("1. Przeglądaj katalog")
        print("2. Wypożycz książkę")
        print("3. Zwróć książkę")
        print("4. Moje wypożyczenia")
        print("5. Prośba o przedłużenie")
        print("0. Wyloguj")

class Librarian(User):
    def __init__(self, login: str, password: str):
        super().__init__(login, password, role="bibliotekarz")

    def menu(self):
        print(f"\nMenu bibliotekarza ({self.login})")
        print("1. Przeglądaj katalog")
        print("2. Lista wypożyczeń")
        print("3. Obsługa próśb o przedłużenie")
        print("0. Wyloguj")

class Library:
    def __init__(self, name: str):
        self.name = name
        self._books: list[Book] = []
        self._users: list[User] = []

    def add_book(self, book: Book):
        self._books.append(book)

    def add_user(self, user: User):
        self._users.append(user)

    def find_book(self, title: str) -> Book | None:
        for book in self._books:
            if book.title.lower() == title.lower():
                return book
        return None

    def find_user(self, login: str) -> User | None:
        for user in self._users:
            if user.login == login:
                return user
        return None

    def show_catalog(self):
        print("\nKatalog biblioteki")
        for i, book in enumerate(self._books, 1):
            print(f"  {i}. {book}")
        if not self._books:
            print("(katalog jest pusty)")

    def borrow_book(self, reader: "Reader", book: Book):
        if not book.is_available:
            print(f"Brak dostępnych egzemplarzy: {book.title}")
            return
        if book in reader.borrowed_books:
            print(f"Masz już wypożyczoną tę książkę.")
            return
        book.borrow()
        reader.borrowed_books.append(book)
        print(f"Wypożyczono: {book.title}. Pozostało: {book.available_copies}")

    def return_book(self, reader: "Reader", book: Book):
        if book not in reader.borrowed_books:
            print(f"Nie masz wypożyczonej tej książki.")
            return
        book.return_copy()
        reader.borrowed_books.remove(book)
        if book in reader.extension_requests:
            reader.extension_requests.remove(book)
        print(f"Zwrócono: {book.title}.")

    def show_borrowed(self, reader: "Reader"):
        print(f"\nWypożyczenia ({reader.login}) ---")
        if not reader.borrowed_books:
            print("Brak wypożyczonych książek.")
            return
        for i, book in enumerate(reader.borrowed_books, 1):
            print(f"  {i}. {book.title} — {book.author}")

    def request_extension(self, reader: "Reader", book: Book):
        if book not in reader.borrowed_books:
            print("Nie masz wypożyczonej tej książki.")
            return
        if book in reader.extension_requests:
            print("Prośba o przedłużenie tej książki już została wysłana.")
            return
        reader.extension_requests.append(book)
        print(f"Wysłano prośbę o przedłużenie: {book.title}")

    def show_all_borrowings(self):
        print("\nWszystkie wypożyczenia")
        found = False
        for user in self._users:
            if isinstance(user, Reader) and user.borrowed_books:
                for book in user.borrowed_books:
                    print(f"  • {book.title} — {book.author}  ←  {user.login}")
                    found = True
        if not found:
            print("Brak aktywnych wypożyczeń.")

    def handle_extension_requests(self):
        requests: list[tuple[Reader, Book]] = []
        for user in self._users:
            if isinstance(user, Reader):
                for book in user.extension_requests:
                    requests.append((user, book))

        if not requests:
            print("\nBrak próśb o przedłużenie.")
            return

        print("\nProśby o przedłużenie")
        for i, (reader, book) in enumerate(requests, 1):
            print(f"  {i}. {reader.login} → \"{book.title}\"")

        for reader, book in requests:
            while True:
                decision = input(
                    f"  {reader.login} → \"{book.title}\" — "
                    f"(a)kceptuj / (o)drzuć: "
                ).strip().lower()
                if decision in ("a", "o"):
                    break
                print("  Wpisz 'a' lub 'o'.")

            if decision == "a":
                print(f"Przedłużono wypożyczenie.")
            else:
                print(f"Odrzucono prośbę.")
            reader.extension_requests.remove(book)

    def login(self) -> User | None:
        login = input("Login: ").strip()
        password = input("Hasło: ").strip()
        user = self.find_user(login)
        if user and user.authenticate(password):
            print(f"Zalogowano jako {user}")
            return user
        print("Błędny login lub hasło.")
        return None

    def __len__(self):
        return len(self._books)

    def __contains__(self, title: str):
        return any(b.title.lower() == title.lower() for b in self._books)

def reader_loop(library: Library, reader: Reader):
    while True:
        reader.menu()
        choice = input("Wybór: ").strip()

        if choice == "1":
            library.show_catalog()

        elif choice == "2":
            library.show_catalog()
            title = input("Podaj tytuł książki: ").strip()
            book = library.find_book(title)
            if book:
                library.borrow_book(reader, book)
            else:
                print("Nie znaleziono książki.")

        elif choice == "3":
            library.show_borrowed(reader)
            if reader.borrowed_books:
                title = input("Podaj tytuł do zwrotu: ").strip()
                book = library.find_book(title)
                if book:
                    library.return_book(reader, book)
                else:
                    print("Nie znaleziono książki.")

        elif choice == "4":
            library.show_borrowed(reader)

        elif choice == "5":
            library.show_borrowed(reader)
            if reader.borrowed_books:
                title = input("Podaj tytuł do przedłużenia: ").strip()
                book = library.find_book(title)
                if book:
                    library.request_extension(reader, book)
                else:
                    print("Nie znaleziono książki.")

        elif choice == "0":
            print("Wylogowano.\n")
            break

        else:
            print("Nieprawidłowy wybór.")


def librarian_loop(library: Library, librarian: Librarian):
    while True:
        librarian.menu()
        choice = input("Wybór: ").strip()

        if choice == "1":
            library.show_catalog()

        elif choice == "2":
            library.show_all_borrowings()

        elif choice == "3":
            library.handle_extension_requests()

        elif choice == "0":
            print("Wylogowano.\n")
            break

        else:
            print("Nieprawidłowy wybór.")


def main():
    library = Library("Biblioteka Główna")

    library.add_book(Book("Pan Tadeusz", "Adam Mickiewicz", 3))
    library.add_book(Book("Lalka", "Bolesław Prus", 2))
    library.add_book(Book("Ferdydurke", "Witold Gombrowicz", 1))
    library.add_book(Book("Solaris", "Stanisław Lem", 2))
    library.add_book(Book("Quo Vadis", "Henryk Sienkiewicz", 4))

    library.add_user(Reader("anna", "anna123"))
    library.add_user(Reader("jan", "jan123"))
    library.add_user(Librarian("admin", "admin"))
    print(f"{'=' * 40}")
    print(f"Witaj w {library.name}!")
    print(f"{'=' * 40}")

    while True:
        print("\n1. Zaloguj się")
        print("0. Wyjście")
        choice = input("Wybór: ").strip()

        if choice == "1":
            user = library.login()
            if user is None:
                continue

            if isinstance(user, Reader):
                reader_loop(library, user)
            elif isinstance(user, Librarian):
                librarian_loop(library, user)

        elif choice == "0":
            print("Do widzenia!")
            break

        else:
            print("Nieprawidłowy wybór.")


if __name__ == "__main__":
    main()