# -*- coding: utf-8 -*-
"""
v2 Configuration for /kartun-3d: "Ketahuan Nyontek Saat Ujian"
Preserves exact VO cue timings while chunking subtitles into 1-4 words
and enforcing <=60% head-height framing + camera motion on every shot.
"""

WIDTH = 1080
HEIGHT = 1920
import os
SS_SCALE = float(os.environ.get("KACAURUS_SS", "2.0"))  # supersampling (2.0 = 2160x3840 -> 1080x1920)
RENDER_W = int(WIDTH * SS_SCALE)
RENDER_H = int(HEIGHT * SS_SCALE)
FPS = 30
VO_DURATION_SEC = 75.964
TOTAL_DURATION_SEC = 78.5
TOTAL_FRAMES = int(round(TOTAL_DURATION_SEC * FPS))  # 2355 frames
VO_END_FRAME = int(round(VO_DURATION_SEC * FPS))     # 2279 frames




# ---------------------------------------------------------------------------
# Path RELATIF terhadap folder project (tidak ada path sandbox lagi)
# ---------------------------------------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
VO_PATH = os.path.join(ROOT, "public", "audio", "vo.mp3")
MIX_WAV_PATH = os.path.join(ROOT, "public", "audio", "mix.wav")
FONT_DIR = os.path.join(ROOT, "public", "fonts")


def _font(*names):
    """Ambil font pertama yang ada di public/fonts (taruh Oswald-Bold.ttf di sana untuk tipografi final)."""
    for n in names:
        p = os.path.join(FONT_DIR, n)
        if os.path.exists(p):
            return p
    return os.path.join(FONT_DIR, names[-1])


FONT_SUB = _font("Oswald-Bold.ttf", "Inter-ExtraBold.otf")
FONT_TITLE = _font("Oswald-Bold.ttf", "Inter-Black.otf")
FONT_BODY = _font("Oswald-SemiBold.ttf", "Inter-ExtraBold.otf")
FONT_SEMI = _font("Oswald-Medium.ttf", "Inter-SemiBold.otf")

OUT_DIR = os.path.join(ROOT, "output")
FRAMES_DIR = os.path.join(OUT_DIR, "frames")
WORKERS = max(1, int(os.environ.get("KACAURUS_WORKERS", os.cpu_count() or 2)))

PALETTE = {
    "wall_cream": (242, 230, 198),
    "wall_green": (46, 125, 91),
    "floor_cream": (232, 220, 192),
    "floor_grout": (210, 196, 162),
    "door_wood": (138, 90, 50),
    "door_frame": (245, 241, 230),
    "sign_blue": (30, 74, 138),
    "poster_red": (229, 57, 53),
    "shirt_white": (248, 248, 242),
    "pants_gray": (138, 143, 150),
    "shoe_black": (28, 28, 30),
    "skin": (217, 154, 91),
    "skin_2": (200, 138, 82),
    "skin_3": (232, 178, 122),
    "hair_black": (22, 22, 24),
    "blush_pink": (242, 160, 160),
    "sweat_blue": (125, 205, 250),
    "teacher_hijab": (156, 74, 47),
    "teacher_blazer": (48, 72, 92),
    "friend_hair": (68, 44, 28),
    "girl_hijab": (245, 245, 240),
    "desk_wood": (182, 128, 76),
    "desk_leg": (70, 75, 82),
    "board_green": (38, 86, 60),
    "board_frame": (150, 102, 58),
    "sky_blue": (168, 216, 234),
    "night_wall": (145, 155, 178),
    "bed_sheet": (90, 130, 175),
    "pillow": (240, 240, 235),
    "sub_white": (255, 255, 255),
    "title_yellow": (255, 217, 61),
    "speaker_gue": (17, 17, 17),
    "speaker_guru": (255, 154, 77),
    "speaker_teman": (77, 166, 255),
    "outline": (48, 38, 32),
}

KEYWORDS_YELLOW = {"NYONTEK", "NYONTEK!", "UJIAN", "UJIAN.", "UJIAN!", "PANIK", "PANIK.", "ALIEN!", "ALIEN", "JENIUS", "INSPIRASI", "INSPIRASI.", "CONTEKAN,"}

# Original exact VO cues (unchanged start/end and exact wording)
RAW_SUBTITLES = [
    {"start": 2,    "end": 96,   "text": "PERNAH NGGAK SIH LU NGALAMIN KEJADIAN PALING MENEGANGKAN DI SEKOLAH?", "speaker": None},
    {"start": 106,  "end": 162,  "text": "BUKAN KARENA DIPANGGIL GURU BK,", "speaker": None},
    {"start": 169,  "end": 259,  "text": "TAPI KARENA KETAHUAN NYONTEK SAAT UJIAN!", "speaker": None},
    {"start": 270,  "end": 350,  "text": "PAGI ITU, SUASANA KELAS MENDADAK TEGANG.", "speaker": None},
    {"start": 355,  "end": 377,  "text": "KENAPA?", "speaker": None},
    {"start": 381,  "end": 442,  "text": "KARENA HARI INI ADALAH HARI UJIAN.", "speaker": None},
    {"start": 448,  "end": 508,  "text": "SEMUA SISWA TERLIHAT SIBUK BELAJAR,", "speaker": None},
    {"start": 513,  "end": 566,  "text": "SEMENTARA GUE CUMA BISA DUDUK SANTAI", "speaker": None},
    {"start": 566,  "end": 660,  "text": "KARENA SEMALAM LEBIH MEMILIH TIDUR DARIPADA BELAJAR.", "speaker": None},
    {"start": 667,  "end": 755,  "text": "SAMPAI AKHIRNYA GURU MASUK DAN MEMBAGIKAN SOAL UJIAN.", "speaker": None},
    {"start": 761,  "end": 839,  "text": "BEGITU MELIHAT SOAL NOMOR SATU, GUE LANGSUNG PANIK.", "speaker": None},
    {"start": 846,  "end": 920,  "text": "DIBACA BERKALI-KALI, TETAP AJA NGGAK NGERTI.", "speaker": None},
    {"start": 928,  "end": 985,  "text": "RASANYA KAYAK LAGI BACA BAHASA ALIEN!", "speaker": None},
    {"start": 992,  "end": 1090, "text": "AKHIRNYA, GUE PUNYA IDE BUAT MELIRIK JAWABAN TEMAN SEBELAH.", "speaker": None},
    {"start": 1097, "end": 1128, "text": "AWALNYA AMAN,", "speaker": None},
    {"start": 1132, "end": 1205, "text": "SATU SOAL BERHASIL, DUA SOAL BERHASIL.", "speaker": None},
    {"start": 1211, "end": 1291, "text": "GUE MULAI MERASA JADI SISWA PALING JENIUS HARI ITU.", "speaker": None},
    {"start": 1300, "end": 1326, "text": "TAPI TIBA-TIBA...", "speaker": None},
    {"start": 1332, "end": 1376, "text": "\"HEI! KAMU LAGI NGAPAIN?!\"", "speaker": "BU GURU"},
    {"start": 1384, "end": 1414, "text": "GUE LANGSUNG KAGET!", "speaker": None},
    {"start": 1418, "end": 1489, "text": "TERNYATA GURU UDAH BERDIRI TEPAT DI BELAKANG GUE.", "speaker": None},
    {"start": 1497, "end": 1554, "text": "DENGAN WAJAH POLOS, GUE LANGSUNG MENJAWAB,", "speaker": None},
    {"start": 1561, "end": 1645, "text": "\"NGGAK NGAPA-NGAPAIN, BU. SAYA CUMA LAGI LIHAT INSPIRASI.\"", "speaker": "GUE"},
    {"start": 1651, "end": 1677, "text": "GURU PUN MENJAWAB,", "speaker": None},
    {"start": 1683, "end": 1732, "text": "\"INSPIRASI KOK LIHAT JAWABAN TEMAN?\"", "speaker": "BU GURU"},
    {"start": 1739, "end": 1806, "text": "SEKETIKA SATU KELAS LANGSUNG KETAWA.", "speaker": None},
    {"start": 1812, "end": 1897, "text": "BELUM SELESAI DIPERMALUKAN, TEMAN SEBELAH GUE MALAH NYELETUK,", "speaker": None},
    {"start": 1904, "end": 2027, "text": "\"BU, KAYAKNYA DIA BUKAN CUMA BUTUH CONTEKAN, TAPI BUTUH LES PRIVAT JUGA!\"", "speaker": "TEMAN SEBELAH"},
    {"start": 2033, "end": 2114, "text": "GUE CUMA BISA DIAM SAMBIL MENATAP KERTAS UJIAN.", "speaker": None},
    {"start": 2120, "end": 2204, "text": "DAN PARAHNYA, SETELAH SEMUA KEJADIAN ITU...", "speaker": None},
    {"start": 2210, "end": 2273, "text": "GUE MASIH BELUM BISA JAWAB NOMOR SATU!", "speaker": None},
]


def build_chunked_subtitles():
    """Split each cue into 1-4 word chunks (<= 22 chars/line) proportionally."""
    chunks = []
    for cue in RAW_SUBTITLES:
        words = cue["text"].split()
        if len(words) <= 4:
            chunks.append(cue)
            continue
        # Group into chunks of 2-4 words, max ~22 chars per chunk
        groups = []
        cur = []
        for w in words:
            test = " ".join(cur + [w])
            if cur and (len(cur) >= 4 or len(test) > 22):
                groups.append(" ".join(cur))
                cur = [w]
            else:
                cur.append(w)
        if cur:
            groups.append(" ".join(cur))

        total_chars = sum(len(g) for g in groups)
        dur = cue["end"] - cue["start"]
        cur_f = cue["start"]
        for i, g in enumerate(groups):
            if i == len(groups) - 1:
                end_f = cue["end"]
            else:
                end_f = cur_f + max(4, round(dur * (len(g) / max(1, total_chars))))
                end_f = min(cue["end"], end_f)
            chunks.append({"start": cur_f, "end": end_f, "text": g, "speaker": cue["speaker"]})
            cur_f = end_f
    return chunks


SUBTITLES = build_chunked_subtitles()

# Revised 23-shot list with strict <=60% head-height framing & camera motion
SHOTS = [
    {"id": "1a", "start": 0,    "end": 106,  "loc": "corridor",  "size": "wide",    "dutch": 0.0,  "desc": "Wide koridor: Ruang 9, BK, jam 07:30, Title Hook"},
    {"id": "1b", "start": 106,  "end": 169,  "loc": "corridor",  "size": "medium",  "dutch": 0.0,  "desc": "Medium Raka di depan pintu BK"},
    {"id": "1c", "start": 169,  "end": 269,  "loc": "corridor",  "size": "mcu",     "dutch": 0.0,  "desc": "Medium close-up Raka dada-ke-atas + poster, dolly-in"},
    {"id": "2a", "start": 269,  "end": 448,  "loc": "classroom", "size": "wide",    "dutch": 0.0,  "desc": "Wide kelas 3x3 meja, papan tulis, kipas berputar"},
    {"id": "2b", "start": 448,  "end": 513,  "loc": "classroom", "size": "medium",  "dutch": 0.0,  "desc": "Medium siswa-siswa tekun belajar"},
    {"id": "2c", "start": 513,  "end": 566,  "loc": "classroom", "size": "mcu",     "dutch": 0.0,  "desc": "Medium close-up Raka duduk santai senyum"},
    {"id": "2d", "start": 566,  "end": 667,  "loc": "bedroom",   "size": "wide",    "dutch": 0.0,  "desc": "Flashback abu-abu: kamar tidur malam 23:30 + Zzz"},
    {"id": "3a", "start": 667,  "end": 761,  "loc": "classroom", "size": "wide",    "dutch": 0.0,  "desc": "Wide kelas: Bu Guru berjalan masuk bagikan soal"},
    {"id": "4a", "start": 761,  "end": 846,  "loc": "desk",      "size": "ots",     "dutch": 3.5,  "desc": "Over-the-shoulder ke kertas soal + Raka panik"},
    {"id": "4b", "start": 846,  "end": 992,  "loc": "desk",      "size": "cu_ecu",  "dutch": 4.0,  "desc": "Cut wajah panik (<=60%) + ECU singkat bahasa alien (<=1.2s)"},
    {"id": "5a", "start": 992,  "end": 1097, "loc": "desk",      "size": "twoshot", "dutch": 0.0,  "desc": "Two-shot Raka melirik Andi + bohlam ide"},
    {"id": "5b", "start": 1097, "end": 1211, "loc": "desk",      "size": "medium",  "dutch": 0.0,  "desc": "Medium dua karakter: Raka menulis sambil melirik"},
    {"id": "5c", "start": 1211, "end": 1300, "loc": "desk",      "size": "mcu",     "dutch": 0.0,  "desc": "Medium close-up Raka senyum bangga jenius"},
    {"id": "6a", "start": 1300, "end": 1332, "loc": "desk",      "size": "medium",  "dutch": 0.0,  "desc": "Medium sosok Bu Guru berdiri di belakang Raka"},
    {"id": "6b", "start": 1332, "end": 1384, "loc": "desk",      "size": "low_med", "dutch": 0.0,  "desc": "Medium low-angle Bu Guru berwibawa menegur"},
    {"id": "6c", "start": 1384, "end": 1497, "loc": "desk",      "size": "twoshot", "dutch": 2.5,  "desc": "Two-shot snap-zoom Raka kaget lompat di kursi"},
    {"id": "7a", "start": 1497, "end": 1651, "loc": "desk",      "size": "cu",      "dutch": 0.0,  "desc": "Close-up wajah polos Raka (<=60% tinggi frame)"},
    {"id": "7b", "start": 1651, "end": 1739, "loc": "desk",      "size": "ots",     "dutch": 0.0,  "desc": "OTS Bu Guru tolak pinggang membalas"},
    {"id": "7c", "start": 1739, "end": 1812, "loc": "classroom", "size": "wide",    "dutch": 0.0,  "desc": "Wide satu kelas tertawa bahu bergoyang"},
    {"id": "7d", "start": 1812, "end": 2033, "loc": "desk",      "size": "twoshot", "dutch": 0.0,  "desc": "Two-shot Andi nyeletuk les privat"},
    {"id": "8a", "start": 2033, "end": 2210, "loc": "desk",      "size": "medium",  "dutch": 0.0,  "desc": "Medium Raka diam lesu menatap kertas"},
    {"id": "8b", "start": 2210, "end": 2279, "loc": "desk",      "size": "medium",  "dutch": 0.0,  "desc": "Medium Raka menatap kertas nomor satu"},
    {"id": "outro", "start": 2279, "end": 2355, "loc": "outro",  "size": "wide",    "dutch": 0.0,  "desc": "Wide kelas zoom lambat + blur + BERSAMBUNG..."},
]
