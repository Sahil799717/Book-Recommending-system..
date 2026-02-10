import os
from flask import Flask, render_template, request
import pickle
import numpy as np

# Base directory of app.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Model directory
MODEL_DIR = os.path.join(BASE_DIR, 'model')

# Load pickle files
popular_df = pickle.load(open(os.path.join(MODEL_DIR, 'popular.pkl'), 'rb'))
pt = pickle.load(open(os.path.join(MODEL_DIR, 'pt.pkl'), 'rb'))
books = pickle.load(open(os.path.join(MODEL_DIR, 'books.pkl'), 'rb'))
similarity_scores = pickle.load(open(os.path.join(MODEL_DIR, 'similarity_scores.pkl'), 'rb'))

app = Flask(__name__)

@app.route('/')
def index():
    return render_template(
        'index.html',
        book_name=list(popular_df['Book-Title'].values),
        author=list(popular_df['Book-Author'].values),
        image=list(popular_df['Image-URL-M'].values),
        votes=list(popular_df['num_ratings'].values),
        rating=list(popular_df['avg_rating'].values)
    )

@app.route('/recommend')
def recommend_ui():
    return render_template('recommend.html')

@app.route('/recommend_books', methods=['POST'])
def recommend():
    user_input = request.form.get('user_input')

    if user_input not in pt.index:
        return render_template(
            'recommend.html',
            error="Book not found. Please enter exact book name."
        )

    index = np.where(pt.index == user_input)[0][0]
    similar_items = sorted(
        list(enumerate(similarity_scores[index])),
        key=lambda x: x[1],
        reverse=True
    )[1:5]

    data = []
    for i in similar_items:
        temp_df = books[books['Book-Title'] == pt.index[i[0]]]
        data.append([
            temp_df.iloc[0]['Book-Title'],
            temp_df.iloc[0]['Book-Author'],
            temp_df.iloc[0]['Image-URL-M']
        ])

    return render_template('recommend.html', data=data)

if __name__ == '__main__':
    app.run(debug=True)
