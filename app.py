import os
from flask import Flask, render_template, request, redirect, url_for, flash
from data_models import db, Author, Book

app = Flask(__name__)
app.secret_key = 'supersecretkey'

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

# ----------------- Routes -----------------

@app.route('/')
def home():
    search_query = request.args.get('search')
    sort_by = request.args.get('sort')

    books_query = Book.query
    if search_query:
        books_query = books_query.filter(Book.title.ilike(f'%{search_query}%'))

    if sort_by == 'title':
        books_query = books_query.order_by(Book.title)
    elif sort_by == 'author':
        books_query = books_query.join(Author).order_by(Author.name)

    books = books_query.all()
    return render_template('home.html', books=books, search_query=search_query)

# ---------- Add Author ----------
@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    if request.method == 'POST':
        name = request.form['name']
        birth_date = request.form.get('birth_date')
        date_of_death = request.form.get('date_of_death')
        new_author = Author(name=name, birth_date=birth_date, date_of_death=date_of_death)
        db.session.add(new_author)
        db.session.commit()
        flash(f'Author "{name}" added successfully!', 'success')
        return redirect(url_for('add_author'))
    return render_template('add_author.html')

# ---------- Add Book ----------
@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    authors = Author.query.all()
    if request.method == 'POST':
        title = request.form['title']
        isbn = request.form.get('isbn')
        publication_year = request.form.get('publication_year')
        rating = request.form.get('rating')
        author_id = request.form['author_id']

        new_book = Book(
            title=title,
            isbn=isbn,
            publication_year=publication_year,
            rating=rating,
            author_id=author_id
        )
        db.session.add(new_book)
        db.session.commit()
        flash(f'Book "{title}" added successfully!', 'success')
        return redirect(url_for('add_book'))

    return render_template('add_book.html', authors=authors)

# ---------- Delete Book ----------
@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    flash(f'Book "{book.title}" deleted successfully!', 'success')
    return redirect(url_for('home'))

# ---------- Delete Author ----------
@app.route('/author/<int:author_id>/delete', methods=['POST'])
def delete_author(author_id):
    author = Author.query.get_or_404(author_id)
    db.session.delete(author)
    db.session.commit()
    flash(f'Author "{author.name}" and all their books deleted!', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
