import os
import re
import time
import random
import asyncio
import threading

from flask import Flask, redirect, render_template_string
from pyrogram import Client as PyroClient
from motor.motor_asyncio import AsyncIOMotorClient
from youtubesearchpython import VideosSearch

# ==================== HARDCODED CONFIG ====================
BOT_USERNAME = "VIP_SONG_TEST_BOT"

API_ID = 30739551
API_HASH = "275fc5794aa002123b405b27aa74afbe"
STRING_SESSION = "AQHVDF8AfPQNJUAkDxSiklf6xitekWdQMYikUbmwnzOx4DozD3i9vdfPQfFeh9Rufdfc5TxwmOPNLMB0zOGZGyXjm49e9WoZSXsSKYk474ICR92dSs6CbaNSaUgGpGqSL3xYF81IBTe2jlSuxje4bftyNb2Ag92gmbWlk8X6lmZs1_x2fqmfA8KR0RNwjNjBD93tGelAdSzN9PsEhw9IlhJ54tA7zI8EZ4-r7a8JHG6NxHGy_dcVsBGy6tVkRs_ouB1cCjj7-ErFZ4LpKrJf5k2OzaQZJectQ2wVpFImziLQlWU_vxsKGSbaB3TSngK_2MmZeF2WmURfResZhuJwkDURQvEfzQAAAAHWrqbwAA"

MONGODB_URI = "mongodb+srv://nikilsaxena843_db_user:3gF2wyT4IjsFt0cY@vipbot.puv6gfk.mongodb.net/?appName=vipbot"
DB_NAME = "VIP_SONG_LINK"
COLLECTION_NAME = "sent_links"

REPLY_TIMEOUT = 1800
RESULTS_PER_QUERY = 20
PANEL_PORT = 8080

# ⬇️ NAYA: Duration filter (seconds mein)
MIN_DURATION_SEC = 60       # 1 minute se chhota skip
MAX_DURATION_SEC = 900      # 15 minute se bada skip

# ==================== SEARCH QUERIES ====================
SEARCH_QUERIES = [
    # ================= HINDI / BOLLYWOOD =================
    "hindi song", "bollywood song", "hindi hit song", "bollywood hit song",
    "hindi romantic song", "hindi sad song", "hindi party song",
    "hindi old song", "old hindi song", "90s hindi song", "80s hindi song",
    "70s hindi song", "60s hindi song", "hindi melody song", "hindi love song",
    "hindi new song 2024", "hindi new song 2025", "hindi new song 2026",
    "bollywood romantic song", "bollywood sad song", "bollywood dance song",
    "bollywood item song", "bollywood classic song", "bollywood evergreen song",
    "bollywood mashup", "bollywood remix", "bollywood lofi",
    "hindi lofi song", "hindi chill song", "hindi workout song",
    "hindi 90s hit song", "hindi 80s hit song", "hindi 70s hit song",
    "hindi sad love song", "hindi romantic hits 2024",
    "hindi romantic hits 2025", "bollywood top 10 song",
    "bollywood top 20 song", "bollywood chartbuster",
    "hindi trending song", "hindi viral song", "hindi reels song",
    "instagram trending hindi song", "youtube trending hindi song",
    "hindi superhit song", "hindi blockbuster song", "hindi popular song",
    "hindi famous song", "hindi best song", "hindi top song",
    "hindi new release song", "hindi latest song", "hindi fresh song",
    "hindi melody hits", "hindi soft song", "hindi slow song",
    "hindi fast song", "hindi upbeat song", "hindi energetic song",
    "hindi motivational song", "hindi gym song", "hindi running song",
    "hindi travel song", "hindi night song", "hindi morning song",
    "hindi monsoon song", "hindi rain song", "hindi winter song",
    "hindi summer song", "hindi valentine song", "hindi birthday song",
    "hindi anniversary song", "hindi proposal song", "hindi crush song",
    "hindi first love song", "hindi true love song", "hindi forever song",
    "hindi breakup sad song", "hindi heartbreak sad song",
    "hindi emotional sad song", "hindi crying song", "hindi alone song",
    "hindi loneliness song", "hindi missing you song", "hindi yaad song",
    "hindi dard song", "hindi tanha song", "hindi judaai song",
    "hindi bewafa song", "hindi dhoka song", "hindi pyar song",
    "hindi ishq song", "hindi mohabbat song", "hindi romance song",
    # ================= PUNJABI =================
    "punjabi song", "punjabi hit song", "punjabi romantic song",
    "punjabi sad song", "punjabi new song", "punjabi old song",
    "punjabi party song", "punjabi bhangra song", "punjabi folk song",
    "punjabi lofi song", "punjabi mashup", "punjabi remix",
    "punjabi trending song", "punjabi viral song", "punjabi top song",
    "punjabi superhit song", "punjabi blockbuster song",
    "punjabi dance song", "punjabi wedding song", "punjabi sangeet song",
    "punjabi breakup song", "punjabi heartbreak song",
    "diljit dosanjh song", "diljit dosanjh new song",
    "diljit dosanjh romantic song", "diljit dosanjh sad song",
    "sidhu moose wala song", "sidhu moose wala new song",
    "sidhu moose wala old song", "sidhu moose wala hit song",
    "karan aujla song", "karan aujla new song", "karan aujla sad song",
    "ap dhillon song", "ap dhillon new song", "ap dhillon romantic song",
    "guru randhawa song", "guru randhawa new song",
    "ammy virk song", "ammy virk new song",
    "b praak song", "b praak sad song", "b praak romantic song",
    "jassie gill song", "jassie gill new song",
    "harrdy sandhu song", "harrdy sandhu new song",
    "parmish verma song", "parmish verma new song",
    "amrit maan song", "amrit maan new song",
    "g sidhu song", "g sidhu new song",
    "shubh song", "shubh new song",
    "cheema y song", "cheema y new song",
    "gur sidhu song", "gur sidhu new song",
    "badshah song", "badshah punjabi song",
    "yo yo honey singh song", "honey singh punjabi song",
    "raftaar song", "raftaar punjabi song",
    "divine song", "divine rap song",
    "emiway bantai song", "mc stan song",
    "jordan sandhu song", "jordan sandhu new song",
    "prem dhillon song", "prem dhillon new song",
    "nimrat khaira song", "nimrat khaira new song",
    "sunanda sharma song", "sunanda sharma new song",
    "afsana khan song", "afsana khan new song",
    "jenny johal song", "jenny johal new song",
    "mankirt aulakh song", "mankirt aulakh new song",
    "babbu maan song", "babbu maan old song",
    "gurdas maan song", "gurdas maan old song",
    "hans raj hans song", "hans raj hans old song",
    "surjit bindrakhia song", "surjit bindrakhia old song",
    "kulwinder billa song", "kulwinder billa old song",
    "amrinder gill song", "amrinder gill old song",
    # ================= BHOJPURI =================
    "bhojpuri song", "bhojpuri hit song", "bhojpuri new song",
    "bhojpuri dance song", "bhojpuri romantic song", "bhojpuri sad song",
    "khesari lal song", "khesari lal new song",
    "pawan singh song", "pawan singh new song",
    "nirahua song", "nirahua new song",
    "bhojpuri gana", "bhojpuri video song", "bhojpuri item song",
    "bhojpuri folk song", "bhojpuri birha", "bhojpuri kajri",
    "bhojpuri trending song", "bhojpuri viral song",
    "bhojpuri superhit song", "bhojpuri blockbuster song",
    "bhojpuri wedding song", "bhojpuri party song",
    "bhojpuri romantic hit song", "bhojpuri sad hit song",
    "dinesh lal yadav nirahua song", "khesari lal yadav hit song",
    "pawan singh hit song", "bhojpuri dj song",
    "bhojpuri remix song", "bhojpuri mashup",
    # ================= GULZAAR CHHANIWALA =================
    "Sharaab Darling", "Gulzaar Chhaniwala song",
    "Gulzaar Chhaniwala new song", "Gulzaar Chhaniwala hit song",
    "Gulzaar Chhaniwala Sharaab Darling",
    "Gulzaar Chhaniwala High Flow",
    "Gulzaar Chhaniwala Daur",
    "Gulzaar Chhaniwala Kala Maal",
    "Gulzaar Chhaniwala Goli Chal Javegi",
    "Gulzaar Chhaniwala Shishe Ki Umar",
    "Gulzaar Chhaniwala Radhey Shyam Radhey",
    "Gulzaar Chhaniwala Omveer Kehuawala",
    "Gulzaar Chhaniwala all song",
    "Gulzaar Chhaniwala mashup",
    "Omveer Kehuawala song",
    "PS Polist song", "PS Polist",
    "Kala Maal song", "Goli Chal Javegi song",
    "Shishe Ki Umar song", "High Flow song", "Daur song",
    "Sharaab Darling song",
    # ================= SINGER SPECIFIC (HINDI) =================
    "arijit singh song", "arijit singh new song",
    "arijit singh sad song", "arijit singh romantic song",
    "atif aslam song", "atif aslam new song",
    "atif aslam romantic song", "atif aslam sad song",
    "sonu nigam song", "sonu nigam sad song", "sonu nigam old song",
    "kishore kumar song", "kishore kumar hit song",
    "kishore kumar romantic song", "kishore kumar old song",
    "lata mangeshkar song", "lata mangeshkar hit song",
    "lata mangeshkar old song", "lata mangeshkar bhajan",
    "udit narayan song", "udit narayan hit song", "udit narayan old song",
    "shreya ghoshal song", "shreya ghoshal romantic song",
    "shreya ghoshal new song",
    "neha kakkar song", "neha kakkar new song",
    "neha kakkar romantic song", "neha kakkar party song",
    "alka yagnik song", "alka yagnik hit song", "alka yagnik old song",
    "kumar sanu song", "kumar sanu hit song", "kumar sanu old song",
    "asha bhosle song", "asha bhosle hit song", "asha bhosle old song",
    "mohammed rafi song", "mohammed rafi hit song", "mohammed rafi old song",
    "mukesh song", "mukesh old song", "mukesh hit song",
    "jagjit singh ghazal", "jagjit singh song",
    "armaan malik song", "armaan malik new song",
    "armaan malik romantic song",
    "jubin nautiyal song", "jubin nautiyal new song",
    "jubin nautiyal romantic song",
    "darshan raval song", "darshan raval new song",
    "sachet parampara song", "sachet parampara new song",
    "shreya ghoshal romantic song",
    "sonu nigam sad song",
    "kishore kumar romantic song",
    "arijit singh sad song",
    "arijit singh romantic song",
    "jubin nautiyal romantic song",
    "kumar sanu hit song", "udit narayan hit song",
    "alka yagnik hit song", "asha bhosle hit song",
    "lata mangeshkar hit song", "mohammed rafi hit song",
    "kishore kumar hit song",
    "sonu nigam romantic song", "sonu nigam bhajan",
    "shreya ghoshal sad song", "shreya ghoshal bhajan",
    "neha kakkar sad song", "neha kakkar romantic song",
    "jubin nautiyal sad song", "jubin nautiyal bhajan",
    "darshan raval romantic song", "darshan raval sad song",
    "armaan malik sad song", "armaan malik punjabi song",
    "sachet tandon song", "parampara thakur song",
    "b praak hindi song", "b praak bollywood song",
    "palak muchhal song", "palak muchhal romantic song",
    "tulsi kumar song", "tulsi kumar bhajan",
    "shreya ghoshal bengali song", "shreya ghoshal tamil song",
    # ================= NEW / RECENT ARTISTS (HINDI) =================
    "anuv jain song", "anuv jain new song",
    "prateek kuhad song", "prateek kuhad new song",
    "ritviz song", "ritviz new song",
    "nucleya song", "nucleya new song",
    "divine hindi song", "divine new song",
    "emiway bantai hindi song", "emiway bantai new song",
    "mc stan hindi song", "mc stan new song",
    "raftaar hindi song", "raftaar new song",
    "badshah hindi song", "badshah new song",
    "yo yo honey singh hindi song", "honey singh new song",
    "king song", "king new song",
    "krsna song", "krsna new song",
    "ikky song", "ikky new song",
    "prabh deep song", "prabh deep new song",
    "seedhe maut song", "seedhe maut new song",
    "smoke song", "smoke new song",
    "calm song", "calm new song",
    "encore song", "encore new song",
    "ab 17 song", "ab 17 new song",
    "dino james song", "dino james new song",
    "gully gang song", "gully gang new song",
    "gully boy song", "gully boy new song",
    # ================= MOOD BASED =================
    "breakup song", "love song hindi", "dance song hindi",
    "emotional song hindi", "friendship song hindi",
    "sad song hindi", "evergreen hindi song", "romantic hits",
    "heartbreak song hindi", "motivational song hindi",
    "study song hindi", "sleep song hindi", "chill hindi song",
    "relaxing hindi song", "travel song hindi", "road trip song hindi",
    "party song hindi", "wedding song hindi", "sangeet song hindi",
    "hindi breakup sad song", "hindi sad love song",
    "hindi emotional song", "hindi heartbreak song",
    "hindi friendship song", "hindi motivational song",
    "hindi study song", "hindi sleep song", "hindi chill song",
    "hindi relaxing song", "hindi travel song", "hindi road trip song",
    "hindi party song", "hindi wedding song", "hindi sangeet song",
    "hindi happy song", "hindi fun song", "hindi enjoy song",
    "hindi masti song", "hindi dhamaka song", "hindi full power song",
    "hindi gym song", "hindi workout song", "hindi running song",
    "hindi yoga song", "hindi meditation song", "hindi spa song",
    "hindi calm song", "hindi peaceful song", "hindi soft song",
    "hindi slow song", "hindi lofi song", "hindi chill song",
    "hindi night song", "hindi morning song", "hindi evening song",
    "hindi monsoon song", "hindi rain song", "hindi winter song",
    "hindi summer song", "hindi spring song", "hindi autumn song",
    "hindi valentine song", "hindi birthday song",
    "hindi anniversary song", "hindi proposal song",
    "hindi crush song", "hindi first love song",
    "hindi true love song", "hindi forever song",
    "hindi breakup sad song", "hindi heartbreak sad song",
    "hindi emotional sad song", "hindi crying song",
    "hindi alone song", "hindi loneliness song",
    "hindi missing you song", "hindi yaad song",
    "hindi dard song", "hindi tanha song", "hindi judaai song",
    "hindi bewafa song", "hindi dhoka song", "hindi pyar song",
    "hindi ishq song", "hindi mohabbat song", "hindi romance song",
    # ================= REGIONAL =================
    "haryanvi song", "rajasthani song", "marathi song",
    "tamil song", "telugu song", "kannada song", "malayalam song",
    "assamese song", "bengali song", "gujarati song",
    "odia song", "urdu song", "nepali song",
    "haryanvi new song", "marathi romantic song", "tamil hit song",
    "telugu hit song", "bengali romantic song", "gujarati garba song",
    "rajasthani folk song", "assamese bihu song", "odia bhajan",
    "kannada romantic song", "malayalam melody song",
    "haryanvi hit song", "haryanvi new song 2024",
    "haryanvi new song 2025", "haryanvi dance song",
    "haryanvi romantic song", "haryanvi sad song",
    "rajasthani hit song", "rajasthani new song",
    "rajasthani dance song", "rajasthani romantic song",
    "marathi hit song", "marathi new song",
    "marathi dance song", "marathi sad song",
    "tamil new song", "tamil dance song", "tamil romantic song",
    "tamil sad song", "tamil melody song",
    "telugu new song", "telugu dance song", "telugu romantic song",
    "telugu sad song", "telugu melody song",
    "kannada new song", "kannada dance song", "kannada sad song",
    "malayalam new song", "malayalam dance song", "malayalam sad song",
    "assamese new song", "assamese dance song", "assamese sad song",
    "bengali new song", "bengali dance song", "bengali sad song",
    "gujarati new song", "gujarati dance song", "gujarati sad song",
    "odia new song", "odia dance song", "odia sad song",
    "urdu new song", "urdu ghazal", "urdu sad song",
    "nepali new song", "nepali dance song", "nepali sad song",
    "bengali kirtan", "bengali bhajan", "tamil devotional song",
    "telugu devotional song", "kannada devotional song",
    "malayalam devotional song", "gujarati bhajan",
    "marathi bhajan", "haryanvi bhajan", "rajasthani bhajan",
    # ================= DEVOTIONAL / BHAJAN =================
    "indian classical song", "sufi song", "qawwali song",
    "bhajan song", "devotional song hindi", "hanuman bhajan",
    "shiv bhajan", "krishna bhajan", "gurbani shabad",
    "durga bhajan", "ganesh bhajan", "lakshmi bhajan",
    "sai baba bhajan", "radha krishna bhajan", "ram bhajan",
    "shirdi sai bhajan", "mata bhajan", "navratri bhajan",
    "krishan bhajan", "Krishna Radha song", "Navratri song",
    "Ram song", "Radha Krishna sad song", "Radha Krishna song",
    "radha krishna romantic song", "krishna flute bhajan",
    "hanuman chalisa", "shiv tandav", "durga aarti",
    "ganesh aarti", "lakshmi aarti", "sai aarti",
    "om namah shivaya", "hare krishna kirtan",
    "radhe radhe song", "ram siya ram song",
    "hanuman bhajan new", "hanuman bhajan old",
    "shiv bhajan new", "shiv bhajan old",
    "krishna bhajan new", "krishna bhajan old",
    "durga bhajan new", "durga bhajan old",
    "ganesh bhajan new", "ganesh bhajan old",
    "lakshmi bhajan new", "lakshmi bhajan old",
    "sai baba bhajan new", "sai baba bhajan old",
    "radha krishna bhajan new", "radha krishna bhajan old",
    "ram bhajan new", "ram bhajan old",
    "shirdi sai bhajan new", "shirdi sai bhajan old",
    "mata bhajan new", "mata bhajan old",
    "navratri bhajan new", "navratri bhajan old",
    "hanuman chalisa new", "hanuman chalisa old",
    "shiv tandav new", "shiv tandav old",
    "durga aarti new", "durga aarti old",
    "ganesh aarti new", "ganesh aarti old",
    "lakshmi aarti new", "lakshmi aarti old",
    "sai aarti new", "sai aarti old",
    "om namah shivaya new", "om namah shivaya old",
    "hare krishna kirtan new", "hare krishna kirtan old",
    "radhe radhe song new", "radhe radhe song old",
    "ram siya ram song new", "ram siya ram song old",
    "hanuman ji ki aarti", "shiv ji ki aarti",
    "krishna ji ki aarti", "durga ji ki aarti",
    "ganesh ji ki aarti", "lakshmi ji ki aarti",
    "sai ji ki aarti", "mata ji ki aarti",
    "om jai jagdish hare", "om jai laxmi mata",
    "om jai shiv omkara", "om jai jagdish hare aarti",
    "sunder kand", "bajrang baan", "hanuman ashtak",
    "shiv chalisa", "durga chalisa", "ganesh chalisa",
    "lakshmi chalisa", "sai chalisa", "ram chalisa",
    "krishna chalisa", "mata chalisa",
    # ================= INDIE / POP / RAP =================
    "indian pop song", "indie hindi song", "hindi indie music",
    "hindi remix song", "hindi dj song",
    "90s bollywood song", "2000s hindi song", "2010s hindi song",
    "hindi cover song", "hindi unplugged song", "acoustic hindi song",
    "hindi rap song", "indian rap song", "desi hip hop",
    "hindi instrumental", "sitar instrumental", "flute instrumental",
    "tabla instrumental", "santoor instrumental",
    "indian pop new song", "indian pop hit song",
    "indie hindi new song", "indie hindi hit song",
    "hindi indie music new", "hindi indie music hit",
    "hindi remix new", "hindi remix hit",
    "hindi dj new", "hindi dj hit",
    "hindi cover new", "hindi cover hit",
    "hindi unplugged new", "hindi unplugged hit",
    "acoustic hindi new", "acoustic hindi hit",
    "hindi rap new", "hindi rap hit",
    "indian rap new", "indian rap hit",
    "desi hip hop new", "desi hip hop hit",
    "hindi instrumental new", "hindi instrumental hit",
    "sitar instrumental new", "sitar instrumental hit",
    "flute instrumental new", "flute instrumental hit",
    "tabla instrumental new", "tabla instrumental hit",
    "santoor instrumental new", "santoor instrumental hit",
    # ================= INTERNATIONAL =================
    "english pop song", "english romantic song", "english sad song",
    "english party song", "english old song", "english new song 2025",
    "ed sheeran song", "justin bieber song", "taylor swift song",
    "weeknd song", "drake song", "billie eilish song",
    "korean song", "kpop song", "bts song", "blackpink song",
    "spanish song", "arabic song", "turkish song",
    "english pop new song", "english pop hit song",
    "english romantic new song", "english romantic hit song",
    "english sad new song", "english sad hit song",
    "english party new song", "english party hit song",
    "english old new song", "english old hit song",
    "ed sheeran new song", "ed sheeran hit song",
    "justin bieber new song", "justin bieber hit song",
    "taylor swift new song", "taylor swift hit song",
    "weeknd new song", "weeknd hit song",
    "drake new song", "drake hit song",
    "billie eilish new song", "billie eilish hit song",
    "korean new song", "korean hit song",
    "kpop new song", "kpop hit song",
    "bts new song", "bts hit song",
    "blackpink new song", "blackpink hit song",
    "spanish new song", "spanish hit song",
    "arabic new song", "arabic hit song",
    "turkish new song", "turkish hit song",
]

# ==================== GLOBALS ====================
app = Flask(__name__)
pyro_app = None
mongo_client = None
sent_col = None
loop_task = None
loop_running = False
current_status = "OFF"
current_song = "-"
total_sent = 0
bot_loop = None

# ==================== HELPERS ====================
def extract_video_id(url):
    m = re.search(r"(?:v=|youtu\.be/|/embed/|/shorts/)([0-9A-Za-z_-]{11})", url)
    return m.group(1) if m else None

def parse_duration(duration_str):
    """YouTube duration string (e.g. '3:45', '1:02:33') ko seconds mein convert kare."""
    if not duration_str:
        return None
    try:
        parts = duration_str.split(":")
        parts = [int(p) for p in parts]
        if len(parts) == 2:      # MM:SS
            return parts[0] * 60 + parts[1]
        elif len(parts) == 3:    # HH:MM:SS
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
        else:
            return None
    except Exception:
        return None

async def db_check_and_insert(video_id, link, title, query):
    if sent_col is None:
        return False
    exists = await sent_col.find_one({"video_id": video_id})
    if exists:
        return True
    await sent_col.insert_one({
        "video_id": video_id,
        "link": link,
        "title": title,
        "query": query,
        "sent_at": time.time(),
        "status": "sent",
    })
    return False

def search_random_song():
    """
    Random query pick karke uske results mein se aisa video dhundo jiska
    duration 1 min se zyada aur 15 min se kam ho.
    """
    for attempt in range(10):
        q = random.choice(SEARCH_QUERIES)
        try:
            vs = VideosSearch(q, limit=RESULTS_PER_QUERY)
            res = vs.result().get("result", [])
            if not res:
                continue

            # Duration filter lagao
            filtered = []
            for v in res:
                dur_str = v.get("duration")
                dur_sec = parse_duration(dur_str)
                if dur_sec is None:
                    continue
                if MIN_DURATION_SEC <= dur_sec <= MAX_DURATION_SEC:
                    filtered.append(v)

            if not filtered:
                print(f"[FILTER] Query '{q}' -> koi valid duration video nahi mila, retry...")
                continue

            v = random.choice(filtered)
            vid = v.get("id")
            if not vid:
                continue
            link = f"https://youtu.be/{vid}"
            title = v.get("title", "")
            dur_str = v.get("duration", "?")
            print(f"[PICK] {vid} | {dur_str} | {title[:50]}")
            return q, link, vid, title
        except Exception as e:
            print("Search error:", e)
            continue
    return None, None, None, None

async def wait_for_bot_reply(expected_video_id, timeout=REPLY_TIMEOUT):
    start = time.time()
    last_activity = time.time()
    last_seen_text = None

    await asyncio.sleep(3)

    while time.time() - last_activity < timeout:
        try:
            msgs = []
            async for msg in pyro_app.get_chat_history(BOT_USERNAME, limit=3):
                if msg.text:
                    msgs.append(msg)

            if msgs:
                latest = msgs[0]
                txt = latest.text.lower()

                if latest.text != last_seen_text:
                    print(f"[BOT] {latest.text[:120]}")
                    last_seen_text = latest.text
                    last_activity = time.time()

                if "success" in txt:
                    if expected_video_id and expected_video_id.lower() in txt:
                        print(f"[REPLY] SUCCESS for {expected_video_id}")
                        return True
                    else:
                        print(f"[IGNORE] Success but different ID")

                if "already uploaded" in txt:
                    if expected_video_id and expected_video_id.lower() in txt:
                        print(f"[REPLY] ALREADY UPLOADED for {expected_video_id}")
                        return True
                    else:
                        print(f"[IGNORE] Already uploaded but different ID")

                if "error occurred" in txt:
                    if expected_video_id and expected_video_id.lower() in txt:
                        print(f"[REPLY] ERROR for {expected_video_id}")
                        return False
                    else:
                        print(f"[IGNORE] Error but different ID")

                if "invalid youtube link" in txt:
                    print(f"[REPLY] INVALID LINK")
                    return False

        except Exception as e:
            print("Reply check error:", e)

        await asyncio.sleep(3)

    print(f"[REPLY] Timeout for {expected_video_id}!")
    return False

async def send_to_bot(link):
    try:
        await pyro_app.send_message(BOT_USERNAME, link)
        return True
    except Exception as e:
        print("Send error:", e)
        return False

async def searcher_loop():
    global loop_running, current_status, current_song, total_sent
    while loop_running:
        try:
            current_status = "SEARCHING..."
            q, link, vid, title = await asyncio.to_thread(search_random_song)
            if not link:
                await asyncio.sleep(5)
                continue

            dup = await db_check_and_insert(vid, link, title, q)
            if dup:
                print(f"[SKIP] Already sent: {vid}")
                continue

            current_song = f"{title} ({vid})"
            current_status = f"SENDING {vid} TO BOT..."
            ok = await send_to_bot(link)
            if not ok:
                await asyncio.sleep(5)
                continue

            current_status = f"WAITING FOR {vid}..."
            result = await wait_for_bot_reply(vid)
            if result:
                total_sent += 1
                current_status = f"SUCCESS {vid} - NEXT SONG"
            else:
                current_status = f"TIMEOUT/ERROR {vid} - NEXT SONG"
            current_song = "-"
            await asyncio.sleep(3)

        except Exception as e:
            print("Loop error:", e)
            current_status = f"ERROR: {e}"
            await asyncio.sleep(5)

    current_status = "OFF"
    current_song = "-"

# ==================== WEB PANEL ====================
PANEL_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>VIP Song Sender Panel</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial; background: #111; color: #eee; text-align: center; padding: 30px; }
        h1 { color: #00e0a0; }
        .box { background: #1c1c1c; padding: 20px; border-radius: 12px; max-width: 500px; margin: 0 auto; }
        .btn { padding: 15px 40px; margin: 10px; border: none; border-radius: 8px; font-size: 18px; cursor: pointer; color: white; }
        .on { background: #00b36b; }
        .off { background: #d93025; }
        .status { margin-top: 20px; font-size: 16px; }
        .status b { color: #00e0a0; }
        .info { margin-top: 10px; font-size: 14px; color: #aaa; }
    </style>
</head>
<body>
    <div class="box">
        <h1>🎵 VIP Song Sender</h1>
        <div class="status">
            Status: <b>{{ status }}</b><br>
            Current: {{ current_song }}<br>
            Total Sent: {{ total_sent }}
        </div>
        <br>
        <form action="/start" method="get" style="display:inline">
            <button class="btn on" type="submit">ON</button>
        </form>
        <form action="/stop" method="get" style="display:inline">
            <button class="btn off" type="submit">OFF</button>
        </form>
        <div class="info">Auto-refresh every 3s</div>
    </div>
    <script>setTimeout(()=>location.reload(), 3000);</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(
        PANEL_HTML,
        status=current_status,
        current_song=current_song,
        total_sent=total_sent,
    )

@app.route("/start")
def start_loop():
    global loop_task, loop_running
    if not loop_running:
        loop_running = True
        loop_task = asyncio.run_coroutine_threadsafe(searcher_loop(), bot_loop)
    return redirect("/")

@app.route("/stop")
def stop_loop():
    global loop_running
    loop_running = False
    return redirect("/")

def run_panel():
    app.run(host="0.0.0.0", port=PANEL_PORT, debug=False, use_reloader=False)

# ==================== MAIN ====================
async def main():
    global pyro_app, mongo_client, sent_col, bot_loop

    print("Connecting MongoDB...")
    mongo_client = AsyncIOMotorClient(MONGODB_URI, serverSelectionTimeoutMS=20000)
    await mongo_client.admin.command("ping")
    db = mongo_client[DB_NAME]
    sent_col = db[COLLECTION_NAME]
    await sent_col.create_index("video_id", unique=True)
    print(f"MongoDB connected: {DB_NAME}.{COLLECTION_NAME}")

    print("Connecting Pyrogram...")
    pyro_app = PyroClient(
        "vip_sender",
        api_id=API_ID,
        api_hash=API_HASH,
        session_string=STRING_SESSION,
        in_memory=True,
    )
    await pyro_app.start()
    me = await pyro_app.get_me()
    print(f"Pyrogram connected as: {me.first_name} (@{me.username})")

    bot_loop = asyncio.get_event_loop()
    threading.Thread(target=run_panel, daemon=True).start()
    print(f"Web panel running on port {PANEL_PORT}")

    print("Ready. Open web panel and press ON.")
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())