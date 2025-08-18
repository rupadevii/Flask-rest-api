from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
api = Api(app)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    title = db.Column(db.String(120), nullable = False)
    author = db.Column(db.String(120), nullable = False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "author": self.author}

class BookListResource(Resource):
    def get(self):
        books = Book.query.all()
        return [b.to_dict() for b in books], 200
    
    def post(self):
        data = request.get_json()
        new_book = Book(title=data.get("title"), author=data.get("author"))
        db.session.add(new_book)
        db.session.commit()
        return new_book.to_dict(), 200
    
class BookResource(Resource):
    def get(self, book_id):
        book = Book.query.get(book_id)
        if not book:
            return {"error":"book not found"}, 404
        return book.to_dict(), 200

    def put(self, book_id):
        book = Book.query.get(book_id)
        if not book:
            return {"error": "Book not found"}, 404
        data = request.get_json()
        book.title = data.get("title", book.title)
        book.author = data.get("author", book.author)
        db.session.commit()
        return book.to_dict(), 200
    
    def delete(self, book_id):
        book = Book.query.get(book_id)
        if not book:
            return {"error": "book not found"}, 404
        db.session.delete(book)
        db.session.commit()

        return {"message": f"{book.title} deleted."}, 200
    
api.add_resource(BookListResource, "/books")
api.add_resource(BookResource, "/books/<int:book_id>")

if __name__== "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)

