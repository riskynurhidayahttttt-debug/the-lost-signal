import streamlit as st
import time
import html
import sqlite3
import uuid
import os
import base64
import struct
import math
import wave
import io

st.set_page_config(page_title="THE GAME WE NEVER FINISHED — A Little Gift", page_icon="🌒", layout="wide", initial_sidebar_state="collapsed")


# -------------------- OPTIONAL PLAY ANALYTICS (DISCLOSED TO PLAYER) --------------------
DB_PATH = os.environ.get("GAME_DB_PATH", "game_activity.sqlite3")

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            player_name TEXT,
            event TEXT NOT NULL,
            scene TEXT,
            detail TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        con.commit()

def log_event(event, scene="", detail=""):
    try:
        with sqlite3.connect(DB_PATH, timeout=10) as con:
            con.execute(
                "INSERT INTO activity(session_id, player_name, event, scene, detail) VALUES(?,?,?,?,?)",
                (st.session_state.get("session_id", ""), st.session_state.get("player", ""),
                 event, scene, detail)
            )
            con.commit()
    except Exception:
        # Gameplay must continue even if analytics storage is unavailable.
        pass

def make_click_sound():
    # Short, gentle two-note chime. Browser may block autoplay until first interaction.
    rate = 22050
    duration = 0.20
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        frames = bytearray()
        for n in range(int(rate * duration)):
            t = n / rate
            freq = 660 if t < 0.09 else 880
            fade = min(1.0, t / 0.012) * max(0.0, 1 - t / duration)
            sample = int(5000 * fade * math.sin(2 * math.pi * freq * t))
            frames.extend(struct.pack("<h", sample))
        wav.writeframes(frames)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def make_ambient_instrumental():
    """Create a short original ambient loop with soft piano-like notes and a warm pad."""
    rate, duration = 22050, 12.0
    notes = [261.63, 329.63, 392.00, 523.25, 392.00, 329.63, 293.66, 349.23]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(rate)
        frames = bytearray()
        for n in range(int(rate * duration)):
            t = n / rate
            beat = int(t / 1.5)
            local = t - beat * 1.5
            freq = notes[beat % len(notes)]
            env = min(1.0, local / 0.025) * max(0.0, 1.0 - local / 1.65)
            piano = (math.sin(2*math.pi*freq*t) + 0.28*math.sin(2*math.pi*freq*2*t) + 0.12*math.sin(2*math.pi*freq*3*t)) * env
            pad = 0.10 * math.sin(2*math.pi*(freq/2)*t) + 0.05 * math.sin(2*math.pi*(freq/2.01)*t)
            fade = min(1.0, t/0.7, (duration-t)/0.7)
            sample = int(4200 * (piano*0.62 + pad) * max(0.0, fade))
            frames.extend(struct.pack("<h", max(-32767, min(32767, sample))))
        wav.writeframes(frames)
    return base64.b64encode(buf.getvalue()).decode("ascii")

def play_ambient_instrumental():
    audio = make_ambient_instrumental()
    st.markdown(f'<audio autoplay loop controls style="width:100%;height:34px"><source src="data:audio/wav;base64,{audio}" type="audio/wav"></audio>', unsafe_allow_html=True)

def play_click_sound():
    audio = make_click_sound()
    st.markdown(
        f'<audio autoplay="true"><source src="data:audio/wav;base64,{audio}" type="audio/wav"></audio>',
        unsafe_allow_html=True
    )

init_db()

# -------------------- STYLE --------------------
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&display=swap');
.stApp{background:radial-gradient(circle at 12% 8%,#29234b 0,transparent 28%),radial-gradient(circle at 88% 78%,#123a48 0,transparent 25%),#080b16;color:#f4f1ff}
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif}.block-container{max-width:1020px;padding-top:2rem;padding-bottom:4rem}
h1,h2,h3,p,li,label{color:#f4f1ff}.eyebrow,.mono{font-family:'DM Mono',monospace;letter-spacing:2px;color:#9da2c6;font-size:11px}
.hero{border:1px solid #575078;border-radius:26px;padding:clamp(24px,5vw,54px);background:linear-gradient(130deg,rgba(39,32,72,.96),rgba(12,29,45,.97));box-shadow:0 22px 80px #0007}
.hero-title{font-size:clamp(42px,8vw,78px);line-height:.94;letter-spacing:-4px;font-weight:700;margin:14px 0}.glow{color:#b5a4ff}
.sub{font-size:17px;line-height:1.7;color:#c3c6dc;max-width:700px}.panel{background:#141a2de8;border:1px solid #343b5d;border-radius:18px;padding:22px;margin:12px 0}
.story{font-size:18px;line-height:1.85;color:#e4e4f2}.quote{border-left:3px solid #a28cff;padding:7px 0 7px 17px;color:#c8c9df;font-style:italic;line-height:1.7}
.tag{display:inline-block;border:1px solid #5d5787;border-radius:99px;padding:6px 11px;color:#d1caff;font:11px 'DM Mono',monospace;letter-spacing:1px}
div.stButton>button{background:linear-gradient(110deg,#7665d9,#426b9c);border:1px solid #8278c6;color:white;border-radius:12px;min-height:46px;font-weight:700;transition:.2s}
div.stButton>button:hover{border-color:#d5ceff;color:white;transform:translateY(-2px)}
div[data-testid="stRadio"] label{background:#ffffff09;border:1px solid #ffffff12;border-radius:10px;padding:9px 12px}
div[data-testid="stProgressBar"]>div>div{background:linear-gradient(90deg,#9b82ff,#55d6c5)}
hr{border-color:#ffffff20}footer{visibility:hidden}

/* Sidebar: force readable contrast even when the user's Streamlit theme is light */
section[data-testid="stSidebar"]{
  background:linear-gradient(180deg,#11182b 0%,#0b1020 100%) !important;
  border-right:1px solid #343b5d;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] small,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"]{
  color:#f4f1ff !important;
  opacity:1 !important;
}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p{
  color:#f4f1ff !important;
}
section[data-testid="stSidebar"] [data-testid="stToggle"] label,
section[data-testid="stSidebar"] [data-testid="stCheckbox"] label{
  color:#f4f1ff !important;
}
section[data-testid="stSidebar"] hr{
  border-color:#59617a !important;
}
.privacy-note{
  margin:18px 0 12px;
  padding:14px 16px;
  border:1px solid #536080;
  border-left:4px solid #a994ff;
  border-radius:12px;
  background:#171d33;
  color:#f1efff !important;
  font-size:14px;
  line-height:1.65;
}
.privacy-note strong{color:#ffffff !important}
</style>
""", unsafe_allow_html=True)

# -------------------- STORY DATA --------------------
SCENES = {
"station": {
 "chapter":"PROLOGUE", "place":"Stasiun yang Tidak Ada di Peta", "icon":"🚉", "title":"The First Stop",
 "text":"Pukul 00:07. Kereta terakhir sudah lama pergi, tetapi papan jadwal masih berkedip seolah menunggu sesuatu. Hujan membuat kaca stasiun tampak seperti layar televisi yang kehilangan siaran. Di bangku paling ujung tergeletak sebuah amplop dengan namamu—ditulis dengan tinta yang belum kering.\n\nDi dalamnya ada peta tanpa nama tempat dan satu kalimat: *'Jika kau ingin tahu mengapa tempat ini muncul, jangan buru-buru mencari pintu keluar. Perhatikan apa yang tertinggal.'* Saat kamu mengangkat kepala, pengeras suara menyala sendiri: *'Perjalanan dimulai ketika seseorang memilih untuk melihat lebih dekat.'*",
 "prompt":"Apa yang akan kamu lakukan pertama kali?",
 "choices":[
  ("Buka amplop dan membaca setiap detailnya.","archive",{"curiosity":1,"clue":1},"Di balik kertas, kamu menemukan simbol bulan sabit yang digambar dua kali."),
  ("Memanggil siapa pun yang mungkin bersembunyi.","platform",{"courage":1},"Suaramu memantul. Dari pengeras suara terdengar bisikan: 'Akhirnya kamu datang.'"),
  ("Mengamati stasiun sebelum menyentuh apa pun.","platform",{"wisdom":1,"clue":1},"Kamu melihat jejak air berhenti tepat di depan pintu yang terkunci.")],
 "hidden":"Di bawah bangku ada tiket tua. Tanggalnya adalah hari esok, tetapi nama penumpangnya adalah namamu.","item":"Tiket 00:07"
},
"archive": {
 "chapter":"CHAPTER 01", "place":"Arsip Hujan", "icon":"📚", "title":"The Paper Archive",
 "text":"Di balik pintu ada arsip bawah tanah yang seharusnya sudah ditutup puluhan tahun lalu. Ribuan kartu katalog bergerak pelan, padahal tak ada angin. Sebagian berisi tanggal, sebagian hanya berisi satu kata: *pulang, mulai, tunggu, lepaskan*.\n\nSebuah laci terbuka sendiri. Di dalamnya ada rekaman suara yang terputus-putus: *'Aku menyimpan semua versi cerita di sini. Tapi satu hal selalu hilang setiap kali seseorang mencoba mengingat semuanya.'* Di bawah rekaman tertulis: *Jangan percaya pada halaman yang paling rapi.*",
 "prompt":"Bagaimana kamu memperlakukan surat itu?",
 "choices":[
  ("Membacanya perlahan, meski mungkin menyakitkan.","mirror",{"observation":2,"focus":1},"Di ujung surat tertulis: 'Bagus. Kamu menemukan catatan tersembunyi.'"),
  ("Menyimpan surat itu untuk mencari pengirimnya.","mirror",{"curiosity":1,"clue":1},"Di sudut surat ada kode kecil: 314."),
  ("Membiarkannya. Tidak semua rahasia harus dibuka.","mirror",{"wisdom":1},"Surat itu berubah menjadi kupu-kupu kertas dan terbang di sampingmu.")],
 "hidden":"Di rak paling bawah, satu buku tidak berdebu. Judulnya: 'Atlas Tempat yang Hilang'.", "item":"Surat tanpa pengirim"
},
"platform": {
 "chapter":"CHAPTER 01", "place":"Peron Sebelah", "icon":"🚪", "title":"A Voice in the Fog",
 "text":"Peron sebelah tidak memiliki rel. Hanya kabut, bangku-bangku kosong, dan telepon umum berwarna merah yang berdering tanpa kabel. Di balik kaca, siluet seseorang berdiri menghadap ke arah yang sama denganmu.\n\nSaat gagang telepon terangkat, suara berdesis: *'Sinyal ini hanya bertahan sebentar. Ada tiga hal yang perlu kau tahu: tempat ini dibangun dari pilihan, menara menyimpan sumbernya, dan tidak semua suara yang kau dengar berasal dari masa lalu.'* Sambungan terputus sebelum kamu sempat bertanya siapa yang berbicara.",
 "prompt":"Apa jawabanmu?",
 "choices":[
  ("'Aku di sini. Kamu boleh bicara.'","mirror",{"observation":2,"focus":1},"Siluet itu menunduk. Untuk pertama kalinya, kamu mendengar napas lega."),
  ("'Siapa kamu? Beri aku alasan untuk percaya.'","mirror",{"courage":1,"wisdom":1},"Suara itu menjawab: 'Pertanyaan yang adil. Aku akan memberimu petunjuk.'"),
  ("Menutup telepon dan mengikuti jejak di lantai.","mirror",{"curiosity":1,"clue":1},"Jejak itu berakhir di depan cermin yang memantulkan ruangan berbeda.")],
 "hidden":"Di balik telepon ada tulisan kecil: 'Dengarkan jeda, bukan hanya suara.'", "item":"Koin telepon tua"
},
"mirror": {
 "chapter":"CHAPTER 02", "place":"Lorong Cermin", "icon":"🪞", "title":"The Other Version of You",
 "text":"Lorong cermin memanjang jauh melebihi ukuran bangunan. Setiap pantulan menunjukkan satu kemungkinan: kamu yang berlari, kamu yang berhenti, kamu yang memilih jalan berbeda. Tidak satu pun bergerak bersamaan denganmu.\n\nDi ujung lorong, pantulanmu tetap diam ketika kamu mengangkat tangan. Ia menulis di kaca dari sisi seberang: *'Kau terus mencari jawaban yang benar. Padahal mungkin yang perlu kau cari adalah alasan di balik pilihanmu.'* Lalu muncul tiga simbol: peta, api kecil, dan jam pasir.",
 "prompt":"Pilih perlengkapan yang menurutmu paling berguna.",
 "choices":[
  ("Peta, agar aku tidak kehilangan arah.","cipher",{"focus":2,"wisdom":1},"Cermin menghangat. Sosok itu mengangguk seolah memahami."),
  ("Keberanian, untuk mencoba jalan yang belum dikenal.","cipher",{"courage":1,"observation":1},"Retakan di cermin menyala seperti garis bintang."),
  ("Kesabaran, untuk memperhatikan petunjuk kecil.","cipher",{"observation":2},"Sosok itu tersenyum. Sebuah pintu kecil muncul di balik pantulan.")],
 "hidden":"Cermin paling ujung tidak memantulkan wajahmu. Ia menampilkan sebuah bintang kecil di tengah gelap.","item":"Pecahan cermin bintang"
},
"cipher": {
 "chapter":"CHAPTER 03", "place":"Ruang Sandi", "icon":"🔐", "title":"A Message in the Static",
 "text":"Ruangan ini dipenuhi radio dari berbagai zaman. Semuanya menyiarkan suara yang sama, tetapi dengan jeda berbeda. Di tengah meja, sebuah radio kecil mengetuk tiga kali, berhenti, sekali, berhenti, lalu empat kali.\n\nLayar menampilkan pesan: *'Sinyal bukan sekadar suara. Ia adalah sesuatu yang tetap dikirim meski belum tentu ada yang mendengarkan.'* Angka 3—1—4 muncul di bawahnya. Di balik panel, terdengar melodi tiga nada yang belum selesai.",
 "prompt":"Masukkan kode tiga digit yang kamu temukan.",
 "puzzle":True,
 "choices":[
  ("Aku akan mendengarkan pesan itu sekali lagi.","garden",{"wisdom":1},"Kamu menunggu sampai suara statis membentuk melodi yang tenang."),
  ("Aku akan memaksa panelnya terbuka.","garden",{"courage":1},"Panel bergetar. Di baliknya ada lorong menuju taman malam.")],
 "hidden":"Tekan tombol kecil bertanda bulan di samping radio.","item":"Frekuensi rahasia"
},
"garden": {
 "chapter":"CHAPTER 04", "place":"Taman Tengah Malam", "icon":"🌙", "title":"Where Lost Things Bloom",
 "text":"Taman itu tumbuh di tengah malam yang tidak bergerak. Kunang-kunang berputar mengelilingi pohon besar; setiap cahaya menyala ketika kamu mengingat satu detail dari perjalanan tadi. Di rantingnya tergantung potongan-potongan kertas, seperti daun yang ditulis oleh banyak tangan.\n\nSatu kertas jatuh: *'Tidak semua yang hilang ingin ditemukan. Sebagian hanya ingin diberi tempat.'* Di hadapanmu terbentang tiga jalan: rumah dengan jendela kuning, menara yang memotong kabut, dan bangku kecil di bawah pohon.",
 "prompt":"Ke mana kamu pergi?",
 "choices":[
  ("Rumah bercahaya—mungkin ada petunjuk di dalamnya.","house",{"observation":2,"focus":1},"Dari jendela terdengar tiga nada yang sama dengan radio. Berarti rumah ini pernah menerima sinyal yang sama."),
  ("Menara berkabut—aku ingin tahu kebenarannya.","tower",{"curiosity":2,"courage":1},"Kabut terbuka sedikit. Sebuah cahaya berkedip mengikuti langkahmu."),
  ("Berhenti sejenak dan menulis pesan untuk diriku sendiri.","tower",{"wisdom":2},"Kamu menulis: 'Aku tidak harus memahami semuanya hari ini.' Saat selesai, satu kunang-kunang hinggap di ujung pensilmu.")],
 "hidden":"Di balik akar pohon, ada kotak musik. Putar sekali untuk mendengar melodi tersembunyi.","item":"Daun pesan"
},
"house": {
 "chapter":"CHAPTER 05A", "place":"Rumah dengan Lampu Kuning", "icon":"🏠", "title":"The Quiet House",
 "text":"Rumah itu tidak terkunci. Lampu kuning menyala di setiap ruangan, tetapi tidak ada seorang pun. Di meja ada peta yang penuh coretan, sebuah kotak musik, dan secarik kertas yang sudah menguning.\n\nTulisan di sana berbunyi: *'Aku dulu mengira tempat aman adalah tempat tanpa perubahan. Ternyata tempat aman adalah tempat yang memberiku keberanian untuk berubah.'* Kotak musik memainkan melodi sederhana, lalu berhenti tepat sebelum nada terakhir.",
 "prompt":"Apa yang akan kamu lakukan sebelum meninggalkan rumah?",
 "choices":[
  ("Memeriksa peta di atas meja.","tower",{"focus":2,"observation":1},"Di balik peta ada koordinat yang sebelumnya tertutup noda air."),
  ("Mencoba memainkan kotak musik.","tower",{"courage":1,"curiosity":1},"Kotak musik mengeluarkan nada terakhir. Sebuah kompartemen kecil terbuka di bagian bawahnya."),
  ("Menyimpan catatan itu dan melanjutkan perjalanan.","tower",{"wisdom":1},"Kamu menyimpan catatan itu. Untuk pertama kalinya, kamu tidak merasa harus membawa semua jawaban.")],
 "hidden":"Di bawah cangkir kedua ada ukiran: 'Petunjuk berikutnya ada di menara.'", "item":"Kunci rumah hangat"
},
"tower": {
 "chapter":"CHAPTER 05B", "place":"Menara Sinyal", "icon":"📡", "title":"The Tower Broadcast",
 "text":"Angin di puncak menara begitu kuat hingga hampir menelan semua suara. Di ruang kendali, kamu menemukan rekaman dari seseorang yang pernah menjaga pemancar ini. Suaranya tenang, tetapi terdengar lelah: *'Aku mengirim sinyal karena takut semuanya akan benar-benar diam. Lama-lama aku lupa bahwa diam juga bisa menjadi jawaban.'*\n\nTiga koordinat muncul di layar. Masing-masing menunjukkan tujuan berbeda: sumber sinyal, ruang arsip, dan taman. Di bawahnya ada satu pertanyaan: *'Apa yang ingin kau bawa setelah semua ini selesai?'*",
 "prompt":"Koordinat mana yang akan kamu ikuti?",
 "choices":[
  ("Koordinat utara — menuju sumber sinyal.","finale",{"courage":2,"curiosity":1},"Sinyal menjadi jernih. Tidak semua kebenaran mudah, tetapi kamu siap."),
  ("Koordinat timur — menuju ruang arsip.","finale",{"observation":2,"focus":1},"Dua frekuensi yang terpisah akhirnya bertemu."),
  ("Koordinat barat — menuju taman malam.","finale",{"wisdom":2,"focus":1},"Menara memancarkan cahaya lembut ke seluruh langit.")],
 "hidden":"Di balik antena ada tombol kecil bertuliskan 'STAY'. Tekan hanya jika kamu siap menerima pesan terakhir.","item":"Inti sinyal"
},
"finale": {
 "chapter":"FINAL CHAPTER", "place":"Gerbang di Ujung Langit", "icon":"🌌", "title":"The Final Discovery",
 "text":"Gerbang terakhir terbuka tanpa suara. Di baliknya bukan harta atau jawaban besar, melainkan ruang kendali kecil dengan jendela menghadap langit. Semua benda yang kamu kumpulkan tersusun di atas meja. Ketika diletakkan berdampingan, benda-benda itu membentuk peta sebuah tempat yang tidak pernah tercantum di peta mana pun.\n\nSebuah rekaman terakhir diputar: *'Kau sudah sampai. Mungkin tidak semua pertanyaan terjawab, dan memang tidak harus. Sekarang kau yang menentukan apa yang layak disimpan, apa yang perlu diteruskan, dan apa yang boleh selesai.'* Panel terakhir menyala.",
 "prompt":"Apa yang akan kamu lakukan dengan peta bintang itu?",
 "choices":[
  ("Aktifkan seluruh lampu penanda.","ending",{"observation":2,"focus":2},"Pesanmu terkirim. Untuk sesaat, seluruh langit dipenuhi cahaya."),
  ("Simpan peta sebagai catatan perjalanan.","ending",{"wisdom":2,"curiosity":1},"Kamu melipat peta itu dan menyimpannya sebagai catatan perjalanan."),
  ("Buka koordinat tersembunyi.","ending",{"clue":2,"courage":1},"Simbol bulan pada amplop menyala. Ada satu jalan lagi yang tersembunyi.")],
 "hidden":"Jika kamu telah menemukan cukup petunjuk, simbol bulan akan muncul di lantai.","item":"Pesan terakhir"
 }
}

DEFAULTS = {"started":False,"player":"","session_id":"","consent":False,"scene":"station","score":0,"lives":3,"stats":{"courage":0,"observation":0,"focus":0,"curiosity":0,"wisdom":0,"clue":0},"items":[],"found_hidden":[],"history":[],"ending":None,"code_solved":False,"secret_open":False,"seen_intro":False}
for k,v in DEFAULTS.items():
    if k not in st.session_state: st.session_state[k]=v.copy() if isinstance(v,(dict,list)) else v

def restart():
    log_event("restart", st.session_state.get("scene", ""), "Pemain memilih mulai ulang")
    for k,v in DEFAULTS.items(): st.session_state[k]=v.copy() if isinstance(v,(dict,list)) else v

def add_item(item):
    if item not in st.session_state["items"]: st.session_state["items"].append(item)

def choose(index):
    scene=SCENES[st.session_state.scene]
    label,next_scene,effects,response=scene["choices"][index]
    for stat,val in effects.items(): st.session_state.stats[stat]=st.session_state.stats.get(stat,0)+val
    st.session_state.score += 50 + sum(effects.values())*5
    st.session_state.history.append({"scene":scene["title"],"choice":label})
    log_event("choice", st.session_state.scene, label)
    play_click_sound()
    add_item(scene.get("item",""))
    st.session_state.last_response=response
    st.session_state.scene=next_scene
    if next_scene=="ending":
        s=st.session_state.stats
        if s["clue"]>=3 and s["observation"]>=3 and s["focus"]>=2:
            st.session_state.ending="secret"
        elif s["observation"]>=4 and s["focus"]>=3:
            st.session_state.ending="heart"
        elif s["courage"]>=3 and s["curiosity"]>=2:
            st.session_state.ending="truth"
        elif s["wisdom"]>=3:
            st.session_state.ending="newchapter"
        else:
            st.session_state.ending="open"

def statbar(label,value):
    st.caption(f"{label} · {value}")
    st.progress(min(value/6,1.0))

# -------------------- CREATOR DASHBOARD --------------------
with st.sidebar:
    st.markdown("### Suasana permainan")
    music_on = st.toggle("Musik instrumental", value=False, key="music_enabled")
    if music_on and st.session_state.get("started", False) and not st.session_state.get("music_started", False):
        play_ambient_instrumental()
        st.session_state.music_started = True
    if not music_on:
        st.session_state.music_started = False
    st.caption("Musik ambient piano original. Bisa dimatikan kapan saja.")
    st.divider()
    st.markdown("### Pembuat game")
    admin_open = st.checkbox("Buka statistik permainan")
    if admin_open:
        admin_password = st.text_input("Kata sandi pembuat", type="password")
        expected = ""
        try:
            expected = st.secrets.get("admin_password", "")
        except Exception:
            expected = os.environ.get("GAME_ADMIN_PASSWORD", "")
        if expected and admin_password == expected:
            with sqlite3.connect(DB_PATH) as con:
                rows = con.execute(
                    "SELECT created_at, player_name, event, scene, detail FROM activity ORDER BY id DESC LIMIT 200"
                ).fetchall()
                total = con.execute("SELECT COUNT(DISTINCT session_id) FROM activity WHERE event='started'").fetchone()[0]
                started = con.execute("SELECT COUNT(*) FROM activity WHERE event='started'").fetchone()[0]
                finished = con.execute("SELECT COUNT(*) FROM activity WHERE event='ending_reached'").fetchone()[0]
            st.metric("Sesi mulai", started)
            st.metric("Sesi unik", total)
            st.metric("Selesai sampai ending", finished)
            st.caption("Riwayat aktivitas terbaru")
            if rows:
                st.dataframe(
                    [{"Waktu":r[0],"Nama panggilan":r[1],"Aktivitas":r[2],"Bagian":r[3],"Detail":r[4]} for r in rows],
                    use_container_width=True, hide_index=True
                )
            else:
                st.info("Belum ada aktivitas.")
        elif expected:
            st.caption("Kata sandi belum cocok.")
        else:
            st.warning("Atur GAME_ADMIN_PASSWORD di environment atau admin_password di .streamlit/secrets.toml sebelum memakai dashboard.")

# -------------------- LANDING --------------------
if not st.session_state.started:
    st.markdown('''<div class="hero"><div class="tag">✦ AN INTERACTIVE MYSTERY • MULTIPLE ENDINGS</div><div class="hero-title">THE LOST<br><span class="glow">SIGNAL.</span></div><p class="sub">A MYSTERY ADVENTURE</p><p class="sub">Sebuah perjalanan misterius tentang sinyal yang tak kunjung padam, tempat-tempat yang menyimpan jejak, dan pilihan yang membentuk akhir berbeda. Dengarkan baik-baik. Kadang petunjuk paling penting datang dalam jeda.</p><div class="mono" style="margin-top:30px">BRANCHING STORY / HIDDEN CLUES / PUZZLES / 5 POSSIBLE ENDINGS</div></div>''',unsafe_allow_html=True)
    st.write("")
    st.markdown("### Sebelum perjalanan dimulai")
    name=st.text_input("Nama atau panggilan (boleh nama samaran)",placeholder="Tulis nama atau nickname…",max_chars=28)
    st.markdown('<div class="quote">“Setiap tempat punya rahasia. Setiap pilihan membuka jalan yang berbeda.”</div>',unsafe_allow_html=True)
    st.markdown(
        '<div class="privacy-note"><strong>Info privasi</strong><br>'
        'Game ini mencatat nama panggilan dan progres di dalam permainan untuk statistik pembuat. '
        'Tidak mengambil data di luar game. Gunakan nama samaran jika mau.</div>',
        unsafe_allow_html=True
    )
    if st.button("🌒  MULAI HADIAH KECIL INI",use_container_width=True):
        if name.strip():
            st.session_state.player=name.strip()
            st.session_state.session_id=str(uuid.uuid4())
            st.session_state.consent=True
            st.session_state.started=True
            log_event("started", "station", "Pemain memulai setelah melihat pemberitahuan privasi")
            play_click_sound()
            st.rerun()
        elif not name.strip(): st.warning("Tulis nama atau panggilan dulu.")

    st.caption("Jelajahi setiap ruangan, kumpulkan benda, dan temukan sebanyak mungkin petunjuk tersembunyi. Musik dapat dinyalakan dari panel samping setelah permainan dimulai.")
    st.stop()

# -------------------- ENDINGS --------------------
if st.session_state.scene=="ending":
    endings={
      "secret":("THE CONSTELLATION ROOM","🌠","Semua petunjuk yang kamu kumpulkan akhirnya menyala. Di langit-langit ruang kendali, titik-titik cahaya membentuk rasi bintang yang sebelumnya tak terlihat. Rekaman terakhir berbunyi: *'Kau tidak menemukan semua jawaban. Kau menemukan cara untuk membaca petunjuknya. Dan itu sudah lebih dari cukup.'*","SECRET ENDING · Kamu teliti, sabar, dan tidak melewatkan detail kecil. Sebuah akhir tersembunyi terbuka."),
      "heart":("THE QUIET GARDEN","🌿","Kamu memilih untuk tidak memaksa semua rahasia terbuka. Taman kembali dipenuhi cahaya, dan kotak musik akhirnya memainkan nada terakhirnya. Untuk pertama kalinya sejak tiba, tempat itu terasa tidak sedang menunggumu melakukan apa pun.","ENDING TAMAN · Kamu memilih memahami, bukan menguasai setiap jawaban."),
      "truth":("THE OPEN SKY","✨","Kamu mengikuti sumber sinyal sampai ke inti menara. Pemancar berhenti berdesis. Di layar muncul satu kalimat: *'Sebuah pesan tidak kehilangan arti hanya karena perjalanannya selesai.'* Jauh di luar jendela, langit perlahan berubah warna.","ENDING KEBENARAN · Keberanian dan rasa ingin tahu membawamu pada sumber sinyal."),
      "newchapter":("A PAGE LEFT OPEN","📖","Kamu menutup buku arsip, tetapi membiarkan satu halaman kosong. Bukan karena ceritanya belum selesai, melainkan karena tidak semua hal harus ditentukan sekarang. Pintu keluar terbuka menuju pagi yang tenang.","ENDING TENANG · Kamu menerima bahwa beberapa jawaban boleh menunggu."),
      "open":("THE LAST LITTLE LIGHT","🕯️","Kamu sampai di ujung perjalanan dengan beberapa pertanyaan yang masih tersisa. Di atas meja ada kartu kecil: *'Terima kasih sudah menjelajah sampai sejauh ini. Tidak semua perjalanan harus mengubah dunia. Kadang cukup meninggalkan satu hal kecil yang membuat hari seseorang sedikit lebih baik.'*","ENDING TERBUKA · Perjalanan selesai. Maknanya boleh kamu tentukan sendiri.")
    }
    title,emoji,body,desc=endings[st.session_state.ending or "open"]
    if not st.session_state.get("ending_logged", False):
        log_event("ending_reached", "ending", st.session_state.ending or "open")
        st.session_state.ending_logged = True
    st.markdown(f'<div class="hero"><div class="eyebrow">THE JOURNEY IS COMPLETE • THE ADVENTURE ENDS</div><div class="hero-title">{title}</div><p class="sub">{emoji} {html.escape(st.session_state.player)}, inilah akhir yang dibentuk oleh pilihanmu.</p></div>',unsafe_allow_html=True)
    st.write("")
    st.markdown(f'<div class="panel"><div class="mono">YOUR ENDING</div><p class="story">{body}</p><div class="quote">{desc}</div></div>',unsafe_allow_html=True)
    if st.session_state.ending=="secret": st.balloons()
    st.markdown("### Jejak perjalananmu")
    st.write(f"**{st.session_state.score}** poin · **{len(st.session_state.found_hidden)}** rahasia ditemukan · **{len(st.session_state['items'])}** benda dikumpulkan")
    with st.expander("Baca kembali keputusanmu"):
        for i,h in enumerate(st.session_state.history,1): st.write(f"**{i}. {h['scene']}** — {h['choice']}")
    st.markdown('<div class="quote">“Kamu berhasil sampai di ujung sinyal. Terima kasih sudah meluangkan waktu untuk menjelajah.”</div>',unsafe_allow_html=True)
    st.markdown("### Sebelum kamu pergi…")
    st.markdown('<div class="panel"><p class="story">Sebuah perjalanan kecil akhirnya sampai di ujungnya. Semoga ada satu bagian yang membuatmu tersenyum.</p><div class="mono">THANKS FOR PLAYING.</div></div>',unsafe_allow_html=True)
    if st.button("↻ MAIN LAGI — TEMUKAN ENDING LAIN",use_container_width=True): play_click_sound(); restart(); st.rerun()
    st.stop()

# -------------------- GAME HUD --------------------
scene=SCENES[st.session_state.scene]
chapters=list(SCENES.keys())
progress_index=chapters.index(st.session_state.scene)+1
st.progress(progress_index/len(chapters))
left,right=st.columns([3,1])
with left: st.markdown(f'<div class="mono">PENJELAJAH: {html.escape(st.session_state.player.upper())} · {scene["chapter"]}</div>',unsafe_allow_html=True)
with right: st.markdown(f'<div class="mono" style="text-align:right">✦ {st.session_state.score} PTS</div>',unsafe_allow_html=True)
st.write("")
st.markdown(f'<div class="eyebrow">{scene["place"].upper()}</div>',unsafe_allow_html=True)
st.markdown(f"## {scene['icon']}  {scene['title']}")
st.markdown(f'<div class="panel"><p class="story">{scene["text"].replace(chr(10)+chr(10), "<br><br>")}</p></div>',unsafe_allow_html=True)

if "last_response" in st.session_state and st.session_state.last_response:
    st.info(st.session_state.last_response)
    del st.session_state["last_response"]

# Inventory and stats in expandable drawer
with st.expander("🎒 Tas perjalanan & catatan karakter"):
    c1,c2=st.columns(2)
    with c1:
        st.markdown("**Benda yang ditemukan**")
        if st.session_state["items"]:
            for item in st.session_state["items"]: st.write(f"• {item}")
        else: st.caption("Belum ada benda.")
    with c2:
        st.markdown("**Kemampuan yang terkumpul**")
        for key,label in [("courage","Keberanian"),("observation","Pengamatan"),("focus","Ketelitian"),("curiosity","Rasa ingin tahu"),("wisdom","Kebijaksanaan")]:
            st.caption(f"{label}: {st.session_state.stats[key]}")

# Hidden clue exploration
with st.expander("🔎 Periksa sekitar — mungkin ada sesuatu yang terlewat"):
    st.write("Tidak semua petunjuk berada tepat di depan mata. Luangkan waktu untuk mengamati.")
    if st.session_state.scene not in st.session_state.found_hidden:
        if st.button("Cari petunjuk tersembunyi",key=f"hidden_{st.session_state.scene}"):
            st.session_state.found_hidden.append(st.session_state.scene)
            log_event("hidden_clue_found", st.session_state.scene, scene.get("hidden", ""))
            play_click_sound()
            st.session_state.stats["clue"]+=1
            st.session_state.score+=25
            add_item(scene.get("item","Fragmen misterius"))
            st.success("Kamu menemukan: "+scene["hidden"])
            st.rerun()
    else:
        st.success("Petunjuk di tempat ini sudah kamu temukan.")

# Puzzle gate
if scene.get("puzzle"):
    st.markdown("### 🧩 Pecahkan kode")
    st.markdown('<div class="panel"><div class="mono">RADIO FREQUENCY</div><h1 style="text-align:center;letter-spacing:12px">3 · 1 · 4</h1><p style="text-align:center;color:#b9bdd5">Masukkan tiga digit yang kamu dengar.</p></div>',unsafe_allow_html=True)
    code=st.text_input("Kode akses",placeholder="Tiga angka…",max_chars=3,key="cipher_code")
    if st.button("BUKA FREKUENSI",use_container_width=True):
        if code.strip()=="314":
            log_event("puzzle_solved", st.session_state.scene, "Kode radio berhasil")
            play_click_sound()
            st.session_state.code_solved=True
            st.session_state.stats["curiosity"]+=1
            st.session_state.stats["clue"]+=1
            st.session_state.score+=100
            st.success("Frekuensi terbuka. Suara itu berbisik: 'Kamu benar-benar mendengarkan.'")
            time.sleep(.5); st.rerun()
        else:
            log_event("puzzle_failed", st.session_state.scene, "Kode radio belum tepat")
            play_click_sound()
            st.session_state.lives-=1
            st.error("Kode belum tepat. Dengarkan kembali ketukan radio.")
            if st.session_state.lives<=0: st.warning("Sinyal melemah. Kamu masih bisa mencoba lagi dari awal.")
            st.rerun()
    if not st.session_state.code_solved:
        st.caption("Petunjuk: jumlah ketukan yang terdengar adalah 3, lalu 1, lalu 4.")

st.markdown(f"### {scene['prompt']}")
if scene.get("puzzle") and not st.session_state.code_solved:
    st.warning("Selesaikan kode radio untuk melanjutkan.")
else:
    for i,(label,_,_,_) in enumerate(scene["choices"]):
        if st.button(label,key=f"choice_{st.session_state.scene}_{i}",use_container_width=True):
            choose(i); st.rerun()

st.divider()
a,b=st.columns([3,1])
with a: st.caption("THE GAME WE NEVER FINISHED · A MYSTERY ADVENTURE.")
with b:
    if st.button("Mulai ulang",key="restart_game"): play_click_sound(); restart(); st.rerun()
