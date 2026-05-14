import sqlite3
import datetime
from flask import Flask, jsonify, request, render_template
import database

app = Flask(__name__)

# serve the homepage
@app.route('/')
def index():
    return render_template('index.html')

# get paged movie results for the main list
@app.route('/movies', methods=['GET'])
def get_movies():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page

    conn = database.get_db()
    cursor = conn.cursor()

    # beginner SQL comment: select a page of movies with metadata
    cursor.execute('''
        SELECT *
        FROM movies
        ORDER BY watched DESC, date_added DESC
        LIMIT ? OFFSET ?
    ''', (per_page, offset))
    movies = cursor.fetchall()

    cursor.execute('SELECT COUNT(*) FROM movies')
    total = cursor.fetchone()[0]
    total_pages = (total + per_page - 1) // per_page

    conn.close()
    return jsonify({
        'movies': [dict(row) for row in movies],
        'page': page,
        'total_pages': total_pages
    })

# get all movies for client-side filtering and stats
@app.route('/movies/all', methods=['GET'])
def get_all_movies():
    conn = database.get_db()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT *
        FROM movies
        ORDER BY watched DESC, date_added DESC
    ''')
    movies = cursor.fetchall()
    conn.close()
    return jsonify([dict(row) for row in movies])

# get title suggestions for autocomplete
@app.route('/movies/suggestions', methods=['GET'])
def movie_suggestions():
    query = request.args.get('q', '').strip().lower()
    conn = database.get_db()
    cursor = conn.cursor()

    if query:
        cursor.execute('''
            SELECT id, movie_name, year, genre, poster_url, plot, rating, user_rating, watched
            FROM movies
            WHERE lower(movie_name) LIKE ?
            ORDER BY movie_name
            LIMIT 10
        ''', (f'%{query}%',))
    else:
        cursor.execute('''
            SELECT id, movie_name, year, genre, poster_url, plot, rating, user_rating, watched
            FROM movies
            ORDER BY movie_name
            LIMIT 10
        ''')

    suggestions = cursor.fetchall()
    conn.close()
    return jsonify([dict(row) for row in suggestions])

# add a new movie or add metadata for a selected suggestion
@app.route('/movies', methods=['POST'])
def add_movie():
    data = request.get_json()
    conn = database.get_db()
    cursor = conn.cursor()

    # beginner SQL comment: insert a new movie record with plain text genre and poster info
    cursor.execute('''
        INSERT INTO movies (
            movie_name,
            year,
            rating,
            user_rating,
            my_review,
            genre,
            poster_url,
            plot,
            watched,
            watched_date
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data.get('movie_name'),
        data.get('year'),
        data.get('rating'),
        data.get('user_rating'),
        data.get('my_review', ''),
        data.get('genre', 'Unknown'),
        data.get('poster_url', ''),
        data.get('plot', ''),
        data.get('watched', 0),
        data.get('watched_date')
    ))

    conn.commit()
    conn.close()
    return jsonify({'message': 'Movie added!'}), 201

# update an existing movie item
@app.route('/movies/<int:id>', methods=['PUT'])
def update_movie(id):
    data = request.get_json()
    conn = database.get_db()
    cursor = conn.cursor()

    watched = int(data.get('watched', 0))
    watched_date = data.get('watched_date')
    if watched and not watched_date:
        watched_date = datetime.date.today().isoformat()
    if not watched:
        watched_date = None

    # beginner SQL comment: update watched state, review, and user rating for this movie
    cursor.execute('''
        UPDATE movies
        SET my_review = ?,
            user_rating = ?,
            watched = ?,
            watched_date = ?
        WHERE id = ?
    ''', (
        data.get('my_review', ''),
        data.get('user_rating'),
        watched,
        watched_date,
        id
    ))

    conn.commit()
    conn.close()
    return jsonify({'message': 'Movie updated!'}), 200

# delete a movie
@app.route('/movies/<int:id>', methods=['DELETE'])
def delete_movie(id):
    conn = database.get_db()
    cursor = conn.cursor()

    cursor.execute('DELETE FROM movies WHERE id = ?', (id,))

    conn.commit()
    conn.close()
    return jsonify({'message': 'Movie deleted!'}), 200

# run the app
if __name__ == '__main__':
    database.init_db()
    app.run(debug=True)

