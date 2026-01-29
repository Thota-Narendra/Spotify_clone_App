const audio = document.getElementById('audio-source');
const playBtn = document.getElementById('play-btn');
const seekBar = document.getElementById('seek-bar');
const currentTimeSpan = document.getElementById('current-time');
const durationTimeSpan = document.getElementById('duration-time');
const playerImg = document.getElementById('player-img');

let songQueue = [];
let currentSongIndex = 0;

// Play Single Song
function playSong(file, title, artist, cover) {
    cover = cover || 'https://via.placeholder.com/56';
    songQueue = [{file, title, artist, cover}];
    currentSongIndex = 0;
    loadAndPlay(songQueue[0]);
}

// Play Playlist
function loadQueue(songList, startIndex) {
    songQueue = songList;
    currentSongIndex = startIndex;
    loadAndPlay(songQueue[currentSongIndex]);
}

function loadAndPlay(song) {
    audio.src = `/static/music/${song.file}`;
    document.getElementById('player-title').innerText = song.title;
    document.getElementById('player-artist').innerText = song.artist;
    if(playerImg) {
        playerImg.src = song.cover;
        playerImg.style.display = 'block';
    }
    audio.play();
    updatePlayIcon(true);
}

function togglePlay() {
    if (audio.paused) {
        if(audio.src) { audio.play(); updatePlayIcon(true); }
    } else {
        audio.pause(); updatePlayIcon(false);
    }
}

function updatePlayIcon(isPlaying) {
    playBtn.className = isPlaying ? "fas fa-pause-circle" : "fas fa-play-circle";
}

function playNext() {
    if (currentSongIndex < songQueue.length - 1) {
        currentSongIndex++;
        loadAndPlay(songQueue[currentSongIndex]);
    }
}

function playPrevious() {
    if (audio.currentTime > 3) {
        audio.currentTime = 0;
    } else if (currentSongIndex > 0) {
        currentSongIndex--;
        loadAndPlay(songQueue[currentSongIndex]);
    }
}

function updateProgress() {
    if (isNaN(audio.duration)) return;
    seekBar.value = (audio.currentTime / audio.duration) * 100;
    currentTimeSpan.innerText = formatTime(audio.currentTime);
    durationTimeSpan.innerText = formatTime(audio.duration);
}

function seekAudio() {
    audio.currentTime = (seekBar.value / 100) * audio.duration;
}

function formatTime(s) {
    const min = Math.floor(s / 60);
    const sec = Math.floor(s % 60);
    return `${min}:${sec < 10 ? '0' + sec : sec}`;
}

function setVolume(v) { audio.volume = v; }

function createNewPlaylist() {
    const name = prompt("Enter playlist name:");
    if (name) {
        fetch('/playlist/create', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ name: name })
        }).then(() => location.reload());
    }
}