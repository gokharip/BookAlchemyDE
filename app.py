"""
Book Alchemy – a digital library built with Flask and Flask-SQLAlchemy.

Routes:
    /                          Home page: books and authors with search and sorting
    /add_author                Form to add an author (GET/POST)
    /add_book                  Form to add a book (GET/POST)
    /book/<book_id>/delete     Deletes a book (POST), and its author if no books remain
"""
import os
from datetime import date

from flask import Flask, render_template, request, flash, redirect, url_for
from flask_sqlalchemy import SQLAlchemy  # noqa: F401 – imported as required by step 1; db comes from data_models
from sqlalchemy import or_

from data_models import db, Author, Book

app = Flask(__name__)

app.secret_key = os.environ.get('SECRET_KEY', 'dev-only-change-me')

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"

db.init_app(app)

with app.app_context():
    db.create_all()

BOOK_SORT_OPTIONS = {
    'title_asc': Book.title,
    'title_desc': Book.title.desc(),
    'author_asc': Author.name,
    'author_desc':   Author.name.desc(),
    'year_asc':  Book.publication_year,
    'year_desc': Book.publication_year.desc(),
}

AUTHOR_SORT_OPTIONS = {
    'name_asc':   Author.name,
    'name_desc':  Author.name.desc(),
    'birthdate_asc':  Author.birth_date,
    'birthdate_desc': Author.birth_date.desc(),
}

@app.route('/')
def index():
    """Home page: lists books and authors, each searchable and sortable."""
    books_keyword = request.args.get('books_keyword', '')
    authors_keyword = request.args.get('authors_keyword', '')
    books_sort = request.args.get('books_sort', 'title_asc')
    authors_sort = request.args.get('authors_sort', 'name_asc')

    books_order = BOOK_SORT_OPTIONS.get(books_sort, Book.title)
    authors_order = AUTHOR_SORT_OPTIONS.get(authors_sort, Author.name)

    books_query = db.select(Book).join(Book.author)
    if books_keyword:
        books_query = books_query.where(
            or_(
                Book.title.ilike(f'%{books_keyword}%'),
                Author.name.ilike(f'%{books_keyword}%')
            )
        )
    books_query = books_query.order_by(books_order)
    books = db.session.execute(books_query).scalars().all()

    authors_query = db.select(Author)
    if authors_keyword:
        authors_query = authors_query.where(Author.name.ilike(f'%{authors_keyword}%'))
    authors_query = authors_query.order_by(authors_order)
    authors = db.session.execute(authors_query).scalars().all()

    return render_template(
        'home.html',
        books=books, authors=authors,
        books_keyword=books_keyword, authors_keyword=authors_keyword,
        books_sort=books_sort, authors_sort=authors_sort,
    )

@app.route('/add_author', methods=['GET','POST'])
def add_author():
    """GET: shows the form. POST: creates a new author and shows a success message."""
    if request.method == 'POST':
        name = request.form['name']
        birth_date = date.fromisoformat(request.form['birthdate'])
        date_of_death_str = request.form.get('date_of_death')
        date_of_death = date.fromisoformat(date_of_death_str) if date_of_death_str else None

        author = Author(name=name, birth_date=birth_date, date_of_death=date_of_death)
        db.session.add(author)
        db.session.commit()
        return render_template('add_author.html', author=author)
    return render_template('add_author.html')

@app.route('/add_book', methods=['GET','POST'])
def add_book():
    """GET: shows the form with an author dropdown. POST: creates a new book."""
    authors = db.session.execute(db.select(Author)).scalars().all()
    if request.method == 'POST':
        isbn = request.form['isbn']
        title = request.form['title']
        publication_year = int(request.form['publication_year'])
        author_id = request.form['author_id']

        book = Book(isbn=isbn, title=title, publication_year=publication_year, author_id=int(author_id))

        db.session.add(book)
        db.session.commit()
        return render_template('add_book.html', authors=authors, book=book)


    return render_template('add_book.html', authors=authors)

@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    """Deletes a book. If its author has no books left, the author is removed as well."""
    book = db.get_or_404(Book, book_id)

    # Daten merken, bevor gelöscht wird
    title = book.title
    author = book.author
    author_name = author.name

    db.session.delete(book)
    db.session.commit()
    flash(f"Book '{title}' was deleted.")

    # Optional: Autor entfernen, wenn er keine Bücher mehr hat
    if not author.books:
        db.session.delete(author)
        db.session.commit()
        flash(f"Author '{author_name}' had no more books and was removed.")

    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)