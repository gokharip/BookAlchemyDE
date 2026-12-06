"""
Data models for Book Alchemy (SQLAlchemy 2.x style with Mapped/mapped_column).

Relationship: an author has many books, each book has exactly one author
(books.author_id -> authors.id).
"""
from datetime import date

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Not bound to an app yet; the connection is made in app.py via db.init_app(app)
db = SQLAlchemy()


class Author(db.Model):
    """An author with life dates. date_of_death is optional (living authors)."""
    __tablename__ = 'authors'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    birth_date: Mapped[date]
    date_of_death: Mapped[date | None]

    books: Mapped[list["Book"]] = relationship(back_populates="author")

    def __repr__(self):
        return f"Author(id={self.id}, name={self.name!r})"

    def __str__(self):
        return self.name

class Book(db.Model):
    """A book, linked to exactly one author via author_id."""
    __tablename__ = 'books'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # ISBN stored as a string: it can start with 0, and ISBN-10 can end with 'X'.
    # 17 characters allow an ISBN-13 including hyphens.
    isbn: Mapped[str] = mapped_column(String(17), unique=True)
    title: Mapped[str] = mapped_column(String(200))
    publication_year: Mapped[int]
    author_id: Mapped[int] = mapped_column(ForeignKey('authors.id'))

    # Python attribute, not a column: enables book.author.name
    author: Mapped["Author"] = relationship(back_populates="books")

    def __repr__(self):
        return f"Book(id={self.id}, title={self.title!r}, isbn={self.isbn!r})"

    def __str__(self):
        return self.title