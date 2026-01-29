const audio = document.getElementById('audio-player');
const playBtn = document.getElementById('play-btn');
const title = document.getElementById('current-title');
const artist = document.getElementById('current-artist');

function playSong(file, songName, artistName) {
    // In a real app, file would be a URL to static/music/filename.mp3
    audio.src = `/static/music/${file}`;
    audio.play();

    title.innerText = songName;
    artist.innerText = artistName;

    playBtn.classList.remove('fa-play-circle');
    playBtn.classList.add('fa-pause-circle');
}

function togglePlay() {
    if (audio.paused) {
        audio.play();
        playBtn.classList.remove('fa-play-circle');
        playBtn.classList.add('fa-pause-circle');
    } else {
        audio.pause();
        playBtn.classList.add('fa-play-circle');
        playBtn.classList.remove('fa-pause-circle');
    }
}

// Search Logic (AJAX)
function performSearch() {
    const query = document.getElementById('search-bar').value;
    const contentArea = document.getElementById('content-area');

    if(query.length > 2) {
        fetch(`/search?q=${query}`)
            .then(response => response.json())
            .then(data => {
                let html = '<h3>Songs</h3><div class="card-grid">';
                data.songs.forEach(song => {
                    html += `
                <div class="card" onclick="playSong('${song.file}', '${song.title}', '${song.artist}')">
                    <h4>${song.title}</h4>
                    <p>${song.artist}</p>
                </div>`;
                });
                html += '</div>';
                contentArea.innerHTML = html;
            });
    }
}

function createPlaylist() {
    const name = prompt("Enter playlist name:");
    if(name) {
        fetch('/create_playlist', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({name: name})
        })
            .then(res => res.json())
            .then(data => {
                if(data.success) {
                    // Add to sidebar DOM
                    const ul = document.getElementById('playlist-list');
                    const li = document.createElement('li');
                    li.innerText = data.name;
                    ul.appendChild(li);
                }
            });
    }
}