import streamlit as st
import collections
import collections.abc
import base64

# إصلاح التوافقية لـ Python 3.10+
collections.Mapping = collections.abc.Mapping
collections.MutableMapping = collections.abc.MutableMapping

from experta import KnowledgeEngine, Rule, Fact, MATCH, DefFacts, NOT

# --- 1. إعدادات اللغات والوضع البصري ---
languages = {
    "العربية": {
        "title": "CINE-MATCH PRO",
        "genre": "اختر النوع:",
        "duration": "اختر المدة:",
        "search": "بحث عن الفيلم",
        "home": "الرئيسية",
        "contact": "اتصل بنا",
        "no_match": "⚠️ لا توجد نتائج مطابقة."
    },
    "English": {
        "title": "CINE-MATCH PRO",
        "genre": "Select Genre:",
        "duration": "Select Duration:",
        "search": "Find Movie",
        "home": "Home",
        "contact": "Contact Us",
        "no_match": "⚠️ No results found."
    },
    "Français": {
        "title": "CINE-MATCH PRO",
        "genre": "Genre:",
        "duration": "Durée:",
        "search": "Chercher",
        "home": "Accueil",
        "contact": "Contact",
        "no_match": "⚠️ Aucun résultat."
    }
}

# شريط جانبي للإعدادات
st.sidebar.title("⚙️ Settings")
selected_lang = st.sidebar.selectbox("🌐 Language", ["العربية", "English", "Français"])
ui_mode = st.sidebar.radio("🌓 Theme Mode", ["Dark", "Light"])
t = languages[selected_lang]

# --- 2. معالجة الصور المحلية ---
def get_img_64(file):
    try:
        with open(file, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except: return ""

# تحميل الخلفية الجديدة images.jpg
bg_base64 = get_img_64("images.jpg")

# --- 3. تخصيص الـ UI (CSS) حسب الوضع المختار ---
theme_colors = {
    "Dark": {"bg": "rgba(0,0,0,0.85)", "card": "rgba(20,20,20,0.95)", "text": "white"},
    "Light": {"bg": "rgba(255,255,255,0.7)", "card": "rgba(240,240,240,0.95)", "text": "black"}
}
c = theme_colors[ui_mode]

st.markdown(f"""
    <style>
    .stApp {{
        background-image: linear-gradient({c['bg']}, {c['bg']}), url("data:image/png;base64,{bg_base64}");
        background-size: cover; background-attachment: fixed;
    }}
    .navbar {{
        display: flex; justify-content: space-around; background: #E50914;
        padding: 10px; border-radius: 10px; margin-bottom: 25px;
    }}
    .navbar a {{ color: white !important; text-decoration: none; font-weight: bold; }}
    .movie-card {{
        background: {c['card']}; padding: 25px; border-radius: 15px;
        border: 2px solid #E50914; text-align: center; color: {c['text']};
    }}
    .watch-btn {{
        background: #E50914; color: white !important; padding: 10px 20px;
        border-radius: 5px; text-decoration: none; display: inline-block; margin: 5px;
    }}
    h1 {{ color: #E50914 !important; text-align: center; }}
    label {{ color: {c['text']} !important; }}
    </style>
    """, unsafe_allow_html=True)

# --- 4. محرك النظام الخبير ---
class Movie(Fact): pass
class UserPreference(Fact): pass

class CineMatchEngine(KnowledgeEngine):
    @DefFacts()
    def data(self):
        yield Movie(title="One Piece: Red", genre="Animation", duration="Long", img="one piece.jpg")
        yield Movie(title="Inception", genre="Sci-Fi", duration="Long", img="inception.jpg")
        yield Movie(title="Frozen", genre="Disney", duration="Short", img="frozen.jpg")

    @Rule(UserPreference(genre=MATCH.g, duration=MATCH.d),
          Movie(title=MATCH.t, genre=MATCH.g, duration=MATCH.d, img=MATCH.i))
    def found(self, t, i):
        img_64 = get_img_64(i)
        st.markdown(f'''
            <div class="movie-card">
                <h2>{t}</h2>
                <img src="data:image/png;base64,{img_64}" width="250" style="border-radius:10px;">
                <br><br>
                <a href="https://www.netflix.com" class="watch-btn">Netflix 🎬</a>
                <a href="https://www.gohitv.com" class="watch-btn" style="background:#222;">HiTV 📺</a>
            </div>
        ''', unsafe_allow_html=True)

# --- 5. بناء الواجهة ---
st.markdown(f'<div class="navbar"><a href="#">{t["home"]}</a><a href="#">{t["contact"]}</a></div>', unsafe_allow_html=True)
st.markdown(f"<h1>{t['title']}</h1>", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    genre = st.selectbox(t["genre"], ["Action", "Sci-Fi", "Animation", "Disney"])
with col2:
    duration = st.selectbox(t["duration"], ["Short", "Medium", "Long"])

if st.button(t["search"], use_container_width=True):
    engine = CineMatchEngine()
    engine.reset()
    engine.declare(UserPreference(genre=genre, duration=duration))
    engine.run()