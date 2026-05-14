import csv
import sqlite3
import json
import re

conn = sqlite3.connect('movies.db')
cursor = conn.cursor()

count = 0

with open('movie_data.csv', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if count >= 500:
            break

        movie_name = row.get('movie_title', '').strip()
        if not movie_name:
            continue

        year_value = row.get('year_released', '').strip()
        if not year_value.isdigit():
            continue
        year = int(year_value)
        if year < 1888 or year > 2026:
            continue

        try:
            rating = float(row.get('vote_average', '0') or 0)
        except ValueError:
            continue
        if rating == 0:
            continue

        raw_genre = row.get('genres', '').strip()
        try:
            genres_list = json.loads(raw_genre)
            genre_name = genres_list[0] if genres_list else 'Other'
        except json.JSONDecodeError:
            genre_name = 'Other'

        poster_url = row.get('image_url', '').strip()
        plot = row.get('overview', '').strip()

        try:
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
                    watched
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                movie_name,
                year,
                rating,
                None,
                '',
                genre_name,
                poster_url,
                plot,
                0
            ))
            count += 1
        except sqlite3.IntegrityError:
            continue

conn.commit()
conn.close()
print(f"Done! {count} movies imported.")