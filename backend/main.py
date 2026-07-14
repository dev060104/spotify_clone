import os
import json
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Spotify Clone Backend")

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # During dev, allow all. In prod, restrict.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_FILE = os.path.join(os.path.dirname(__file__), "database.json")

# In-memory backup of database
DB = {
    "playlists": [],
    "liked_songs": []
}

# Load database if it exists
def load_db():
    global DB
    if os.path.exists(DATABASE_FILE):
        try:
            with open(DATABASE_FILE, "r") as f:
                DB = json.load(f)
        except Exception:
            # Fallback if JSON is corrupted
            DB = {"playlists": [], "liked_songs": []}
    else:
        # Default database state
        DB = {
            "playlists": [
                {
                    "id": "discover-weekly",
                    "name": "Discover Weekly",
                    "description": "Your weekly mixtape of fresh vibes and chill beats.",
                    "song_ids": [1, 2, 3, 4]
                },
                {
                    "id": "coding-focus",
                    "name": "Coding Focus",
                    "description": "Clean instrumentals to keep you in the zone.",
                    "song_ids": [4, 5, 6, 7]
                }
            ],
            "liked_songs": []
        }
        save_db()

def save_db():
    with open(DATABASE_FILE, "w") as f:
        json.dump(DB, f, indent=2)

# Load data on start
load_db()

# Songs Database
SONGS = [
    {
        "id": 1,
        "title": "Naatu Naatu",
        "artist": "Rahul Sipligunj, Kaala Bhairava",
        "album": "RRR",
        "cover_url": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
        "duration": 372,
        "category": "Dance",
        "lyrics": [
            {"time": 0, "text": "[Energetic Beat Intro]"},
            {"time": 15, "text": "Poleramma jathara lo poonakam vachinattu..."},
            {"time": 25, "text": "Naatu naatu naatu naatu veeranaatu!"},
            {"time": 35, "text": "Kirru cheppu vesukoni karra saamu chesinattu..."},
            {"time": 45, "text": "Naatu naatu naatu naatu pichinaatu!"},
            {"time": 60, "text": "[Dhol and Beat Instrumental]"},
            {"time": 90, "text": "Gundelona dhada dhada thala paina thaka thaka..."},
            {"time": 100, "text": "Naatu naatu naatu naatu dhummu lepu!"},
            {"time": 110, "text": "Erra jonna rotte lona mirapa thokku thinanattu..."},
            {"time": 120, "text": "Naatu naatu naatu naatu keka pettu!"},
            {"time": 140, "text": "[Fast Violin and Dance Section]"},
            {"time": 200, "text": "Oori chuttu unna vaallu oogu thunte oogu thunte..."},
            {"time": 210, "text": "Naatu naatu naatu naatu kummeyyi!"},
            {"time": 220, "text": "Chinna peddha bhedham lekka cheera paaga chuttinattu..."},
            {"time": 230, "text": "Naatu naatu naatu naatu rechipodham!"},
            {"time": 300, "text": "[Outro - Energy Dance Fade]"}
        ]
    },
    {
        "id": 2,
        "title": "Butta Bomma",
        "artist": "Armaan Malik",
        "album": "Ala Vaikunthapurramuloo",
        "cover_url": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3",
        "duration": 423,
        "category": "Romance",
        "lyrics": [
            {"time": 0, "text": "[Acoustic Guitar Beats]"},
            {"time": 10, "text": "Butta bomma butta bomma nannu chuttukovve..."},
            {"time": 20, "text": "Zindhagi ke attu ittu nachesindhi nee valla..."},
            {"time": 30, "text": "Kanti chupu thoti nannu katti paresave..."},
            {"time": 40, "text": "Hrudhayamulo choti ichi nannu nilipave..."},
            {"time": 55, "text": "[Sweet Melody Flute Hook]"},
            {"time": 95, "text": "Chinnadhana chinnadhana ninnu chusina kshanamuna..."},
            {"time": 105, "text": "Vollantha oyaluga oogi podheee..."},
            {"time": 115, "text": "Nee pilupu vinagane parugu paruguna..."},
            {"time": 125, "text": "Manasuni neekichanu korithi ninnu..."},
            {"time": 180, "text": "[Guitar and Violin Bridge]"},
            {"time": 220, "text": "Pala thalapulalona theli pothunna nenu..."},
            {"time": 230, "text": "Nee preme naku thoduga unte chaalu..."},
            {"time": 240, "text": "Eppatiki nee dhani ga undipotha nenu..."},
            {"time": 250, "text": "Butta bomma nee koka nene kada raju..."},
            {"time": 320, "text": "[Melodic Fade Out]"}
        ]
    },
    {
        "id": 3,
        "title": "Srivalli",
        "artist": "Sid Sriram",
        "album": "Pushpa: The Rise",
        "cover_url": "https://images.unsplash.com/photo-1488372759477-a7f4df078ca6?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3",
        "duration": 302,
        "category": "Melody",
        "lyrics": [
            {"time": 0, "text": "[Soft Flute and Keyboard Intro]"},
            {"time": 12, "text": "Choope bangaramayene srivalli..."},
            {"time": 22, "text": "Maate manikyamayene srivalli..."},
            {"time": 32, "text": "Nee naduka chusthe chalu thadabaduthundhe..."},
            {"time": 42, "text": "Kanti choopu chalane na manasu laguthundhe..."},
            {"time": 60, "text": "[Sid Sriram Vocal Solo Hook]"},
            {"time": 95, "text": "Yerra chandhanam thoti ninnu poojinchana..."},
            {"time": 105, "text": "Adivi lona ninnu chusi paravasinchana..."},
            {"time": 115, "text": "Konda tholi velugu nuvve na cheliya..."},
            {"time": 125, "text": "Srivalli srivalli srivalli srivalli..."},
            {"time": 160, "text": "[Guitar Picking Interlude]"},
            {"time": 210, "text": "Kalla lona unna maata cheppaleka nenu..."},
            {"time": 220, "text": "Nee ventane thirigaanu pichi vanni la..."},
            {"time": 230, "text": "Okka saari chusi nannu navvithe chaalu..."},
            {"time": 240, "text": "Ee lokame nenu gellichinattu srivalli..."}
        ]
    },
    {
        "id": 4,
        "title": "Samajavaragamana",
        "artist": "Sid Sriram",
        "album": "Ala Vaikunthapurramuloo",
        "cover_url": "https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3",
        "duration": 362,
        "category": "Melody",
        "lyrics": [
            {"time": 0, "text": "[Classical Piano and String Intro]"},
            {"time": 20, "text": "Samajavaragamana... ninu choosi aaga galana..."},
            {"time": 40, "text": "Manasuni harinchina cheliyaa... ninnu maruva galana..."},
            {"time": 60, "text": "Nee kaali andhelaku na gunde thala vanchenu..."},
            {"time": 80, "text": "Nee neeli kanti chupu na upiri nilipenu..."},
            {"time": 100, "text": "[Violin Symphony Breakdown]"},
            {"time": 180, "text": "Mallika manasulona nee preme virisenamma..."},
            {"time": 200, "text": "Gundela chappudu vinava na cheliya..."},
            {"time": 220, "text": "Samajavaragamana... oho samajavaragamana..."},
            {"time": 240, "text": "Okka mata cheppaleka paravasinchana..."}
        ]
    },
    {
        "id": 5,
        "title": "Oo Antava Coo Antava",
        "artist": "Indravathi Chauhan",
        "album": "Pushpa: The Rise",
        "cover_url": "https://images.unsplash.com/photo-1508700115892-45ecd05ae2ad?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3",
        "duration": 395,
        "category": "Dance",
        "lyrics": [
            {"time": 0, "text": "[Raw Folk Synth Intro]"},
            {"time": 12, "text": "Oo antava mava... oo oo antava mava..."},
            {"time": 22, "text": "Oo antava mava... oo oo antava mava..."},
            {"time": 32, "text": "Magavalla buddhe vanka... chebithe vinabadadhu..."},
            {"time": 42, "text": "Chupu chusthe chalu rechipotharu vaallu..."},
            {"time": 70, "text": "[Vibrant Folk Beats and Chorus]"},
            {"time": 110, "text": "Manchi battalesi vachina... ledha koddhi gatti ga unna..."},
            {"time": 120, "text": "Vaalla manasu chudadhu... chusthadhe shareerame..."},
            {"time": 130, "text": "Oo antava mava... oo oo antava mava..."},
            {"time": 140, "text": "Ledha oo antava mava... oo oo antava mava..."}
        ]
    },
    {
        "id": 6,
        "title": "Inkem Inkem Kaavaale",
        "artist": "Sid Sriram",
        "album": "Geetha Govindam",
        "cover_url": "https://images.unsplash.com/photo-1459749411175-04bf5292ceea?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3",
        "duration": 320,
        "category": "Romance",
        "lyrics": [
            {"time": 0, "text": "[Soft acoustic guitar and whistle]"},
            {"time": 10, "text": "Inkem inkem inkem kaavaale... chaale idhi chaale..."},
            {"time": 20, "text": "Neeli neeli kallalona... ninnu chusi nenu paravasinchaga..."},
            {"time": 30, "text": "Gunde thalupu thaduthundhe... nee valapu pilupuga..."},
            {"time": 40, "text": "Inkem inkem inkem kaavaale... na jeevithaniki..."}
        ]
    },
    {
        "id": 7,
        "title": "Adiga Adiga",
        "artist": "Sid Sriram",
        "album": "Ninnu Kori",
        "cover_url": "https://images.unsplash.com/photo-1484876065684-b683cf17d276?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3",
        "duration": 340,
        "category": "Melody",
        "lyrics": [
            {"time": 0, "text": "[Melancholy guitar strings]"},
            {"time": 15, "text": "Adiga adiga ninnu adiga... na gundeni adiga..."},
            {"time": 25, "text": "Nuvvante pranam ani cheppindhe na devatha..."},
            {"time": 35, "text": "Kalla lona nuvve unnavu... kshanamaina maruvalenu..."},
            {"time": 45, "text": "Adiga adiga ninnu adiga... eppatiki nee thode chaale..."}
        ]
    }
]

# Pydantic schemas
class PlaylistCreate(BaseModel):
    name: str
    description: Optional[str] = ""

class PlaylistAddSong(BaseModel):
    song_id: int

@app.get("/api/songs")
def get_songs(category: Optional[str] = None):
    if category:
        return [s for s in SONGS if s["category"].lower() == category.lower()]
    return SONGS

@app.get("/api/songs/{song_id}")
def get_song(song_id: int):
    for s in SONGS:
        if s["id"] == song_id:
            return s
    raise HTTPException(status_code=404, detail="Song not found")

@app.get("/api/search")
def search_songs(q: str):
    if not q:
        return []
    query = q.lower()
    results = []
    for s in SONGS:
        if (query in s["title"].lower() or 
            query in s["artist"].lower() or 
            query in s["album"].lower() or
            query in s["category"].lower()):
            results.append(s)
    return results

@app.get("/api/playlists")
def get_playlists():
    # Hydrate playlist items with full song objects for the frontend
    hydrated_playlists = []
    for p in DB["playlists"]:
        playlist_songs = [s for s in SONGS if s["id"] in p["song_ids"]]
        hydrated_playlists.append({
            "id": p["id"],
            "name": p["name"],
            "description": p["description"],
            "songs": playlist_songs
        })
    return hydrated_playlists

@app.post("/api/playlists")
def create_playlist(playlist: PlaylistCreate):
    new_id = f"playlist-{len(DB['playlists']) + 1}"
    new_playlist = {
        "id": new_id,
        "name": playlist.name,
        "description": playlist.description,
        "song_ids": []
    }
    DB["playlists"].append(new_playlist)
    save_db()
    
    # Return hydrated
    return {
        "id": new_id,
        "name": playlist.name,
        "description": playlist.description,
        "songs": []
    }

@app.get("/api/playlists/{playlist_id}")
def get_playlist(playlist_id: str):
    for p in DB["playlists"]:
        if p["id"] == playlist_id:
            playlist_songs = [s for s in SONGS if s["id"] in p["song_ids"]]
            return {
                "id": p["id"],
                "name": p["name"],
                "description": p["description"],
                "songs": playlist_songs
            }
    raise HTTPException(status_code=404, detail="Playlist not found")

@app.post("/api/playlists/{playlist_id}/songs")
def add_song_to_playlist(playlist_id: str, payload: PlaylistAddSong):
    # Verify song exists
    song_exists = any(s["id"] == payload.song_id for s in SONGS)
    if not song_exists:
        raise HTTPException(status_code=404, detail="Song not found")

    for p in DB["playlists"]:
        if p["id"] == playlist_id:
            if payload.song_id not in p["song_ids"]:
                p["song_ids"].append(payload.song_id)
                save_db()
            playlist_songs = [s for s in SONGS if s["id"] in p["song_ids"]]
            return {
                "id": p["id"],
                "name": p["name"],
                "description": p["description"],
                "songs": playlist_songs
            }
    raise HTTPException(status_code=404, detail="Playlist not found")

@app.delete("/api/playlists/{playlist_id}/songs/{song_id}")
def remove_song_from_playlist(playlist_id: str, song_id: int):
    for p in DB["playlists"]:
        if p["id"] == playlist_id:
            if song_id in p["song_ids"]:
                p["song_ids"].remove(song_id)
                save_db()
            playlist_songs = [s for s in SONGS if s["id"] in p["song_ids"]]
            return {
                "id": p["id"],
                "name": p["name"],
                "description": p["description"],
                "songs": playlist_songs
            }
    raise HTTPException(status_code=404, detail="Playlist not found")

@app.delete("/api/playlists/{playlist_id}")
def delete_playlist(playlist_id: str):
    # Do not allow deleting system playlists
    if playlist_id in ["discover-weekly", "coding-focus"]:
        raise HTTPException(status_code=403, detail="Cannot delete default recommended playlists")
        
    for i, p in enumerate(DB["playlists"]):
        if p["id"] == playlist_id:
            del DB["playlists"][i]
            save_db()
            return {"status": "success", "message": "Playlist deleted"}
    raise HTTPException(status_code=404, detail="Playlist not found")

@app.get("/api/likes")
def get_likes():
    liked_songs = [s for s in SONGS if s["id"] in DB["liked_songs"]]
    return liked_songs

@app.post("/api/likes/{song_id}")
def like_song(song_id: int):
    song_exists = any(s["id"] == song_id for s in SONGS)
    if not song_exists:
        raise HTTPException(status_code=404, detail="Song not found")
        
    if song_id not in DB["liked_songs"]:
        DB["liked_songs"].append(song_id)
        save_db()
    return {"status": "success", "liked": True}

@app.delete("/api/likes/{song_id}")
def unlike_song(song_id: int):
    if song_id in DB["liked_songs"]:
        DB["liked_songs"].remove(song_id)
        save_db()
    return {"status": "success", "liked": False}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
