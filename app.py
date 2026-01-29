import os
from flask import Flask, render_template, redirect, url_for, request, jsonify, flash
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, LoginManager, login_user, login_required, logout_user, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'spotify_premium_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///spotify.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/images'
app.config['MUSIC_FOLDER'] = 'static/music'

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# --- MODELS ---
playlist_songs = db.Table('playlist_songs',
                          db.Column('playlist_id', db.Integer, db.ForeignKey('playlist.id'), primary_key=True),
                          db.Column('song_id', db.Integer, db.ForeignKey('song.id'), primary_key=True)
                          )

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    profile_pic = db.Column(db.String(150), default='default_user.png')
    playlists = db.relationship('Playlist', backref='owner', lazy=True)

class Artist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    image_file = db.Column(db.String(150), default='default_artist.png')
    albums = db.relationship('Album', backref='artist', lazy=True)

class Album(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    cover_image = db.Column(db.String(255), default='default_album.png')
    artist_id = db.Column(db.Integer, db.ForeignKey('artist.id'), nullable=False)
    songs = db.relationship('Song', backref='album', lazy=True)

class Song(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    album_id = db.Column(db.Integer, db.ForeignKey('album.id'), nullable=False)

class Playlist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    songs = db.relationship('Song', secondary=playlist_songs, backref='in_playlists')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- ROUTES ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('index'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    hashed_pw = generate_password_hash(password)

    if User.query.filter_by(email=email).first():
        flash('Email already exists')
        return redirect(url_for('login'))

    new_user = User(username=username, email=email, password=hashed_pw)
    db.session.add(new_user)
    db.session.commit()
    login_user(new_user)
    return redirect(url_for('index'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    albums = Album.query.all()
    return render_template('index.html', albums=albums, playlists=current_user.playlists)

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    songs = []
    if query:
        songs = Song.query.filter(Song.title.ilike(f'%{query}%')).all()
    return render_template('search_results.html', songs=songs, query=query, playlists=current_user.playlists)

@app.route('/playlist/create', methods=['POST'])
@login_required
def create_playlist():
    name = request.json.get('name', 'My Playlist')
    new_playlist = Playlist(name=name, owner=current_user)
    db.session.add(new_playlist)
    db.session.commit()
    return jsonify({'id': new_playlist.id, 'name': new_playlist.name})

@app.route('/playlist/<int:playlist_id>')
@login_required
def playlist_view(playlist_id):
    playlist = Playlist.query.get_or_404(playlist_id)
    return render_template('playlist.html', playlist=playlist, playlists=current_user.playlists)

@app.route('/playlist/<int:playlist_id>/update_name', methods=['POST'])
@login_required
def update_playlist_name(playlist_id):
    playlist = Playlist.query.get_or_404(playlist_id)
    if playlist.owner == current_user:
        playlist.name = request.json.get('name')
        db.session.commit()
    return jsonify({'success': True})

@app.route('/playlist/add_song', methods=['POST'])
@login_required
def add_song_to_playlist():
    data = request.json
    playlist = Playlist.query.get(data['playlist_id'])
    song = Song.query.get(data['song_id'])
    if playlist and song and playlist.owner == current_user:
        if song not in playlist.songs:
            playlist.songs.append(song)
            db.session.commit()
            return jsonify({'success': True})
    return jsonify({'success': False})

@app.route('/playlist/remove_song', methods=['POST'])
@login_required
def remove_song_from_playlist():
    data = request.json
    playlist = Playlist.query.get(data['playlist_id'])
    song = Song.query.get(data['song_id'])
    if playlist and song and playlist.owner == current_user:
        if song in playlist.songs:
            playlist.songs.remove(song)
            db.session.commit()
            return jsonify({'success': True})
    return jsonify({'success': False})

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.username = request.form.get('username')
        current_user.email = request.form.get('email')
        if 'profile_pic' in request.files:
            file = request.files['profile_pic']
            if file.filename != '':
                filename = secure_filename(file.filename)
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                current_user.profile_pic = filename
        db.session.commit()
        return redirect(url_for('profile'))
    return render_template('profile.html', user=current_user, playlists=current_user.playlists)

@app.route('/admin/upload', methods=['GET', 'POST'])
@login_required
def upload_song():
    if request.method == 'POST':
        artist_name = request.form.get('artist')
        album_title = request.form.get('album')
        song_title = request.form.get('title')
        mp3_file = request.files['mp3_file']
        cover_file = request.files['cover_file']

        if mp3_file and song_title:
            os.makedirs(app.config['MUSIC_FOLDER'], exist_ok=True)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

            mp3_filename = secure_filename(mp3_file.filename)
            mp3_file.save(os.path.join(app.config['MUSIC_FOLDER'], mp3_filename))

            cover_filename = 'default_album.png'
            if cover_file:
                cover_filename = secure_filename(cover_file.filename)
                cover_file.save(os.path.join(app.config['UPLOAD_FOLDER'], cover_filename))

            artist = Artist.query.filter_by(name=artist_name).first()
            if not artist:
                artist = Artist(name=artist_name, image_file=cover_filename)
                db.session.add(artist)
                db.session.commit()

            album = Album.query.filter_by(title=album_title).first()
            if not album:
                album = Album(title=album_title, cover_image=cover_filename, artist=artist)
                db.session.add(album)
                db.session.commit()

            new_song = Song(title=song_title, file_path=mp3_filename, album=album)
            db.session.add(new_song)
            db.session.commit()
            flash('Song uploaded successfully!')
            return redirect(url_for('upload_song'))

    return render_template('admin.html', playlists=current_user.playlists)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)