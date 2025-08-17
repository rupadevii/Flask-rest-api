from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    author = db.Column(db.String(120), nullable=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "author": self.author}

@app.get("/health")
def health():
    return jsonify({"status": "ok", "service":"books-api", "version": "1.0.0"})

@app.get("/books")
def get_books():
    books = Book.query.all()
    return jsonify([b.to_dict() for b in books]), 200

@app.get("/books/<int:book_id>")
def get_book(book_id):
    book = Book.query.get(book_id)
    return (jsonify(book.to_dict()), 200) if book else (jsonify({"error": "Book not found"}), 404)

@app.post("/books")
def create_book():
    data = request.get_json()
    new_book = Book(title=data.get("title"), author=data.get("author"))
    db.session.add(new_book)
    db.session.commit()
    return jsonify(new_book.to_dict()), 201

@app.put("/books/<int:book_id>")
def update_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404
    
    data = request.get_json()
    book.title = data.get("title", book.title)
    book.author = data.get("author", book.author)
    db.session.commit()
    return jsonify(book.to_dict()), 200

@app.delete("/books/<int:book_id>")
def delete_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404
    
    db.session.delete(book)
    db.session.commit()
    return jsonify({"message": f"Book {book_id} deleted"}), 200

def seed_data():
    """Insert sample books if the table is empty."""
    if Book.query.count() == 0:
        sample_books = [
            Book(title="The Hobbit", author="J.R.R. Tolkien"),
            Book(title="1984", author="George Orwell"),
            Book(title="Clean Code", author="Robert C. Martin"),
        ]
        db.session.bulk_save_objects(sample_books)
        db.session.commit()
        print("✅ Database seeded with sample books.")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True)