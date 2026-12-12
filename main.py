import os
import re
import time
import random
import asyncio
import threading
from datetime import datetime, timedelta, timezone

import yt_dlp
from flask import Flask, redirect, render_template_string, request
from pyrogram import Client as PyroClient
from motor.motor_asyncio import AsyncIOMotorClient

# ==================== HARDCODED CONFIG ====================
BOT_USERNAME = "VIP_SONG_TEST_BOT"

API_ID = 30739551
API_HASH = "275fc5794aa002123b405b27aa74afbe"

STRING_SESSION = "AQHVDF8AThNiNxkuMc1lHOtn7Zz2dJI30uWJJ_THljo578M5tL6dnYmlvNugyj2Vr5yODRdqxNxGSMacKGAVrUO7cPWW1GAcWrtbhSmQh2QjPt4s2c1B1hic5VJ40Puc4zc2sq_ErglSA6bJZh6kjem3wPSBCkZVukt8iD-7EdfBdLi5f3brSpz5w5M5gLudK_IPoOLNmhTEvO44tNLZYCOZuRYnbXBWlco0Soq3HfJSryAYlSrdJ-qcl5BTegzBeTczGrLzQ4Z6N2ghVYrCuiVYwLCn6rcNDLU7u0TClqn6_Q2Smwi4fNCkZbARQ5j9NR1sPPS20spNFrmxmXwMOZq9zqtI6wAAAAHWrqbwAA"

MONGODB_URI = "mongodb+srv://nikilsaxena843_db_user:3gF2wyT4IjsFt0cY@vipbot.puv6gfk.mongodb.net/?appName=vipbot"
DB_NAME = "VIP_SONG_LINK"
COLLECTION_NAME = "sent_links"
CUSTOM_QUERIES_COLLECTION = "custom_queries"
SENT_TITLES_COLLECTION = "sent_titles"

REPLY_TIMEOUT = 1800
RESULTS_PER_QUERY = 300          # yt-dlp se 300 results
PANEL_PORT = 8080

MIN_DURATION_SEC = 120
MAX_DURATION_SEC = 1200
MIN_VIEWS = 10000

NO_RESPONSE_RETRY_SEC = 5
UPLOADING_STUCK_SEC = 120
MAX_RESEND_ATTEMPTS = 5
RATE_LIMIT_CONFIRM_ATTEMPTS = 10

# ==================== NEGATIVE KEYWORDS (SKIP) ====================
NEGATIVE_PATTERNS = [
    r"\btrailer\b", r"\bteaser\b", r"\bpreview\b", r"\bpromo\b",
    r"\bpromotion\b", r"\bpromotional\b",
    r"\breaction\b", r"\breacting\b", r"\bbreakdown\b", r"\banalysis\b",
    r"\breview\b", r"\bmaths?\b", r"\bmathematics\b", r"\btutorial\b",
    r"\blecture\b", r"\bclass\b", r"\bexam\b", r"\bstudy\b",
    r"\bnews\b", r"\binterview\b", r"\bpodcast\b", r"\bgameplay\b",
    r"\bstatus\b", r"\bwhatsapp status\b", r"\binstagram reels?\b",
]

# ==================== LANGUAGE SCRIPT RANGES (SKIP) ====================
SKIP_SCRIPT_RANGES = [
    (0x0980, 0x09FF),  # Bengali
    (0x0A80, 0x0AFF),  # Gujarati
    (0x0B80, 0x0BFF),  # Tamil
    (0x0C00, 0x0C7F),  # Telugu
    (0x0C80, 0x0CFF),  # Kannada
    (0x0D00, 0x0D7F),  # Malayalam
    (0x0B00, 0x0B7F),  # Odia
]

# ==================== HARDCODED CUSTOM QUERIES ====================
HARDCODED_CUSTOM_QUERIES = [
    "High Flow Song . Omveer Kehuawala",
    "DREAM OMVEER KEHUAWALA",
    "Company Song",
    "Emiway Bantai",
    "Chand Ke Paar Chalo Soundcheck Dj Song",
    "goli chal javegi 8D",
    "दर्द भरा भजन हो तो ऐसा - दिल को लगाने वाले रुलाना नही ं हमको |",
    "yah raten yah mausam nadi ka kinara",
    "Kishore Kumar",
    "Asha Bhosle",
    "meri aulad bhi sharabi ho",
    "Arvinder Singh",
    "Pile Pile O Meri",
    "Yeh Aan Tirangaa Hai Part 2",
    "Meri Jaan Hai Radha",
    "BamBholle",
    "Teri khatir main duniya mein badnaam ho [ Official Video ] Main Sharabi | Rajeev Raja and Nizami Brothers | Dj Sheizwood | Ajay Jaswal | Apeksha Music",
    "Main Sharabi",
    "Lootere (Official Video",
    "Teri Koyal Jaisi Boli ❤️ | New Romantic Song 2026 | Heart Touching Love Song | Romantic Hindi Song",
    "FILAM - DURYODHAN | JAIVEER | NEW HARYANVI SONG 2025",
    "Latest Haryanvi Songs Haryanvi 2026 New Viral Haryanvi Dj Songs",
    "Baithungi Piya Bolero mein edm mix |💥| dj Rohit Sahaswan dj sarzan dj fs dj Lux dj ps dj dj pankaj",
    "Kua Me Doob Jaungi Dj|| Special Dancing Song|Hard Tadka Dholki Mix|Dj Gopal Raj King",
    "Teri Aakhya Ka Yo Kajal | Barat Dj Song | Dj Ikka Mauranipur Dj Sumit Jhansi 🔥",
    "Lele Ram Ram Dj Remix Hard Bass | Mc Square | Full Vibration Songs 2022 | New Haryanvi Song Haryanvi",
    "Thekedara Ka Byah | Masoom Sharma | Shivani Yadav | New Haryanvi Songs Haryanavi 2023",
    "Karke Haar Singaar | Vampire | Refix Haryanvi Ragni Beat 2025",
    "Na Chede Nadaan Sapere | Vampire | Refix Haryanvi Ragni Beat 2025",
    "Perfume Chunni Me - Milan Thakur | Manisha Meena | Komal | Harjeet | New Haryanvi",
    "CHOTI ADVANCE – Full Song Out Now | Raj Mawar New Song 2026",
    "Tere chehre me woh jadu hai",
    "Salaam e Ishq Meri Jaan - HD | Amitabh Bachchan, Lata Mangeshkar | Kishore Kumar",
]

# ==================== SEARCH QUERIES (DEFAULT) ====================
SEARCH_QUERIES = [
    # ========== BHOJPURI ==========
    "bhojpuri song", "bhojpuri hit song", "bhojpuri new song",
    "bhojpuri dance song", "bhojpuri romantic song", "bhojpuri sad song",
    "bhojpuri trending song", "bhojpuri viral song", "bhojpuri superhit song",
    "bhojpuri blockbuster song", "bhojpuri party song",
    "bhojpuri romantic hit song", "bhojpuri sad hit song",
    "bhojpuri dj song", "bhojpuri remix song", "bhojpuri mashup",
    "khesari lal song", "khesari lal new song", "khesari lal hit song",
    "khesari lal yadav song", "khesari lal yadav hit song",
    "pawan singh song", "pawan singh new song", "pawan singh hit song",
    "nirahua song", "nirahua new song", "dinesh lal yadav nirahua song",
    "bhojpuri gana", "bhojpuri video song", "bhojpuri item song",
    "bhojpuri folk song", "bhojpuri birha", "bhojpuri kajri",

    # ========== HARYANVI ==========
    "haryanvi song", "haryanvi hit song", "haryanvi new song",
    "haryanvi dance song", "haryanvi romantic song", "haryanvi sad song",
    "haryanvi trending song", "haryanvi viral song", "haryanvi superhit song",
    "haryanvi new song 2024", "haryanvi new song 2025",
    "haryanvi dj song", "haryanvi remix", "haryanvi mashup",
    "ajay hooda song", "ajay hooda new song", "ajay hooda hit song",
    "masoom sharma song", "masoom sharma new song", "masoom sharma hit song",
    "mukesh sharma urlaniya song", "mukesh sharma urlaniya new song",
    "mukesh sharma urlaniya hit song",
    "gulzaar chhaniwala song", "gulzaar chhaniwala new song",
    "gulzaar chhaniwala hit song",
    "PS Polist song", "PS Polist", "PS Polist new song",
    "sapna chaudhary song", "sapna chaudhary haryanvi song",
    "sapna chaudhary new song", "sapna chaudhary hit song",
    "renuka panwar song", "renuka panwar haryanvi song",
    "manish sonipat aala song", "manish sonipat aala new song",
    "manish sonipat aala hit song", "manish sonipat aala haryanvi song",

    # ========== PUNJABI ==========
    "punjabi song", "punjabi hit song", "punjabi new song",
    "punjabi romantic song", "punjabi sad song", "punjabi party song",
    "punjabi bhangra song", "punjabi dance song", "punjabi trending song",
    "punjabi viral song", "punjabi superhit song", "punjabi blockbuster song",
    "punjabi lofi song", "punjabi mashup", "punjabi remix",
    "diljit dosanjh song", "diljit dosanjh new song",
    "diljit dosanjh romantic song", "diljit dosanjh sad song",
    "sidhu moose wala song", "sidhu moose wala new song",
    "sidhu moose wala old song", "sidhu moose wala hit song",
    "karan aujla song", "karan aujla new song", "karan aujla sad song",
    "ap dhillon song", "ap dhillon new song",
    "guru randhawa song", "guru randhawa new song",
    "ammy virk song", "ammy virk new song",
    "b praak song", "b praak sad song", "b praak romantic song",
    "b praak punjabi song", "b praak new song",
    "jassie gill song", "jassie gill new song",
    "harrdy sandhu song", "harrdy sandhu new song",
    "parmish verma song", "parmish verma new song",
    "shubh song", "shubh new song",
    "satinder sartaaj song", "satinder sartaaj new song",
    "satinder sartaaj hit song",
    "babbu maan song", "babbu maan old song",
    "gurdas maan song", "gurdas maan old song",
    "amrinder gill song", "amrinder gill old song",
    "daler mehndi song", "daler mehndi punjabi song",
    "daler mehndi hit song",
    "raju punjabi song", "raju punjabi new song", "raju punjabi hit song",
    "raju punjabi haryanvi song", "raju punjabi old song",

    # ========== BOLLYWOOD / HINDI ==========
    "bollywood song", "bollywood hit song", "bollywood new song",
    "bollywood romantic song", "bollywood sad song", "bollywood dance song",
    "bollywood party song", "bollywood item song", "bollywood classic song",
    "bollywood evergreen song", "bollywood mashup", "bollywood remix",
    "bollywood lofi", "bollywood top 10 song", "bollywood top 20 song",
    "bollywood chartbuster", "bollywood superhit song",
    "bollywood blockbuster song",
    "hindi song", "hindi hit song", "hindi new song",
    "hindi romantic song", "hindi sad song", "hindi party song",
    "hindi old song", "hindi melody song", "hindi love song",
    "hindi trending song", "hindi viral song", "hindi superhit song",
    "hindi new song 2024", "hindi new song 2025", "hindi new song 2026",
    "hindi lofi song", "hindi chill song", "hindi workout song",
    "hindi motivational song", "hindi gym song",

    # ========== SINGERS (HINDI) ==========
    "arijit singh song", "arijit singh new song",
    "arijit singh sad song", "arijit singh romantic song",
    "atif aslam song", "atif aslam new song",
    "atif aslam romantic song", "atif aslam sad song",
    "sonu nigam song", "sonu nigam sad song", "sonu nigam old song",
    "kishore kumar song", "kishore kumar hit song",
    "lata mangeshkar song", "lata mangeshkar hit song",
    "udit narayan song", "udit narayan hit song",
    "shreya ghoshal song", "shreya ghoshal romantic song",
    "neha kakkar song", "neha kakkar new song",
    "kumar sanu song", "kumar sanu hit song",
    "asha bhosle song", "asha bhosle hit song",
    "mohammed rafi song", "mohammed rafi hit song",
    "mukesh song", "mukesh old song",
    "jubin nautiyal song", "jubin nautiyal new song",
    "darshan raval song", "darshan raval new song",
    "armaan malik song", "armaan malik new song",
    "sachet parampara song", "sachet tandon song",
    "palak muchhal song", "tulsi kumar song",

    # ========== NAYE SINGERS ==========
    "shiva choudhary song", "shiva choudhary new song",
    "shiva choudhary hit song", "shiva choudhary haryanvi song",
    "bintu pabra song", "bintu pabra new song", "bintu pabra hit song",
    "bintu pabra haryanvi song", "bintu pabra roots song",
    "bintu pabra financer song",
    "rapperiya baalam song", "rapperiya baalam new song",
    "rapperiya baalam hit song", "rapperiya baalam rajasthani song",
    "renuka panwar song", "renuka panwar new song",
    "renuka panwar hit song", "renuka panwar haryanvi song",
    "udit narayan song", "udit narayan new song",
    "udit narayan hit song", "udit narayan romantic song",
    "dhanda nyoliwala song", "dhanda nyoliwala new song",
    "dhanda nyoliwala hit song", "dhanda nyoliwala haryanvi song",
    "dhanda nyoliwala russian bandana song",
    "kailash kher song", "kailash kher new song",
    "kailash kher hit song", "kailash kher sufi song",
    "kailash kher bhajan",
    "ruchika jangid song", "ruchika jangid new song",
    "ruchika jangid hit song", "ruchika jangid haryanvi song",
    "nusrat fateh ali khan song", "nusrat fateh ali khan qawwali",
    "nusrat fateh ali khan new song", "nusrat fateh ali khan hit song",
    "nusrat fateh ali khan sufi song", "nusrat fateh ali khan best song",
    "paradox song", "paradox new song", "paradox rap song",
    "paradox punjabi song", "paradox hit song",
    "mc square song", "mc square new song", "mc square rap song",
    "mc square haryanvi song", "mc square hit song",
    "mc square mtv hustle song",

    # ========== HONEY SINGH / BADSHAH / RAP ==========
    "yo yo honey singh song", "honey singh song", "honey singh new song",
    "honey singh punjabi song", "honey singh hindi song",
    "honey singh hit song", "honey singh old song",
    "badshah song", "badshah new song", "badshah hindi song",
    "badshah punjabi song", "badshah hit song",
    "raftaar song", "raftaar new song", "raftaar hindi song",
    "divine song", "divine rap song", "divine hindi song",
    "emiway bantai song", "emiway bantai new song",
    "mc stan song", "mc stan new song",
    "king song", "king new song",
    "krsna song", "seedhe maut song",
    "dino james song", "gully gang song",

    # ========== GANGSTER SONGS ==========
    "gangster song", "gangster song hindi", "gangster song punjabi",
    "gangster rap song", "gangster rap hindi", "gangster rap punjabi",
    "desi gangster song", "indian gangster song",
    "gangster attitude song", "gangster dialogue song",
    "gangster bgm song", "gangster rap new song",
    "sidhu moose wala gangster song", "sidhu moose wala gangster rap",
    "gulzaar chhaniwala gangster song",

    # ========== LOVE / SAD / BREAKUP ==========
    "love song", "love song hindi", "love song punjabi",
    "love song bhojpuri", "hindi love song", "punjabi love song",
    "romantic song", "romantic song hindi", "romantic song punjabi",
    "romantic hits", "romantic love song", "hindi romantic hits 2024",
    "hindi romantic hits 2025", "punjabi romantic hits",
    "hindi love song new", "punjabi love song new",
    "hindi pyar song", "hindi ishq song", "hindi mohabbat song",
    "hindi romance song", "hindi crush song", "hindi first love song",
    "hindi true love song", "hindi forever song",
    "sad song", "sad song hindi", "sad song punjabi", "sad song bhojpuri",
    "hindi sad song", "punjabi sad song", "breakup song",
    "breakup song hindi", "breakup song punjabi",
    "heartbreak song", "heartbreak song hindi", "heartbreak song punjabi",
    "hindi breakup sad song", "hindi heartbreak sad song",
    "hindi emotional sad song", "hindi crying song",
    "hindi alone song", "hindi loneliness song",
    "hindi missing you song", "hindi yaad song",
    "hindi dard song", "hindi tanha song", "hindi judaai song",
    "hindi bewafa song", "hindi dhoka song",
    "punjabi breakup song", "punjabi heartbreak song",

    # ========== BOLLYWOOD HEROES (NAYA) ==========
    "Govind song", "Govind new song", "Govind old song",
    "Govinda song", "Govinda new song", "Govinda hit song",
    "salman khan song", "salman khan new song", "salman khan old song",
    "salman khan hit song", "salman khan romantic song",
    "amitabh bachchan song", "amitabh bachchan new song",
    "amitabh bachchan old song", "amitabh bachchan hit song",
    "aamir khan song", "aamir khan new song", "aamir khan old song",
    "aamir khan hit song",
    "akshay kumar song", "akshay kumar new song", "akshay kumar old song",
    "akshay kumar hit song",
    "shah rukh khan song", "shah rukh khan new song",
    "shah rukh khan old song", "shah rukh khan hit song",
    "hrithik roshan song", "hrithik roshan new song",
    "hrithik roshan old song", "hrithik roshan hit song",
    "ajay devgn song", "ajay devgn new song", "ajay devgn old song",
    "ajay devgn hit song",
    "ranbir kapoor song", "ranbir kapoor new song", "ranbir kapoor hit song",
    "ranveer singh song", "ranveer singh new song", "ranveer singh hit song",
    "varun dhawan song", "varun dhawan new song", "varun dhawan hit song",
    "tiger shroff song", "tiger shroff new song", "tiger shroff hit song",
    "sunny deol song", "sunny deol new song", "sunny deol old song",
    "bobby deol song", "bobby deol new song", "bobby deol old song",
    "sanjay dutt song", "sanjay dutt new song", "sanjay dutt old song",
    "anil kapoor song", "anil kapoor new song", "anil kapoor old song",
    "jackie shroff song", "jackie shroff new song", "jackie shroff old song",

    # ========== BOLLYWOOD ACTRESSES (NAYA) ==========
    "madhuri dixit song", "madhuri dixit new song", "madhuri dixit hit song",
    "kajol song", "kajol new song", "kajol hit song",
    "rani mukerji song", "rani mukerji new song", "rani mukerji hit song",
    "kareena kapoor song", "kareena kapoor new song", "kareena kapoor hit song",
    "katrina kaif song", "katrina kaif new song", "katrina kaif hit song",
    "deepika padukone song", "deepika padukone new song", "deepika padukone hit song",
    "alia bhatt song", "alia bhatt new song", "alia bhatt hit song",
    "priyanka chopra song", "priyanka chopra new song", "priyanka chopra hit song",
    "aishwarya rai song", "aishwarya rai new song", "aishwarya rai hit song",

    # ========== SPECIFIC SONGS ==========
    "Daur Gulzaar Chhaniwala",
    "Tu hai kahan AUR",
    "Gabbar Bhi Nachega",
    "Tu Cheez Lajwab",
    "Sharaab Darling",
    "Lagake Tharmameter",
    "Kothe Upar Khadi Lakhave SUNIL CHOUHAN",
    "Bairi",
    "Koi Aaye Na Rabba",
    "Goli Chal Javegi",
    "HORI KHELE RAGHUVEERA",
    "Lambi Lambi Chhori",
    "Kajra Re",
    "High Court Diler Kharkiya",
    "Lamba Lamba Ghunghat",
    "Sheesha",
    "Hero Handa Punit Choudhary",
    "Coco Cola Ruchika Jangid",
    "Jale 2",
    "Bairan",
    "Sharp Shooter Ruba Khan",
    "Yaari Masoom Sharma",
    "Dj Waley Babu",
    "52 Gaj Ka Daman Renuka Panwar",
    "Teri Lat Lag Ja Gi",
    "Munni Badnaam",
    "Solid Bhola",
    "Russian Bandana Dhanda Nyoliwala",
    "Naach Re Patarki",
    "Mithi Boli",
    "Tu High Level Ki Chhori",
    "Daru Badnaam",
    "Teri Jawani Badi Mast Mast Hai",
    "Father Saab",
    "DILBAR DILBAR",
    "Lollypop Lageli",
    "No Snitching Harshit Rao",
    "Daman M Daag",
    "Razzi Bolja",
    "Olha Mein Patola Song",
    "Laundiya London Se Layenge Song",
    "O Ba Baawariya",
    "Yaar Ka Sataya Hua Hai",
    "Jamnapaar Dream Girl 2",
    "Balamuwa Ke Ballam",
    "Aaja Maa Marghat Aali",
    "High Rated Gabru",
    "Fevicol Se",
    "Roots Bintu Pabra",
    "Chambal Danger Zone Ilaka",
    "Kidnap TR Panipat",
    "O Balma O Balma",
    "Aaj Ki Raat",
    "Shararat",
    "Laal Pari",
    "Raataan Lambiyan",
    "O Saki Saki",
    "Garmi Varun Dhawan",
    "Chunnari Chunnari",
    "Akhiyon Se Goli Maare",
    "Mujhse Shaadi Karogi",
    "Odhani Odh Ke Nachu",
    "Matak Chalungi",
    "Financer Bintu Pabra",
    "Marad Ha Matha Ke Darad",
    "Yaar Tera Hai Gangster",
    "Chamma Chamma Baaje Re",
    "Tere Ishq Mein Naachenge",
    "Choli Ke Peeche",
    "Pardesi Pardesi Kumar Sanu",
    "Baba VS Kand",
    "Aakh Ye Taalibaani",
    "Gade Aali Chambo Chali",
    "Gup Chup Gup Chup",
    "Ji Laage Babya Mai",
    "Khaike Paan Banaras Wala",
    "Mere Sarkar Aaye Hain",
    "Are Rang Teri Aashiqui",
    "Main To Bhanu Baba",
    "Teri Aakhya Ka Yo Kajal",
    "Shamshaan Baba Hansraj Raghuwanshi",
    "Lala Lala Lori Fazilpuria",
    "Hat Ja Tau Pachhe Ne",
    "O Shera Teer Te Taj",
    "Jai Veeru Khasa Aala Chahar",
    "Jogi Ji Dheere Dheere Jaspal Singh",
    "80 Lakh",
    "Chal Diye Tum Kahan AUR",
    "Babul Ka Ghar",
    "Nas Nas Kyu Dukhe",

    # ========== BHAJAN ==========
    "kali mata song", "kali mata bhajan", "kali mata aarti",
    "kali mata new song", "kali mata hit song",
    "kalika mata song", "kalika mata bhajan", "kalika mata aarti",
    "kalika mata new song", "kalika mata hit song",
    "maa kali song", "maa kali bhajan", "maa kali aarti",
    "kali maa song", "kali maa bhajan", "kali maa aarti",
    "mahakali song", "mahakali bhajan", "mahakali aarti",
    "mata ji ki aarti", "mata ji bhajan", "mata bhajan",
    "durga maa song", "durga maa bhajan", "durga maa aarti",
    "durga bhajan", "durga aarti", "durga chalisa",
    "navratri song", "navratri bhajan", "navratri aarti",
    "navratri new song", "navratri hit song",
    "navratri bhajan new", "navratri bhajan old",
    "durga bhajan new", "durga bhajan old",
    "durga aarti new", "durga aarti old",
    "hanuman bhajan", "hanuman song", "hanuman aarti",
    "hanuman chalisa", "hanuman chalisa new", "hanuman chalisa old",
    "hanuman bhajan new", "hanuman bhajan old",
    "bajrang baan", "hanuman ashtak", "sunder kand",
    "hanuman ji ki aarti", "hanuman ji bhajan",
    "jai shri ram song", "jai hanuman song",
    "hanuman bhajan hit", "hanuman bhajan popular",
    "krishna bhajan", "krishna song", "krishna aarti",
    "krishna bhajan new", "krishna bhajan old",
    "krishna ji ki aarti", "krishna ji bhajan",
    "radha krishna song", "radha krishna bhajan",
    "radha krishna new song", "radha krishna old song",
    "radha krishna romantic song", "radha krishna sad song",
    "radha krishna bhajan new", "radha krishna bhajan old",
    "krishna flute bhajan", "radhe radhe song",
    "radhe radhe song new", "radhe radhe song old",
    "hare krishna kirtan", "hare krishna kirtan new",
    "krishan bhajan", "krishna chalisa",
    "ganesh song", "ganesh bhajan", "ganesh aarti",
    "ganesh bhajan new", "ganesh bhajan old",
    "ganesh aarti new", "ganesh aarti old",
    "ganesh ji ki aarti", "ganesh ji bhajan",
    "ganesh chalisa", "ganpati song", "ganpati bhajan",
    "ganpati aarti", "ganpati new song", "ganpati hit song",
    "ganpati bappa song", "ganpati bappa bhajan",
    "ganpati bappa morya song",
    "ram bhajan", "ram song", "ram aarti",
    "ram bhajan new", "ram bhajan old",
    "ram ji ke bhajan", "ram ji bhajan", "ram ji ki aarti",
    "jai shri ram song", "ram siya ram song",
    "ram siya ram song new", "ram siya ram song old",
    "ram chalisa", "sunder kand", "ramayan bhajan",
    "shiv bhajan", "shiv song", "shiv aarti",
    "shiv bhajan new", "shiv bhajan old",
    "shiv tandav", "shiv tandav new", "shiv tandav old",
    "shiv chalisa", "shiv ji ki aarti", "shiv ji bhajan",
    "om namah shivaya", "om namah shivaya new", "om namah shivaya old",
    "bhole baba song", "bhole baba bhajan",
    "sai baba bhajan", "sai baba bhajan new", "sai baba bhajan old",
    "sai aarti", "sai aarti new", "sai aarti old",
    "sai chalisa", "shirdi sai bhajan",
    "lakshmi bhajan", "lakshmi aarti", "lakshmi chalisa",
    "om jai jagdish hare", "om jai laxmi mata",
    "om jai shiv omkara", "om jai jagdish hare aarti",
    "lakhbir singh lakha song", "lakhbir singh lakha bhajan",
    "lakhbir singh lakha new song", "lakhbir singh lakha hit song",
    "rajan ji maharaj song", "rajan ji maharaj bhajan",
    "rajan ji maharaj new song", "rajan ji maharaj hit song",
    "sadhvi purnima ji song", "sadhvi purnima ji bhajan",
    "sadhvi purnima ji new song", "sadhvi purnima ji hit song",
    "anup jalota bhajan", "anup jalota song",
    "gulshan kumar bhajan", "gulshan kumar song",
    "hariharan bhajan", "hariharan song",
    "suresh wadkar bhajan", "suresh wadkar song",
]

# ==================== GLOBALS ====================
app = Flask(__name__)
pyro_app = None
mongo_client = None
sent_col = None
sent_titles_col = None
custom_queries_col = None
loop_task = None
loop_running = False
current_status = "OFF"
current_song = "-"
total_sent = 0
bot_loop = None
rate_limit_counter = 0
rate_limited_until = None

# ==================== HELPERS ====================
def normalize_title(title):
    """Title ko normalize karo duplicate check ke liye."""
    if not title:
        return ""
    t = title.lower()
    t = re.sub(r'[\(\[\{].*?[\)\]\}]', '', t)
    junk = [
        "official", "video", "song", "music", "new", "latest", "full",
        "hd", "4k", "1080p", "audio", "lyrical", "lyrics", "label",
        "presented", "presents", "ft", "feat", "featuring", "starring",
        "actor", "actress", "singer", "composer", "lyricist", "director",
        "producer", "channel", "subscribe", "like", "share", "comment",
        "haryanvi", "bhojpuri", "punjabi", "bollywood", "hindi",
        "trending", "viral", "hit", "superhit", "blockbuster",
        "remix", "cover", "version", "8d", "dj", "edm",
        "2023", "2024", "2025", "2026",
    ]
    for j in junk:
        t = re.sub(r'\b' + re.escape(j) + r'\b', '', t)
    t = re.sub(r'[^a-z0-9\s]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t[:80]

def is_negative_content(title):
    if not title:
        return True
    t = title.lower()
    for pattern in NEGATIVE_PATTERNS:
        if re.search(pattern, t):
            return True
    return False

def is_skip_language(title):
    if not title:
        return False
    for ch in title:
        cp = ord(ch)
        for start, end in SKIP_SCRIPT_RANGES:
            if start <= cp <= end:
                return True
    return False

def parse_views(view_count):
    """yt-dlp se view_count integer aata hai, ya None."""
    if view_count is None:
        return 0
    try:
        return int(view_count)
    except Exception:
        return 0

async def db_title_already_sent(norm_title):
    if sent_titles_col is None or not norm_title:
        return False
    doc = await sent_titles_col.find_one({"norm_title": norm_title})
    return doc is not None

async def db_mark_title_sent(norm_title, original_title, video_id):
    if sent_titles_col is None or not norm_title:
        return
    await sent_titles_col.update_one(
        {"norm_title": norm_title},
        {"$set": {
            "norm_title": norm_title,
            "original_title": original_title,
            "video_id": video_id,
            "sent_at": time.time(),
        }},
        upsert=True,
    )

async def db_already_sent(video_id):
    if sent_col is None:
        return False
    doc = await sent_col.find_one({"video_id": video_id})
    return doc is not None

async def db_mark_sent(video_id, link, title, query):
    if sent_col is None:
        return
    await sent_col.update_one(
        {"video_id": video_id},
        {"$set": {
            "video_id": video_id,
            "link": link,
            "title": title,
            "query": query,
            "sent_at": time.time(),
            "status": "success",
        }},
        upsert=True,
    )

async def get_all_custom_queries():
    queries = list(HARDCODED_CUSTOM_QUERIES)
    if custom_queries_col is not None:
        try:
            async for doc in custom_queries_col.find({}):
                q = doc.get("query")
                if q and q not in queries:
                    queries.append(q)
        except Exception as e:
            print("Custom queries fetch error:", e)
    return queries

def search_with_ytdlp(query, max_results=RESULTS_PER_QUERY):
    """
    yt-dlp se search karo. Koi limit nahi, jitne chahein results.
    Returns list of dicts with: id, title, channel, duration, view_count, url
    """
    ydl_opts = {
        'extract_flat': True,
        'quiet': True,
        'skip_download': True,
        'no_warnings': True,
        'playlistend': max_results,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
            return info.get('entries', []) or []
    except Exception as e:
        print(f"[yt-dlp] Search error for '{query}': {e}")
        return []

def search_random_song(last_artists=None, custom_queries=None):
    """
    Search karo yt-dlp se - zyada results fetch karo, filter lagao.
    """
    if custom_queries is None:
        custom_queries = []

    all_candidates = []

    for attempt in range(5):
        # Query decide
        if last_artists and random.random() < 0.6:
            artist = random.choice(last_artists)
            q = f"{artist} new song"
            print(f"[RELATED] {artist}")
        elif custom_queries and random.random() < 0.5:
            q = random.choice(custom_queries)
            print(f"[CUSTOM] {q[:50]}")
        else:
            q = random.choice(SEARCH_QUERIES)
            print(f"[DEFAULT] {q[:50]}")

        try:
            entries = search_with_ytdlp(q, max_results=RESULTS_PER_QUERY)
            if not entries:
                print(f"[yt-dlp] No results for '{q}'")
                continue

            for entry in entries:
                if not entry:
                    continue

                vid = entry.get('id')
                if not vid:
                    continue

                title = entry.get('title', '')
                channel = entry.get('uploader') or entry.get('channel') or ''
                duration = entry.get('duration')  # seconds
                view_count = entry.get('view_count')

                # Duration filter
                if duration is None:
                    continue
                if not (MIN_DURATION_SEC <= duration <= MAX_DURATION_SEC):
                    continue

                # Views filter
                views = parse_views(view_count)
                if views < MIN_VIEWS:
                    continue

                # Negative content filter
                if is_negative_content(title):
                    print(f"[SKIP-NEG] {title[:50]}")
                    continue

                # Language filter
                if is_skip_language(title):
                    print(f"[SKIP-LANG] {title[:50]}")
                    continue

                # Title normalize
                norm = normalize_title(title)
                if not norm or len(norm) < 5:
                    continue

                all_candidates.append((vid, title, channel, duration, views, norm, q))

            if len(all_candidates) >= 20:
                break

        except Exception as e:
            print("Search error:", e)
            continue

    if not all_candidates:
        return None, None, None, None

    # Random pick from candidates
    vid, title, channel, duration, views, norm, q = random.choice(all_candidates)
    link = f"https://youtu.be/{vid}"
    dur_str = f"{duration // 60}:{duration % 60:02d}"
    print(f"[PICK] {vid} | {dur_str} | {views} views | {title[:50]}")
    return q, link, vid, title

async def get_latest_bot_message():
    try:
        async for msg in pyro_app.get_chat_history(BOT_USERNAME, limit=1):
            if msg.text:
                return msg.text
    except Exception:
        pass
    return None

def is_rate_limit_error(text):
    if not text:
        return False
    t = text.lower()
    return "429" in t or "rate limit" in t or "too many request" in t

async def wait_for_bot_reply_until_final(expected_video_id):
    start = time.time()
    last_activity = time.time()
    last_seen_text = None
    last_change_time = time.time()

    await asyncio.sleep(1)

    while time.time() - last_activity < REPLY_TIMEOUT:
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
                    last_change_time = time.time()
                else:
                    if time.time() - last_change_time > UPLOADING_STUCK_SEC:
                        print(f"[STUCK] {UPLOADING_STUCK_SEC}s -> resend")
                        return None

                if is_rate_limit_error(latest.text):
                    if expected_video_id and expected_video_id.lower() in txt:
                        print(f"[RATE LIMIT] {expected_video_id}")
                        return "RATE_LIMIT"

                if "successfully uploaded" in txt or "success" in txt:
                    if expected_video_id and expected_video_id.lower() in txt:
                        print(f"[SUCCESS] {expected_video_id}")
                        return True

                if "already exists" in txt or "already uploaded" in txt:
                    if expected_video_id and expected_video_id.lower() in txt:
                        print(f"[ALREADY] {expected_video_id}")
                        return True

                if "failed" in txt or "error occurred" in txt:
                    if expected_video_id and expected_video_id.lower() in txt:
                        print(f"[FAILED] {expected_video_id}")
                        return False

                if "invalid link" in txt:
                    return False

        except Exception as e:
            print("Reply check error:", e)

        await asyncio.sleep(1)

    print(f"[TIMEOUT] {expected_video_id}")
    return False

async def send_to_bot(link):
    try:
        await pyro_app.send_message(BOT_USERNAME, link)
        return True
    except Exception as e:
        print("Send error:", e)
        return False

async def send_and_wait_with_retry(link, expected_video_id):
    global current_status

    for attempt in range(1, MAX_RESEND_ATTEMPTS + 1):
        current_status = f"ATTEMPT {attempt}/{MAX_RESEND_ATTEMPTS} - {expected_video_id}"

        ok = await send_to_bot(link)
        if not ok:
            await asyncio.sleep(3)
            continue

        prev_msg = await get_latest_bot_message()
        await asyncio.sleep(NO_RESPONSE_RETRY_SEC)

        current_msg = await get_latest_bot_message()

        if current_msg is None or current_msg == prev_msg:
            print(f"[RETRY] No response (attempt {attempt})")
            await asyncio.sleep(2)
            continue

        result = await wait_for_bot_reply_until_final(expected_video_id)

        if result == "RATE_LIMIT":
            return "RATE_LIMIT"
        elif result is None:
            print(f"[STUCK] attempt {attempt}")
            await asyncio.sleep(2)
            continue
        elif result is True:
            return True
        else:
            return False

    return False

def seconds_until_midnight_ist():
    ist = timezone(timedelta(hours=5, minutes=30))
    now = datetime.now(ist)
    target = now.replace(hour=0, minute=1, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return (target - now).total_seconds()

async def searcher_loop():
    global loop_running, current_status, current_song, total_sent
    global rate_limit_counter, rate_limited_until

    last_artists = []
    rate_limit_counter = 0

    while loop_running:
        try:
            if rate_limited_until is not None:
                wait_sec = seconds_until_midnight_ist()
                current_status = f"RATE LIMITED - WAITING {int(wait_sec/60)}min"
                print(f"[RATE LIMIT] Waiting {wait_sec:.0f}s")
                await asyncio.sleep(wait_sec)
                rate_limited_until = None
                rate_limit_counter = 0
                print("[RATE LIMIT] Restarting!")
                continue

            current_status = "SEARCHING..."
            custom_queries = await get_all_custom_queries()

            q, link, vid, title = await asyncio.to_thread(
                search_random_song, last_artists, custom_queries
            )
            if not link:
                await asyncio.sleep(5)
                continue

            # Video ID duplicate check
            if await db_already_sent(vid):
                print(f"[SKIP-VID] {vid}")
                continue

            # Title duplicate check
            norm = normalize_title(title)
            if await db_title_already_sent(norm):
                print(f"[SKIP-TITLE] {norm[:50]}")
                continue

            # Artists extract
            new_artists = []
            parts = re.split(r'[|\-•&]', title)
            for part in parts:
                part = part.strip()
                if part and 1 <= len(part.split()) <= 4 and not part.isdigit():
                    if part not in last_artists:
                        new_artists.append(part)
            if new_artists:
                for a in new_artists:
                    if a not in last_artists:
                        last_artists.append(a)
                if len(last_artists) > 15:
                    last_artists = last_artists[-15:]

            current_song = f"{title[:60]} ({vid})"
            current_status = f"SENDING {vid}..."
            result = await send_and_wait_with_retry(link, vid)

            if result == "RATE_LIMIT":
                rate_limit_counter += 1
                print(f"[RATE LIMIT] {rate_limit_counter}/{RATE_LIMIT_CONFIRM_ATTEMPTS}")

                if rate_limit_counter >= RATE_LIMIT_CONFIRM_ATTEMPTS:
                    print(f"[RATE LIMIT] CONFIRMED!")
                    rate_limited_until = time.time()
                    current_status = "RATE LIMITED - WAITING MIDNIGHT IST"
                    current_song = "-"
                    continue
                else:
                    current_status = f"RATE {rate_limit_counter}/{RATE_LIMIT_CONFIRM_ATTEMPTS}"
                    current_song = "-"
                    await asyncio.sleep(2)
                    continue

            rate_limit_counter = 0

            if result:
                await db_mark_sent(vid, link, title, q)
                await db_mark_title_sent(norm, title, vid)
                total_sent += 1
                current_status = f"SUCCESS {vid}"
            else:
                current_status = f"FAILED {vid}"
                print(f"[FAILED] Not saving: {vid}")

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
        body { font-family: Arial; background: #111; color: #eee; text-align: center; padding: 20px; }
        h1 { color: #00e0a0; }
        .box { background: #1c1c1c; padding: 20px; border-radius: 12px; max-width: 600px; margin: 0 auto 20px; }
        .btn { padding: 12px 30px; margin: 5px; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; color: white; }
        .on { background: #00b36b; } .off { background: #d93025; }
        .status { margin-top: 15px; font-size: 15px; }
        .status b { color: #00e0a0; }
        .info { margin-top: 10px; font-size: 13px; color: #aaa; }
        input[type=text] { padding: 10px; width: 70%; border-radius: 6px; border: 1px solid #333; background: #222; color: #eee; }
        .query-list { text-align: left; max-height: 300px; overflow-y: auto; margin-top: 10px; }
        .query-item { background: #222; padding: 8px; margin: 4px 0; border-radius: 6px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
        .query-item span { word-break: break-all; flex: 1; }
        .del-btn { background: #d93025; color: white; border: none; padding: 4px 10px; border-radius: 4px; cursor: pointer; font-size: 12px; }
        .section-title { color: #00e0a0; margin-top: 20px; margin-bottom: 10px; font-size: 16px; }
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
    </div>
    <div class="box">
        <div class="section-title">🔍 Custom Search Queries</div>
        <form action="/add_query" method="post">
            <input type="text" name="query" placeholder="Singer, song, full title..." required>
            <button class="btn on" type="submit" style="padding:10px 20px;">Add</button>
        </form>
        <div class="query-list">
            {% for q in custom_queries %}
            <div class="query-item">
                <span>{{ q }}</span>
                <form action="/delete_query" method="post" style="margin:0;">
                    <input type="hidden" name="query" value="{{ q }}">
                    <button class="del-btn" type="submit">Delete</button>
                </form>
            </div>
            {% endfor %}
        </div>
    </div>
    <script>setTimeout(()=>location.reload(), 5000);</script>
</body>
</html>
"""

@app.route("/")
def index():
    custom_list = list(HARDCODED_CUSTOM_QUERIES)
    if custom_queries_col is not None and bot_loop is not None:
        try:
            future = asyncio.run_coroutine_threadsafe(
                custom_queries_col.find({}).to_list(length=None), bot_loop
            )
            docs = future.result(timeout=5)
            for d in docs:
                q = d.get("query")
                if q and q not in custom_list:
                    custom_list.append(q)
        except Exception:
            pass
    return render_template_string(
        PANEL_HTML, status=current_status, current_song=current_song,
        total_sent=total_sent, custom_queries=custom_list,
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

@app.route("/add_query", methods=["POST"])
def add_query():
    q = request.form.get("query", "").strip()
    if q and custom_queries_col is not None and bot_loop is not None:
        try:
            future = asyncio.run_coroutine_threadsafe(
                custom_queries_col.update_one(
                    {"query": q},
                    {"$set": {"query": q, "added_at": time.time()}},
                    upsert=True,
                ),
                bot_loop,
            )
            future.result(timeout=5)
        except Exception as e:
            print("Add error:", e)
    return redirect("/")

@app.route("/delete_query", methods=["POST"])
def delete_query():
    q = request.form.get("query", "").strip()
    if q and custom_queries_col is not None and bot_loop is not None:
        try:
            future = asyncio.run_coroutine_threadsafe(
                custom_queries_col.delete_one({"query": q}), bot_loop,
            )
            future.result(timeout=5)
        except Exception as e:
            print("Delete error:", e)
    return redirect("/")

def run_panel():
    app.run(host="0.0.0.0", port=PANEL_PORT, debug=False, use_reloader=False)

# ==================== MAIN ====================
async def main():
    global pyro_app, mongo_client, sent_col, sent_titles_col, custom_queries_col, bot_loop

    print("Connecting MongoDB...")
    mongo_client = AsyncIOMotorClient(MONGODB_URI, serverSelectionTimeoutMS=20000)
    await mongo_client.admin.command("ping")
    db = mongo_client[DB_NAME]
    sent_col = db[COLLECTION_NAME]
    sent_titles_col = db[SENT_TITLES_COLLECTION]
    custom_queries_col = db[CUSTOM_QUERIES_COLLECTION]
    await sent_col.create_index("video_id", unique=True)
    await sent_titles_col.create_index("norm_title", unique=True)
    print(f"MongoDB connected: {DB_NAME}")

    print("Connecting Pyrogram...")
    pyro_app = PyroClient(
        "vip_sender", api_id=API_ID, api_hash=API_HASH,
        session_string=STRING_SESSION, in_memory=True,
    )
    await pyro_app.start()
    me = await pyro_app.get_me()
    print(f"Pyrogram connected: {me.first_name}")

    bot_loop = asyncio.get_event_loop()
    threading.Thread(target=run_panel, daemon=True).start()
    print(f"Panel port {PANEL_PORT}")

    print("Ready. Open panel and press ON.")
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())