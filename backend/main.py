import os
import json
import shutil
import time
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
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
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
AUDIO_DIR = os.path.join(STATIC_DIR, "audio")
COVERS_DIR = os.path.join(STATIC_DIR, "covers")

# Create static directories dynamically
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(COVERS_DIR, exist_ok=True)

# Mount static files folder
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# In-memory backup of database
DB = {
    "playlists": [],
    "liked_songs": [],
    "custom_songs": []
}

# Songs Database - Expanded Multi-Language Library (19 Iconic Songs Across 7 Languages)
SONGS = [
    {
        "id": 1,
        "title": "Naatu Naatu",
        "artist": "Rahul Sipligunj, Kaala Bhairava",
        "album": "RRR",
        "cover_url": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
        "duration": 372,
        "category": "Telugu",
        "audio_description": "This is the Oscar-winning energetic dance anthem from RRR. It describes high-intensity rural dances, traditional village festivities, and the pride of Indian culture, set to a racing 125 BPM beat.",
        "lyrics": [
            {"time": 0, "text": "[Energetic Beat Intro]"},
            {"time": 15, "text": "Poleramma jathara lo poonakam vachinattu..."},
            {"time": 25, "text": "Naatu naatu naatu naatu veeranaatu!"},
            {"time": 35, "text": "Kirru cheppu vesukoni karra saamu chesinattu..."},
            {"time": 45, "text": "Naatu naatu naatu naatu pichinaatu!"},
            {"time": 90, "text": "Gundelona dhada dhada thala paina thaka thaka..."},
            {"time": 100, "text": "Naatu naatu naatu naatu dhummu lepu!"},
            {"time": 110, "text": "Erra jonna rotte lona mirapa thokku thinanattu..."},
            {"time": 120, "text": "Naatu naatu naatu naatu keka pettu!"},
            {"time": 200, "text": "Oori chuttu unna vaallu oogu thunte oogu thunte..."},
            {"time": 210, "text": "Naatu naatu naatu naatu kummeyyi!"}
        ]
    },
    {
        "id": 2,
        "title": "Srivalli",
        "artist": "Sid Sriram",
        "album": "Pushpa: The Rise",
        "cover_url": "https://images.unsplash.com/photo-1488372759477-a7f4df078ca6?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3",
        "duration": 423,
        "category": "Telugu",
        "audio_description": "A soulful romantic melody from Pushpa: The Rise. Sung by Sid Sriram, it depicts Pushpa's infatuation with Srivalli, noting that while the world bows down to his power, he willingly bends his head in awe of her beauty.",
        "lyrics": [
            {"time": 0, "text": "[Soft Flute and Keyboard Intro]"},
            {"time": 12, "text": "Choope bangaramayene srivalli..."},
            {"time": 22, "text": "Maate manikyamayene srivalli..."},
            {"time": 32, "text": "Nee naduka chusthe chalu thadabaduthundhe..."},
            {"time": 42, "text": "Kanti choopu chalane na manasu laguthundhe..."},
            {"time": 95, "text": "Yerra chandhanam thoti ninnu poojinchana..."},
            {"time": 105, "text": "Adivi lona ninnu chusi paravasinchana..."}
        ]
    },
    {
        "id": 3,
        "title": "Butta Bomma",
        "artist": "Armaan Malik",
        "album": "Ala Vaikunthapurramuloo",
        "cover_url": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3",
        "duration": 423,
        "category": "Telugu",
        "audio_description": "A sweet romantic song from Ala Vaikunthapurramuloo. The song compares the beloved to a beautiful traditional doll (Butta Bomma) and expresses the protagonist's deep affection and how his life has turned into a beautiful dream because of her.",
        "lyrics": [
            {"time": 0, "text": "[Acoustic Guitar Beats]"},
            {"time": 10, "text": "Butta bomma butta bomma nannu chuttukovve..."},
            {"time": 20, "text": "Zindhagi ke attu ittu nachesindhi nee valla..."},
            {"time": 30, "text": "Kanti chupu thoti nannu katti paresave..."},
            {"time": 40, "text": "Hrudhayamulo choti ichi nannu nilipave..."}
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
        "category": "Telugu",
        "audio_description": "A grand classical-fusion melody from Ala Vaikunthapurramuloo. It highlights a lover praising his lady's elegant, swan-like gait, beautiful feet, and expressive eyes, declaring that his heart surrenders to her anklets.",
        "lyrics": [
            {"time": 0, "text": "[Classical Piano and String Intro]"},
            {"time": 20, "text": "Samajavaragamana... ninu choosi aaga galana..."},
            {"time": 40, "text": "Manasuni harinchina cheliyaa... ninnu maruva galana..."},
            {"time": 60, "text": "Nee kaali andhelaku na gunde thala vanchenu..."}
        ]
    },
    {
        "id": 5,
        "title": "Kesariya",
        "artist": "Arijit Singh",
        "album": "Brahmastra",
        "cover_url": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3",
        "duration": 302,
        "category": "Hindi",
        "audio_description": "A beautiful romantic anthem from the movie Brahmastra, sung by Arijit Singh. It describes how the presence of the beloved fills the protagonist's life with saffron colors (Kesariya), representing warmth, happiness, and spiritual bliss.",
        "lyrics": [
            {"time": 0, "text": "[Melodic Acoustic Guitar Intro]"},
            {"time": 12, "text": "Mujh ko itna bataye koi, kaise tujh se dil na lagaye koi..."},
            {"time": 22, "text": "Rabba ne tujh ko banane mein, kar di hai husn ki khaali tijoriyan..."},
            {"time": 32, "text": "Kesariya tera ishq hai piya, rang jaaun jo main haath lagaaun..."},
            {"time": 42, "text": "Sajada tera karke hi savera, saanjh kaaye mera thikaana..."}
        ]
    },
    {
        "id": 6,
        "title": "Tum Hi Ho",
        "artist": "Arijit Singh",
        "album": "Aashiqui 2",
        "cover_url": "https://images.unsplash.com/photo-1518609878373-06d740f60d8b?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3",
        "duration": 362,
        "category": "Hindi",
        "audio_description": "The legendary love ballad from Aashiqui 2, sung by Arijit Singh. This track defined romantic music in Bollywood for a decade, expressing complete dedication, surrender, and life-long commitment to the beloved.",
        "lyrics": [
            {"time": 0, "text": "[Soft Piano Intro]"},
            {"time": 10, "text": "Hum tere bin ab reh nahi sakte, tere bina kya wajood mera..."},
            {"time": 20, "text": "Tujh se juda agar ho jaayenge, toh khud se hi ho jaayenge juda..."},
            {"time": 30, "text": "Kyunki tum hi ho, ab tum hi ho, zindagi ab tum hi ho..."},
            {"time": 40, "text": "Chain bhi, mera dard bhi, meri aashiqui ab tum hi ho..."}
        ]
    },
    {
        "id": 7,
        "title": "Chaiyya Chaiyya",
        "artist": "Sukhwinder Singh, Sapna Awasthi",
        "album": "Dil Se",
        "cover_url": "https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3",
        "duration": 405,
        "category": "Hindi",
        "audio_description": "An iconic, fast-tempo Sufi-pop dance song from Dil Se, famous for being filmed on top of a moving train. It describes pure spiritual ecstasy and devotion to one's lover under the shade of love.",
        "lyrics": [
            {"time": 0, "text": "[Energetic Train Beat and Sufi Chorus]"},
            {"time": 15, "text": "Jinke sar ho ishq ki chhaaon, paon ke neeche jannat hogi..."},
            {"time": 25, "text": "Chal chaiyya chaiyya chaiyya chaiyya, chal chaiyya chaiyya..."},
            {"time": 35, "text": "Saare ishq ki chhaaon chal chaiyya chaiyya..."}
        ]
    },
    {
        "id": 8,
        "title": "Kabira",
        "artist": "Tochi Raina, Rekha Bhardwaj",
        "album": "Yeh Jawaani Hai Deewani",
        "cover_url": "https://images.unsplash.com/photo-1484876065684-b683cf17d276?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3",
        "duration": 340,
        "category": "Hindi",
        "audio_description": "A melancholic and beautiful acoustic folk track about friendship, homecomings, and letting go. It features traditional Sufi chants combined with modern acoustic guitars.",
        "lyrics": [
            {"time": 0, "text": "[Acoustic Guitar Strum Intro]"},
            {"time": 10, "text": "Kaisi teri khudgarzi, na dhoop chune na chhaaon..."},
            {"time": 20, "text": "Re Kabira maan jaa, re Kabira maan jaa..."},
            {"time": 30, "text": "Aaja tujhko pukaarein teri parchhaiyaan..."}
        ]
    },
    {
        "id": 9,
        "title": "Zingaat",
        "artist": "Ajay-Atul",
        "album": "Sairat",
        "cover_url": "https://images.unsplash.com/photo-1470225620780-dba8ba36b745?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-9.mp3",
        "duration": 395,
        "category": "Marathi",
        "audio_description": "A highly energetic, fast-tempo Marathi folk-pop dance track from the blockbuster Sairat. Made with traditional energetic drums, raw rhythms, and catchy hooks, it forces everyone to dance immediately!",
        "lyrics": [
            {"time": 0, "text": "[High-tempo Dhol and Synthesizer Intro]"},
            {"time": 15, "text": "Majhi kavad aathavun aathavun, gaalaatla gaalaat hasatoy..."},
            {"time": 25, "text": "Shyam bhaya gora bhaya jhaala ga, zing zing zingaat!"},
            {"time": 35, "text": "Premacha asha pichu baana sutala ga, zingaat zingaat..."}
        ]
    },
    {
        "id": 10,
        "title": "Apsara Aali",
        "artist": "Bela Shende",
        "album": "Natarang",
        "cover_url": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-10.mp3",
        "duration": 310,
        "category": "Marathi",
        "audio_description": "A beautiful and traditional Lavani song from the movie Natarang. It describes the heavenly beauty of a dancer (Apsara) stepping onto the stage, blending classical instruments with Marathi folk poetry.",
        "lyrics": [
            {"time": 0, "text": "[Traditional Sitar and Ghunghroo Intro]"},
            {"time": 12, "text": "Apsara aali, apsara aali, indra sabhetun apsara aali..."},
            {"time": 24, "text": "Lakh lakh tejo-mayi rupa chi majha thali..."},
            {"time": 36, "text": "Sajali ashik ragaat majhi lavani..."}
        ]
    },
    {
        "id": 11,
        "title": "Ami Je Tomar",
        "artist": "Shreya Ghoshal",
        "album": "Bhool Bhulaiyaa",
        "cover_url": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
        "duration": 320,
        "category": "Bengali",
        "audio_description": "A classic Bengali semi-classical romantic composition, depicting eternal love, separation, and deep longing. It blends elements of traditional Kathak dance rhythm and haunted melodious vocals.",
        "lyrics": [
            {"time": 0, "text": "[Haunting classical tanpura and sitar intro]"},
            {"time": 12, "text": "Ami je tomar, shudhu je tomar, shudhu je tomar..."},
            {"time": 22, "text": "Momo chitte niti nritye ke baje, ami je tomar..."},
            {"time": 32, "text": "Pran bhoriye, trisha horiye, ke baje, ami je tomar..."}
        ]
    },
    {
        "id": 12,
        "title": "Boba Tunnel",
        "artist": "Anupam Roy",
        "album": "Autograph",
        "cover_url": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3",
        "duration": 290,
        "category": "Bengali",
        "audio_description": "A popular modern acoustic Bengali track from the movie Autograph. It represents urban relationships, quiet thoughts, and artistic storytelling through simple strings.",
        "lyrics": [
            {"time": 0, "text": "[Soft Acoustic Guitar Strumming]"},
            {"time": 10, "text": "Boba tunnel er opar, bhalobasha khonje shompad..."},
            {"time": 20, "text": "Chaya-chobi ghure ghure pore ache ayna barbad..."},
            {"time": 30, "text": "Khola chithi likhechi tor naame..."}
        ]
    },
    {
        "id": 13,
        "title": "Arabic Kuthu",
        "artist": "Anirudh Ravichander, Jonita Gandhi",
        "album": "Beast",
        "cover_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3",
        "duration": 340,
        "category": "Tamil",
        "audio_description": "A massive viral Tamil-Arabic fusion dance anthem from the movie Beast. Formulated by Anirudh, it mixes Arabic lute instruments with local Tamil folk beats (Kuthu), creating a high-energy dance craze.",
        "lyrics": [
            {"time": 0, "text": "[Arabic lute and fast beat sequence]"},
            {"time": 10, "text": "Halamithi habibo, halamithi habibo..."},
            {"time": 20, "text": "Kela kela thaan paada varuthae, malama pitha pithadhae..."},
            {"time": 30, "text": "Nee kora kora vizhiyala kolladhae, halamithi habibo..."}
        ]
    },
    {
        "id": 14,
        "title": "Tum Tum",
        "artist": "Sri Vardhini, Aditi, Anisha",
        "album": "Enemy",
        "cover_url": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3",
        "duration": 280,
        "category": "Tamil",
        "audio_description": "A cheerful, traditional Tamil wedding celebration song that went viral globally. The track is full of local wedding percussion and sweet celebratory vocal harmonies.",
        "lyrics": [
            {"time": 0, "text": "[Wedding Nadhaswaram and Beats Intro]"},
            {"time": 10, "text": "Hey tum tum, hey tum tum, kalyana vaibhogame..."},
            {"time": 20, "text": "Manjalum kungumamum veesum vaasalilae..."},
            {"time": 30, "text": "Jodi porutham nalla porutham, vaazhthalam vaanga..."}
        ]
    },
    {
        "id": 15,
        "title": "Why This Kolaveri Di",
        "artist": "Dhanush",
        "album": "3",
        "cover_url": "https://images.unsplash.com/photo-1470225620780-dba8ba36b745?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3",
        "duration": 250,
        "category": "Tamil",
        "audio_description": "The viral global sensation from Dhanush and Anirudh. Written in Tanglish (Tamil-English), it is a lighthearted, humorous 'soup' song describing post-breakup blues over a simple acoustic rhythm.",
        "lyrics": [
            {"time": 0, "text": "[Casual studio acoustic beats and Dhanush talking]"},
            {"time": 12, "text": "Why this kolaveri kolaveri kolaveri di..."},
            {"time": 22, "text": "Distance-la moonu-u, moonu color-u white-u..."},
            {"time": 32, "text": "White-u color-u background-u, girl-u heart-u black-u..."}
        ]
    },
    {
        "id": 16,
        "title": "Malare",
        "artist": "Vijay Yesudas",
        "album": "Premam",
        "cover_url": "https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3",
        "duration": 405,
        "category": "Malayalam",
        "audio_description": "A beautiful romantic Malayalam melody from the classic movie Premam. Written as a tribute to nature and love, it blends acoustic guitars and flutes to describe the protagonist's feelings of infatuation.",
        "lyrics": [
            {"time": 0, "text": "[Acoustic guitar pick and gentle strings]"},
            {"time": 12, "text": "Malare ninne kaanathirundhal, mizhiyile nanaveariyunna pole..."},
            {"time": 22, "text": "Manamulla nin punchiri kandhal, aayussin arikil vaanil parakkum..."},
            {"time": 32, "text": "Pachakilikal thorum meettum ezhunallathai nee vaa..."}
        ]
    },
    {
        "id": 17,
        "title": "Jimikki Kammal",
        "artist": "Vineeth Sreenivasan, Renjith Unni",
        "album": "Velipadinte Pusthakam",
        "cover_url": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3",
        "duration": 290,
        "category": "Malayalam",
        "audio_description": "A highly energetic, viral Malayalam celebration track. It combines local Kerala percussion, catchy hooks about ear ornaments (Jimikki), and dance beats.",
        "lyrics": [
            {"time": 0, "text": "[Kerala Chenda drum beats and folk chant]"},
            {"time": 10, "text": "Entammede jimikki kammal, entappan kondu poyi..."},
            {"time": 20, "text": "Entappante brandi kuppi, entamma kudi chu theerthu..."},
            {"time": 30, "text": "Jimikki kammal, hey jimikki kammal..."}
        ]
    },
    {
        "id": 18,
        "title": "Chol Hama",
        "artist": "Alif",
        "album": "Laila Majnu",
        "cover_url": "https://images.unsplash.com/photo-1484876065684-b683cf17d276?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3",
        "duration": 340,
        "category": "Kashmiri",
        "audio_description": "A deeply spiritual Kashmiri folk-rock composition from Laila Majnu. It translates as 'Let's go home, my companion,' describing the journey of the soul returning to its origins, featuring Kashmiri chants and string work.",
        "lyrics": [
            {"time": 0, "text": "[Acoustic rabab string picker intro]"},
            {"time": 12, "text": "Chol hama roshhe, chol hama roshhe, roshhe roshhe..."},
            {"time": 22, "text": "Yaar pyaran booznam shurru, kalle maana roshhe..."},
            {"time": 32, "text": "Harmukh bartal karsa pooja, chol hama roshhe..."}
        ]
    },
    {
        "id": 19,
        "title": "Harmukh Bartal",
        "artist": "Folk Art",
        "album": "Kashmiri Devotional",
        "cover_url": "https://images.unsplash.com/photo-1484876065684-b683cf17d276?w=500&auto=format&fit=crop&q=60",
        "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-9.mp3",
        "duration": 320,
        "category": "Kashmiri",
        "audio_description": "A classic devotional Kashmiri folk song dedicated to Lord Shiva residing on the sacred mountain of Harmukh. It utilizes traditional Kashmiri instruments like the Santoor and Rabab.",
        "lyrics": [
            {"time": 0, "text": "[Melancholic Kashmiri Santoor Intro]"},
            {"time": 12, "text": "Harmukh bartal karsa pooja, shiva chane charnan peth..."},
            {"time": 24, "text": "Karse prathna gauri naathas, om namah shivaya..."},
            {"time": 36, "text": "Yee chhu maali swarg-lok, shiva chane charnan peth..."}
        ]
    }
]

# Load database if it exists
def load_db():
    global DB, SONGS
    if os.path.exists(DATABASE_FILE):
        try:
            with open(DATABASE_FILE, "r") as f:
                DB = json.load(f)
        except Exception:
            DB = {"playlists": [], "liked_songs": [], "custom_songs": []}
    else:
        DB = {
            "playlists": [
                {
                    "id": "all-songs",
                    "name": "All India Hits",
                    "description": "Every single iconic track across Telugu, Hindi, Marathi, Bengali, Tamil, Malayalam, and Kashmiri in one massive playlist.",
                    "song_ids": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
                },
                {
                    "id": "discover-weekly",
                    "name": "Discover Weekly",
                    "description": "Your weekly mixtape of fresh vibes and chill beats.",
                    "song_ids": [1, 2, 3, 4, 5, 6]
                },
                {
                    "id": "coding-focus",
                    "name": "Coding Focus",
                    "description": "Clean instrumentals to keep you in the zone.",
                    "song_ids": [7, 8, 9, 10, 11, 12]
                }
            ],
            "liked_songs": [],
            "custom_songs": []
        }
        save_db()
    
    # Append loaded custom uploaded songs to dynamic list
    if "custom_songs" in DB:
        for cs in DB["custom_songs"]:
            # Ensure no double appends on reload
            if not any(s["id"] == cs["id"] for s in SONGS):
                SONGS.append(cs)

def save_db():
    with open(DATABASE_FILE, "w") as f:
        json.dump(DB, f, indent=2)

# Load data on start
load_db()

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

# File Upload Endpoint
@app.post("/api/upload")
async def upload_song(
    title: str = Form(...),
    artist: str = Form(...),
    album: str = Form(...),
    category: str = Form(...),
    audio_description: str = Form(""),
    lyrics_text: str = Form(""),
    audio: UploadFile = File(...),
    cover: UploadFile = File(...)
):
    timestamp_prefix = int(time.time())
    audio_filename = f"{timestamp_prefix}_{audio.filename}"
    cover_filename = f"{timestamp_prefix}_{cover.filename}"
    
    audio_path = os.path.join(AUDIO_DIR, audio_filename)
    cover_path = os.path.join(COVERS_DIR, cover_filename)
    
    try:
        with open(audio_path, "wb") as buffer:
            shutil.copyfileobj(audio.file, buffer)
            
        with open(cover_path, "wb") as buffer:
            shutil.copyfileobj(cover.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded files: {str(e)}")
        
    # Parse lyrics_text input
    parsed_lyrics = []
    if not lyrics_text.strip():
        parsed_lyrics = [{"time": 0, "text": "[Instrumental Track]", "translation": "[Instrumental Track]"}]
    else:
        for i, line in enumerate(lyrics_text.split("\n")):
            line = line.strip()
            if not line:
                continue
            
            parts = line.split(":", 1)
            if len(parts) == 2 and parts[0].isdigit():
                t = int(parts[0])
                content = parts[1]
            else:
                t = i * 10
                content = line
            
            if "|" in content:
                c_parts = content.split("|", 1)
                orig = c_parts[0].strip()
                trans = c_parts[1].strip()
            else:
                orig = content
                trans = content
                
            parsed_lyrics.append({"time": t, "text": orig, "translation": trans})
            
    # Calculate a unique ID (based on existing ids)
    new_id = max(s["id"] for s in SONGS) + 1 if SONGS else 1
    
    new_song = {
        "id": new_id,
        "title": title,
        "artist": artist,
        "album": album,
        "cover_url": f"http://127.0.0.1:8000/static/covers/{cover_filename}",
        "audio_url": f"http://127.0.0.1:8000/static/audio/{audio_filename}",
        "duration": 300,  # Fallback duration (will be read on-the-fly by client HTML5 audio)
        "category": category,
        "audio_description": audio_description or f"A custom uploaded song titled '{title}' by '{artist}'.",
        "lyrics": parsed_lyrics
    }
    
    # Store to dynamic list
    SONGS.append(new_song)
    
    # Persist in DB json
    if "custom_songs" not in DB:
        DB["custom_songs"] = []
    DB["custom_songs"].append(new_song)
    save_db()
    
    return new_song

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
