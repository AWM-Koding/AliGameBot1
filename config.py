from datetime import timedelta, timezone

BOT_TOKEN = "8510874992:AAEnm00AglpiMNMFdLD0jFYKwtHhFKOzP8o"
ADMIN_IDS = [8480810553]  # O'zingizning Telegram ID raqamingizni yozing
DB_NAME = "saroylar_jangi.db"
UZB_TZ = timezone(timedelta(hours=5))
WAR_HOURS = {1, 8, 13, 17, 21}

# 5 TA MARVEL SAROYLARI
PALACES = {
    "asgard": "⚡ Asgard Saroyi",
    "wakanda": "🐆 Vakanda Qirolligi",
    "kamar_taj": "🌀 Kamar-Taj Ibodatxonasi",
    "sokovia": "🦾 Stark Minoralari",
    "titan": "🪐 Titan Imperiyasi",
}

# BARCHA AVATAR, UNVON VA XARITALAR ASL HOLATIDA
AVATARS = {
    "golden_sword": "⚔️ Oltin Qilichli Sarkarda",
    "black_shield": "🛡 Qora Qalqonli Bahodir",
    "blue_sage": "🧙🏻‍♂ Moviy Libosli Hakim",
    "desert_falcon": "🏹 Cho'l Lochini Kamonchisi",
}

ROYAL_RANKS = [
    {"name": "🪖 Oddiy Askar", "req_granite": 0, "tax_dia": 5},
    {"name": "🛡 O'n Boshı", "req_granite": 30, "tax_dia": 12},
    {"name": "⚔️ Yuz Boshı", "req_granite": 80, "tax_dia": 22},
    {"name": "🏅 Ming Boshı", "req_granite": 180, "tax_dia": 35},
    {"name": "👑 Amirlik Noibi", "req_granite": 350, "tax_dia": 55},
]

TITLES = {
    "none": {"name": "Unvonsiz", "spell": "Yo'q"},
    "bronze": {"name": "Bronza Ritsari 🏅", "spell": "Qalqon zarbasi 🟤"},
    "silver": {"name": "Kumush Sarkarda 🏅", "spell": "Muz nayza ❄️"},
    "persia": {"name": "Fors Hukmdori 🏅", "spell": "Olov bo'roni 🔥"},
    "uranus": {"name": "Uran Chempioni 🏅", "spell": "Samoviy nur 👑"},
}

DESERT_MAP = {
    1: ("Karvonsaroy ⛺️", "camp", 0),
    2: ("Ko'hna Quduq ⛲️", "teleport", 0),
    3: ("Qum Chayoni 🦂", "monster", 6),
    4: ("Cho'l Bo'risi 🐺", "monster", 8),
    5: ("Qadimiy Xaroba 🏺 (Xazina)", "loot", 0),
    6: ("Qaroqchi Sardori 🗡", "monster", 11),
    7: ("Tosh Golem 🗿", "monster", 13),
    8: ("Zaharli Ilon 🐍", "monster", 16),
    9: ("Qum Arvohi 👻", "monster", 18),
    10: ("Yovvoyi Qoplon 🐆", "monster", 20),
    11: ("Voha Bulog'i 🌴 (+4 🔋)", "loot", 0),
    12: ("Temir Qalqonli Jangchi 🛡", "monster", 22),
    13: ("Tabib Chodiri 🏥 (+5 ❤️)", "heal", 5),
    14: ("Qora Ritsar ⚔️", "monster", 25),
    15: ("Cho'l Burguti 🦅", "monster", 27),
    16: ("Olovli Salamandra 🔥", "monster", 30),
    17: ("Qadimiy Mumiyo 🧟", "monster", 33),
    18: ("Sehirgar Afsungar 🔮", "monster", 36),
    19: ("Qum Ajdarhosi 🐉", "monster", 39),
    20: ("Zindon Qopqoni 🚧 (20 minut)", "prison", 0),
    21: ("Tog' Devi 👹", "monster", 42),
    22: ("Tungi Qotil 🥷", "monster", 45),
    23: ("Savdogar Karvoni 🐫 (20 kristall)", "loot", 0),
    24: ("Zirhli Fil 🐘", "monster", 48),
    25: ("Qonxo'r G'ul 🧛", "monster", 50),
    26: ("Ustaxona 🛠 (2x bonus)", "loot", 0),
    27: ("Po'lat Golem 🤖", "monster", 53),
    28: ("Bo'ron Ruhi 🌪", "monster", 56),
    29: ("Qora Ajdaho 🐲", "monster", 59),
    30: ("SAHRO HUKMDORI 👑", "monster", 62),
    31: ("Olovli Gigant 🔥", "monster", 66),
    32: ("Qizil Iblis 👺", "monster", 70),
    33: ("Donishmandlar Bog'i (+10 🏆)", "loot", 0),
    34: ("Soyalar Egasi 👤", "monster", 74),
    35: ("Qorong'ulik Ritsari 🌑", "monster", 78),
    36: ("Zaharli Chayon Qiroli 🦂", "monster", 82),
    37: ("Muqaddas Buloq ⚡ (Maksimal iroda 🔋)", "will_full", 0),
    38: ("Tosh Ajdarho 🦎", "monster", 86),
    39: ("Yashirin Xazina (+15 🔑)", "loot", 0),
    40: ("Taqdir Chorrahasi 🔀 (Chap: 41 | O'ng: 50)", "crossroad", 0),
    41: ("Qora Sehrgari 🧙🏻‍♂️", "monster", 90),
    42: ("Bahaybat Maxluq 🦍", "monster", 94),
    43: ("Ruhlar Qo'riqchisi ✨", "monster", 98),
    44: ("Qilich Ustasi 🗡", "monster", 102),
    45: ("Hayot Daryosi 🛤️ (Maksimal jon 💧)", "hp_full", 0),
    46: ("Jahannam Qo'riqchisi 🐐", "monster", 106),
    47: ("O'lim Farishtasi ⚔️", "monster", 110),
    48: ("Qadimiy Titan 🏛", "monster", 115),
    49: ("ZULMAT PODSHOHI 🔥", "monster", 120),
    50: ("FORS QAL'ASI 🏰 (Fors unvoni / +50 💎)", "persia", 0),
    51: ("Xudolar Qotili 🗡", "monster", 125),
    52: ("Muz Qiroli ❄️", "monster", 130),
    53: ("Vaqt Hukmdori ⚡", "monster", 135),
    54: ("Olov Qo'shini 🔥", "monster", 140),
    55: ("Abadiyat Tarozisi ⚖️ (Max jon 💧)", "hp_full", 0),
    56: ("Olovli Qaqnus 🐦‍🔥", "monster", 145),
    57: ("QORA IMPERATOR 👑", "monster", 150),
    58: ("Soyalar Xudosi 💀", "monster", 155),
    59: ("Koinot Yutuvchisi 🪐", "monster", 165),
    60: ("URAN CHO'QQISI 🦅 (Uran unvoni +500 💎)", "uranus", 0),
}
