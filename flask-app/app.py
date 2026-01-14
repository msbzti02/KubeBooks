import os
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
from bson.errors import InvalidId
import json

app = Flask(__name__)
CORS(app) 

MONGODB_HOST = os.environ.get('MONGODB_HOST', 'localhost')
MONGODB_PORT = os.environ.get('MONGODB_PORT', '27017')
MONGODB_DATABASE = os.environ.get('MONGODB_DATABASE', 'books')
MONGODB_COLLECTION = os.environ.get('MONGODB_COLLECTION', 'bookstore')
MONGODB_USERNAME = os.environ.get('MONGODB_USERNAME', 'admin')
MONGODB_PASSWORD = os.environ.get('MONGODB_PASSWORD', 'admin')
MONGODB_URI = f"mongodb://{MONGODB_USERNAME}:{MONGODB_PASSWORD}@{MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DATABASE}?authSource=admin"


def get_db():
    client = MongoClient(MONGODB_URI)
    return client[MONGODB_DATABASE]


def get_collection():
    db = get_db()
    return db[MONGODB_COLLECTION]

def serialize_doc(doc):
    if doc is None:
        return None
    doc['_id'] = str(doc['_id'])
    return doc


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BOOKSTORE - Flask MongoDB Kubernetes</title>
    <style>
        :root {
            --primary: #6366f1;
            --primary-dark: #4f46e5;
            --secondary: #22c55e;
            --danger: #ef4444;
            --warning: #f59e0b;
            --bg-dark: #0f172a;
            --bg-card: #1e293b;
            --text: #f1f5f9;
            --text-muted: #94a3b8;
            --border: #334155;
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, var(--bg-dark) 0%, #1a1a2e 100%);
            color: var(--text);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        header {
            text-align: center;
            padding: 30px 0;
            margin-bottom: 30px;
            background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
            border-radius: 16px;
            box-shadow: 0 10px 40px rgba(99, 102, 241, 0.3);
        }
        
        header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
            text-shadow: 0 2px 10px rgba(0,0,0,0.3);
        }
        
        header p {
            color: rgba(255,255,255,0.8);
            font-size: 1.1rem;
        }
        
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .stat-card {
            background: var(--bg-card);
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            border: 1px solid var(--border);
            transition: transform 0.3s, box-shadow 0.3s;
        }
        
        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .stat-card h3 {
            font-size: 2rem;
            color: var(--primary);
            margin-bottom: 5px;
        }
        
        .stat-card p {
            color: var(--text-muted);
        }
        
        .section {
            background: var(--bg-card);
            border-radius: 16px;
            padding: 25px;
            margin-bottom: 25px;
            border: 1px solid var(--border);
        }
        
        .section h2 {
            color: var(--primary);
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid var(--border);
        }
        
        .form-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .form-group {
            display: flex;
            flex-direction: column;
        }
        
        .form-group label {
            margin-bottom: 5px;
            color: var(--text-muted);
            font-size: 0.9rem;
        }
        
        .form-group input, .form-group select {
            padding: 12px;
            border: 1px solid var(--border);
            border-radius: 8px;
            background: var(--bg-dark);
            color: var(--text);
            font-size: 1rem;
            transition: border-color 0.3s, box-shadow 0.3s;
        }
        
        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2);
        }
        
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
            transition: all 0.3s;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
            color: white;
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(99, 102, 241, 0.4);
        }
        
        .btn-danger {
            background: var(--danger);
            color: white;
        }
        
        .btn-danger:hover {
            background: #dc2626;
        }
        
        .btn-warning {
            background: var(--warning);
            color: white;
        }
        
        .books-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 20px;
        }
        
        .book-card {
            background: var(--bg-dark);
            border-radius: 12px;
            padding: 20px;
            border: 1px solid var(--border);
            transition: all 0.3s;
        }
        
        .book-card:hover {
            border-color: var(--primary);
            box-shadow: 0 5px 20px rgba(99, 102, 241, 0.2);
        }
        
        .book-card h3 {
            color: var(--text);
            margin-bottom: 10px;
            font-size: 1.1rem;
        }
        
        .book-card .meta {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 15px;
        }
        
        .book-card .tag {
            background: var(--primary);
            color: white;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 0.8rem;
        }
        
        .book-card .price {
            background: var(--secondary);
            color: white;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: bold;
        }
        
        .book-card .details {
            color: var(--text-muted);
            font-size: 0.9rem;
            margin-bottom: 15px;
        }
        
        .book-card .actions {
            display: flex;
            gap: 10px;
        }
        
        .book-card .actions button {
            flex: 1;
            padding: 8px;
            font-size: 0.9rem;
        }
        
        .api-docs {
            background: var(--bg-dark);
            border-radius: 8px;
            padding: 15px;
            margin-top: 15px;
        }
        
        .api-docs code {
            color: var(--secondary);
        }
        
        .api-endpoint {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 10px;
            background: var(--bg-card);
            border-radius: 6px;
            margin-bottom: 10px;
        }
        
        .api-method {
            padding: 4px 10px;
            border-radius: 4px;
            font-weight: bold;
            font-size: 0.8rem;
        }
        
        .api-method.get { background: #22c55e; color: white; }
        .api-method.post { background: #3b82f6; color: white; }
        .api-method.put { background: #f59e0b; color: white; }
        .api-method.delete { background: #ef4444; color: white; }
        
        .toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            padding: 15px 25px;
            border-radius: 8px;
            color: white;
            font-weight: 500;
            opacity: 0;
            transform: translateY(20px);
            transition: all 0.3s;
            z-index: 1000;
        }
        
        .toast.show {
            opacity: 1;
            transform: translateY(0);
        }
        
        .toast.success { background: var(--secondary); }
        .toast.error { background: var(--danger); }
        
        @media (max-width: 768px) {
            header h1 { font-size: 1.8rem; }
            .form-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📚 BOOKSTORE</h1>
            <p>Flask + MongoDB + Kubernetes | CRUD Application</p>
        </header>
        
        <div class="stats">
            <div class="stat-card">
                <h3 id="totalBooks">{{ total_books }}</h3>
                <p>Total Books</p>
            </div>
            <div class="stat-card">
                <h3 id="totalCategories">{{ categories|length }}</h3>
                <p>Categories</p>
            </div>
            <div class="stat-card">
                <h3>✅</h3>
                <p>MongoDB Connected</p>
            </div>
            <div class="stat-card">
                <h3>☸️</h3>
                <p>Kubernetes Ready</p>
            </div>
        </div>
        
        <div class="section">
            <h2>➕ Add New Book</h2>
            <form id="addBookForm">
                <div class="form-grid">
                    <div class="form-group">
                        <label>ISBN</label>
                        <input type="text" id="isbn" required placeholder="978-1234567890">
                    </div>
                    <div class="form-group">
                        <label>Title</label>
                        <input type="text" id="title" required placeholder="Book Title">
                    </div>
                    <div class="form-group">
                        <label>Year</label>
                        <input type="number" id="year" required placeholder="2024">
                    </div>
                    <div class="form-group">
                        <label>Price ($)</label>
                        <input type="number" step="0.01" id="price" required placeholder="29.99">
                    </div>
                    <div class="form-group">
                        <label>Pages</label>
                        <input type="number" id="page" placeholder="300">
                    </div>
                    <div class="form-group">
                        <label>Category</label>
                        <input type="text" id="category" required placeholder="IT, Science, Fiction...">
                    </div>
                    <div class="form-group">
                        <label>Author Name</label>
                        <input type="text" id="authorName" placeholder="Author Name">
                    </div>
                    <div class="form-group">
                        <label>Publisher Name</label>
                        <input type="text" id="publisherName" placeholder="Publisher Name">
                    </div>
                </div>
                <button type="submit" class="btn btn-primary">➕ Add Book</button>
            </form>
        </div>
        
        <div class="section">
            <h2>📖 Books Collection</h2>
            <div class="books-grid" id="booksGrid">
                {% for book in books %}
                <div class="book-card" id="book-{{ book._id }}">
                    <h3>{{ book.title }}</h3>
                    <div class="meta">
                        <span class="tag">{{ book.category }}</span>
                        <span class="price">${{ "%.2f"|format(book.price) }}</span>
                    </div>
                    <div class="details">
                        <p><strong>ISBN:</strong> {{ book.isbn }}</p>
                        <p><strong>Year:</strong> {{ book.year }}</p>
                        <p><strong>Pages:</strong> {{ book.page }}</p>
                        {% if book.author %}
                        <p><strong>Author:</strong> {{ book.author.name if book.author.name else 'N/A' }}</p>
                        {% endif %}
                    </div>
                    <div class="actions">
                        <button class="btn btn-warning" onclick="editBook('{{ book._id }}')">✏️ Edit</button>
                        <button class="btn btn-danger" onclick="deleteBook('{{ book._id }}')">🗑️ Delete</button>
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
        
        <div class="section">
            <h2>📡 API Documentation</h2>
            <div class="api-docs">
                <div class="api-endpoint">
                    <span class="api-method get">GET</span>
                    <code>/api/books</code>
                    <span>- List all books</span>
                </div>
                <div class="api-endpoint">
                    <span class="api-method get">GET</span>
                    <code>/api/books/&lt;id&gt;</code>
                    <span>- Get single book</span>
                </div>
                <div class="api-endpoint">
                    <span class="api-method post">POST</span>
                    <code>/api/books</code>
                    <span>- Create new book</span>
                </div>
                <div class="api-endpoint">
                    <span class="api-method put">PUT</span>
                    <code>/api/books/&lt;id&gt;</code>
                    <span>- Update book</span>
                </div>
                <div class="api-endpoint">
                    <span class="api-method delete">DELETE</span>
                    <code>/api/books/&lt;id&gt;</code>
                    <span>- Delete book</span>
                </div>
            </div>
        </div>
    </div>
    
    <div id="toast" class="toast"></div>
    
    <script>
        const API_BASE = '/api/books';
        
        function showToast(message, type = 'success') {
            const toast = document.getElementById('toast');
            toast.textContent = message;
            toast.className = `toast ${type} show`;
            setTimeout(() => toast.classList.remove('show'), 3000);
        }
        
        document.getElementById('addBookForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const book = {
                isbn: document.getElementById('isbn').value,
                title: document.getElementById('title').value,
                year: parseInt(document.getElementById('year').value),
                price: parseFloat(document.getElementById('price').value),
                page: parseInt(document.getElementById('page').value) || 0,
                category: document.getElementById('category').value,
                author: { name: document.getElementById('authorName').value },
                publisher: { name: document.getElementById('publisherName').value }
            };
            
            try {
                const response = await fetch(API_BASE, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(book)
                });
                
                if (response.ok) {
                    showToast('Book added successfully!');
                    setTimeout(() => location.reload(), 1000);
                } else {
                    const error = await response.json();
                    showToast(error.error || 'Failed to add book', 'error');
                }
            } catch (err) {
                showToast('Error: ' + err.message, 'error');
            }
        });
        
        async function deleteBook(id) {
            if (!confirm('Are you sure you want to delete this book?')) return;
            
            try {
                const response = await fetch(`${API_BASE}/${id}`, { method: 'DELETE' });
                if (response.ok) {
                    showToast('Book deleted successfully!');
                    document.getElementById(`book-${id}`).remove();
                } else {
                    showToast('Failed to delete book', 'error');
                }
            } catch (err) {
                showToast('Error: ' + err.message, 'error');
            }
        }
        
        async function editBook(id) {
            const newPrice = prompt('Enter new price:');
            if (newPrice === null) return;
            
            try {
                const response = await fetch(`${API_BASE}/${id}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ price: parseFloat(newPrice) })
                });
                
                if (response.ok) {
                    showToast('Book updated successfully!');
                    setTimeout(() => location.reload(), 1000);
                } else {
                    showToast('Failed to update book', 'error');
                }
            } catch (err) {
                showToast('Error: ' + err.message, 'error');
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    try:
        collection = get_collection()
        books = list(collection.find())
        books = [serialize_doc(book) for book in books]
        categories = list(set(book.get('category', 'Unknown') for book in books))
        return render_template_string(
            HTML_TEMPLATE,
            books=books,
            total_books=len(books),
            categories=categories
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    try:
        db = get_db()
        db.command('ping')
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'service': 'bookstore-flask'
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 503


@app.route('/api/books', methods=['GET'])
def get_all_books():
    try:
        collection = get_collection()
        books = list(collection.find())
        books = [serialize_doc(book) for book in books]
        return jsonify({
            'success': True,
            'count': len(books),
            'data': books
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/books/<book_id>', methods=['GET'])
def get_book(book_id):
    try:
        collection = get_collection()
        book = collection.find_one({'_id': ObjectId(book_id)})
        if book is None:
            return jsonify({
                'success': False,
                'error': 'Book not found'
            }), 404
        return jsonify({
            'success': True,
            'data': serialize_doc(book)
        }), 200
    except InvalidId:
        return jsonify({
            'success': False,
            'error': 'Invalid book ID format'
        }), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/books', methods=['POST'])
def create_book():
    try:
        data = request.get_json()
        required_fields = ['isbn', 'title', 'price']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        book = {
            'isbn': data.get('isbn'),
            'title': data.get('title'),
            'year': data.get('year', 0),
            'price': float(data.get('price', 0)),
            'page': data.get('page', 0),
            'category': data.get('category', 'General'),
            'coverPhoto': data.get('coverPhoto', ''),
            'publisher': data.get('publisher', {}),
            'author': data.get('author', {})
        }
        collection = get_collection()
        result = collection.insert_one(book)
        book['_id'] = str(result.inserted_id)
        
        return jsonify({
            'success': True,
            'message': 'Book created successfully',
            'data': book
        }), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/books/<book_id>', methods=['PUT'])
def update_book(book_id):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No update data provided'
            }), 400
        
        collection = get_collection()
        existing = collection.find_one({'_id': ObjectId(book_id)})
        if existing is None:
            return jsonify({
                'success': False,
                'error': 'Book not found'
            }), 404
        result = collection.update_one(
            {'_id': ObjectId(book_id)},
            {'$set': data}
        )
        updated_book = collection.find_one({'_id': ObjectId(book_id)})
        
        return jsonify({
            'success': True,
            'message': 'Book updated successfully',
            'modified_count': result.modified_count,
            'data': serialize_doc(updated_book)
        }), 200
    except InvalidId:
        return jsonify({
            'success': False,
            'error': 'Invalid book ID format'
        }), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/books/<book_id>', methods=['DELETE'])
def delete_book(book_id):
    try:
        collection = get_collection()
        existing = collection.find_one({'_id': ObjectId(book_id)})
        if existing is None:
            return jsonify({
                'success': False,
                'error': 'Book not found'
            }), 404
        result = collection.delete_one({'_id': ObjectId(book_id)})
        return jsonify({
            'success': True,
            'message': 'Book deleted successfully',
            'deleted_count': result.deleted_count
        }), 200
    except InvalidId:
        return jsonify({
            'success': False,
            'error': 'Invalid book ID format'
        }), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/books/search', methods=['GET'])
def search_books():
    try:
        query = request.args.get('q', '')
        category = request.args.get('category', '')
        collection = get_collection()    
        filter_query = {}
        if query:
            filter_query['title'] = {'$regex': query, '$options': 'i'}
        if category:
            filter_query['category'] = category
        books = list(collection.find(filter_query))
        books = [serialize_doc(book) for book in books]    
        return jsonify({
            'success': True,
            'count': len(books),
            'data': books
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    try:
        collection = get_collection()
        categories = collection.distinct('category')
        return jsonify({
            'success': True,
            'count': len(categories),
            'data': categories
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    print(f"Starting BOOKSTORE Flask Application...")
    print(f"MongoDB Host: {MONGODB_HOST}:{MONGODB_PORT}")
    print(f"Database: {MONGODB_DATABASE}, Collection: {MONGODB_COLLECTION}")
    app.run(host='0.0.0.0', port=port, debug=debug)
