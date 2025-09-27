from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from recommendations import get_user_recommendations
import pandas as pd
from forms import LoginForm, SignupForm
from flask_migrate import Migrate
from flask import Flask
from flask_wtf import FlaskForm
import csv

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///your_database_name.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'abcd1234'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
migrate = Migrate(app, db)

with app.app_context():
    db.create_all()
    
    with open('movies.csv', newline='') as file:
        reader = csv.reader(file)
        movies = list(reader)
    
# User and Watchlist Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

class Watchlist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    movie_title = db.Column(db.String(200))
    user = db.relationship('User', backref=db.backref('watchlist', lazy=True))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    movies = pd.read_csv('movies.csv')
    return render_template('index.html', movies=movies.to_dict(orient='records'))

@app.route('/')
def homepage():
    return render_template('homepage.html')

@app.route('/profile')
def profile():
    return render_template('profile.html', user=current_user)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        flash("Thank you for contacting us!", "success")
    return render_template('contact.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        hashed_pw = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully!', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for('home'))
        flash('Login failed. Check username/password', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    genre = request.args.get('genre', '')
    year = request.args.get('year', '')

    movies = pd.read_csv('movies.csv')
    filtered_movies = movies[movies['Title'].str.lower().str.contains(query)]

    if genre:
        filtered_movies = filtered_movies[filtered_movies['Genre'].str.contains(genre)]
    if year:
        filtered_movies = filtered_movies[filtered_movies['Year'] == int(year)]

    return render_template('search_results.html', movies=filtered_movies.to_dict(orient='records'))

@app.route('/add_to_watchlist/<string:title>')
@login_required
def add_to_watchlist(title):
    new_entry = Watchlist(user_id=current_user.id, movie_title=title)
    db.session.add(new_entry)
    db.session.commit()
    flash(f'{title} added to your watchlist!', 'success')
    return redirect(url_for('home'))

@app.route('/watchlist')
@login_required
def watchlist():
    user_watchlist = Watchlist.query.filter_by(user_id=current_user.id).all()
    return render_template('watchlist.html', watchlist=user_watchlist)

@app.route('/recommendations')
@login_required
def recommendations():
    user_watchlist = Watchlist.query.filter_by(user_id=current_user.id).all()
    # Use get_user_recommendations as imported at the top
    recommended_movies = get_user_recommendations(
        current_user.id, 'ratings.csv', 'movies.csv', n=5
    )
    return render_template('index.html', movies=recommended_movies)

@app.route('/user_recommendations')
@login_required
def user_recommendations():
    user_id = current_user.id
    recommended_movies = get_user_recommendations(
        user_id, 'ratings.csv', 'movies.csv', n=5
    )
    return render_template('recommendations.html', movies=recommended_movies)

if __name__ == '__main__':
    app.run(debug=True)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # ⬅️ This creates the tables if they don’t exist
    app.run(debug=True)
# This line ensures that the database is created when the app starts
# and that the app runs in debug mode for development purposes.
# Make sure to replace 'your_database_name.db' with your actual database name.
# The app will now be able to handle user authentication, watchlists, and movie recommendations.
# The database will be created if it does not exist, and the app will run in debug mode for easier development and testing.
# Ensure that the 'movies.csv' file is present in the same directory as this script or provide the correct path to it.
# The app will also handle user authentication, allowing users to sign up, log in, and manage their watchlists.
# The recommendations feature will provide personalized movie suggestions based on the user's watchlist.
# The app is structured to be modular, with separate routes for different functionalities like home, about, contact, signup, login, logout,
# search, watchlist, and recommendations.