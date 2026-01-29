# 🎵 Spotify Clone Web App

A full-stack **Spotify Clone** web application built to replicate core Spotify features and UI using modern web technologies.

This project is mainly created for **learning purposes** — to practice APIs, backend development, and GitHub workflow.

---

## 🚀 Tech Stack

🧠 Backend:
- 🐍 Flask (Python)

🎧 API:
- 🎼 Spotify Web API (Spotipy)

🎨 Frontend:
- 🧾 HTML  
- 🎨 CSS  
- ⚡ JavaScript  

💾 Database:
- 📂 SQLite (for local songs & data)

---

## ✨ Features

✅ Spotify Authentication (Login with Spotify)  
🎵 Search Songs, Artists & Albums  
📁 Create & Manage Playlists  
👤 Follow & Unfollow Artists  
▶️ Local Music Player  
🎧 Spotify-style UI & Player Controls  
📱 Responsive Design  

---
Spotify_clone_App/
│
├── static/
│ ├── css/
│ ├── js/
│
├── templates/
│ ├── index.html
│ ├── player.html
│
├── app.py
├── requirements.txt
├── .env
└── README.md

---

## ⚙️ Setup & Installation

Follow these steps to run the project locally:

### 📥 1. Clone the repository

git clone https://github.com/Thota-Narendra/Spotify_clone_App.git

###📁 2. Go to project folder

cd Spotify_clone_App

###🔐 3. Create .env file
Create a file named .env in the root folder and add:
```
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
SPOTIFY_REDIRECT_URI=http://localhost:5000/callback
👉 Get credentials from: https://developer.spotify.com/dashboard/
```

###📦 4. Install dependencies

pip install -r requirements.txt

###▶️ 5. Run the application

python app.py

Then open browser:
http://localhost:5000

