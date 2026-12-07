# ==================== 1 000+ TA TO'LIQ O'YIN KONTENTI ====================

# 1) 100 TA QUROL-ASLAHA VA ZIRHLAR (GEAR_CATALOG)
GEAR_CATALOG = {
    "wood_sword": {"name": "🗡 Yog'och Qilich (+2 Kuch)", "slot": "weapon", "atk": 2, "hp": 0, "def": 0, "price": 10},
    "leather_armor": {"name": "🦺 Teri Sovut (+2 Jon)", "slot": "armor", "atk": 0, "hp": 2, "def": 1, "price": 10},
    "iron_shield": {"name": "🛡 Temir Qalqon (+3 Himoya)", "slot": "shield", "atk": 0, "hp": 2, "def": 3, "price": 15},
    "steel_blade": {"name": "⚔️ Po'lat Shamshir (+5 Kuch)", "slot": "weapon", "atk": 5, "hp": 0, "def": 0, "price": 20},
    "knight_helm": {"name": "⛑ Ritsar Dubulg'asi (+4 Jon)", "slot": "helmet", "atk": 1, "hp": 4, "def": 1, "price": 18},
    "swift_boots": {"name": "🥾 Chaqqon Etiklar (+2 Kuch)", "slot": "boots", "atk": 2, "hp": 2, "def": 0, "price": 15},
    "ruby_ring": {"name": "💍 Yoqut Uzuk (+3 Kuch)", "slot": "ring", "atk": 3, "hp": 2, "def": 0, "price": 22},
    "jade_amulet": {"name": "📿 Zumrad Tumor (+6 Jon)", "slot": "amulet", "atk": 0, "hp": 6, "def": 2, "price": 25},
}

_materials = [
    "Bronza", "Kumush", "Oltin", "Platina", "Mitril", "Olmos",
    "Ajdaho", "Samoviy", "Qadimiy", "Qirollik", "Zulmat", "Nur"
]
_types = [
    ("weapon", "Qilichi ⚔️", 1, 0, 0),
    ("weapon", "Nayzasi 🔱", 1, 0, 0),
    ("shield", "Qalqoni 🛡", 0, 1, 1),
    ("helmet", "Toji 👑", 0, 1, 0),
    ("armor", "Zirhi 🦺", 0, 2, 1),
    ("boots", "Etigi 🥾", 1, 1, 0),
    ("ring", "Uzugi 💍", 1, 0, 0),
    ("amulet", "Tumori 📿", 0, 2, 0),
]

_idx_g = 1
for _m_i, _mat in enumerate(_materials, 1):
    for _t_i, (_slot, _tname, _a_m, _h_m, _d_m) in enumerate(_types, 1):
        if len(GEAR_CATALOG) >= 100:
            break
        _gid = f"gear_{_idx_g}"
        _atk = _a_m * (_m_i + 1)
        _hp = _h_m * (_m_i + 2)
        _dfn = _d_m * _m_i
        _price = 12 + _m_i * 4 + _t_i
        GEAR_CATALOG[_gid] = {
            "name": f"{_mat} {_tname} (+{_atk}🩸/+{_hp}💧/+{_dfn}🛡)",
            "slot": _slot,
            "atk": _atk,
            "hp": _hp,
            "def": _dfn,
            "price": _price,
        }
        _idx_g += 1


# 2) 500 TA KVEST VA YUTUQLAR (QUESTS_500)
_q_cats = [
    ("battles", "Jang G'alabasi", "Arenada yoki Sahroda {n} ta g'alaba qozoning"),
    ("desert_steps", "Sahro Sayyohi", "Sahroda {n} ta qadam tashlang"),
    ("res_gathered", "Mehnatkash Xazinabon", "Resurslar bo'limidan {n} marta hosil yig'ing"),
    ("war_actions", "Saroy Himoyachisi", "Saroylar Jangida {n} marta qatnashing"),
    ("trades", "Buyuk Savdogar", "Ipak Yo'lida {n} marta savdo qiling"),
]

QUESTS_500 = []
for _q_num in range(1, 501):
    _cat_key, _cat_title, _desc_tpl = _q_cats[(_q_num - 1) % len(_q_cats)]
    _tier = (_q_num - 1) // len(_q_cats) + 1
    _target = _tier * 2
    _dia_rew = 5 + (_tier % 25) * 2
    _crys_rew = 3 + (_tier % 15)
    QUESTS_500.append({
        "id": _q_num,
        "stat": _cat_key,
        "title": f"#{_q_num} {_cat_title} ({_tier}-daraja)",
        "desc": _desc_tpl.format(n=_target),
        "target": _target,
        "dia": _dia_rew,
        "crys": _crys_rew,
    })


# 3) 250 TA NOYOB ARTEFAKT VA XAZINALAR (ARTIFACTS_250)
_art_prefixes = [
    "Qadimiy", "Sehirli", "Oltin", "Sirli", "Samoviy",
    "Qumli", "Olovli", "Muzli", "Qirollik", "Muqaddas"
]
_art_nouns = [
    "Ko'za 🏺", "Xarita 🗺", "Tanga 🪙", "Qadah 🏆", "Kalit 🗝",
    "Tosh 💎", "Bitik 📜", "Chiroq 🪔", "Kompas 🧭", "Soat ⏳",
    "Marvarid 🦪", "Pat 🪶", "Zanjir ⛓", "Ko'zgu 🪞", "Quti 🧰",
    "Toj 👑", "Muhr 🔏", "Nay 🪈", "Shisha 🧪", "Yulduz 🌟",
    "Qanot 🪽", "G'ildirak ☸️", "O'q 🏹", "Soya 👤", "Alanga 🔥"
]

ARTIFACTS_250 = [
    f"{_art_prefixes[i // 25]} {_art_nouns[i % 25]} (#{i + 1})"
    for i in range(250)
]


# 4) HAR XIL SARGUZASHT YO'NALISHLARI VA 240 TA TURLI HODISALAR
ADVENTURE_ZONES = {
    "forest": {
        "title": "🌲 Qadimiy O'rmon",
        "will": 1,
        "crys": (5, 10),
        "dia": (3, 7),
        "risk_hp": 1,
        "art_chance": 15,
    },
    "ruins": {
        "title": "🏚 Yovuzlar Xarobasi",
        "will": 2,
        "crys": (12, 20),
        "dia": (8, 14),
        "risk_hp": 2,
        "art_chance": 25,
    },
    "dragon": {
        "title": "🐉 Ajdarho G'ori",
        "will": 3,
        "crys": (22, 35),
        "dia": (15, 25),
        "risk_hp": 4,
        "art_chance": 40,
    },
    "sunken_temple": {
        "title": "🌊 Cho'kkan Ma'bad",
        "will": 2,
        "crys": (14, 24),
        "dia": (10, 18),
        "risk_hp": 3,
        "art_chance": 30,
    },
    "sky_citadel": {
        "title": "☁️ Bulutlar Qal'asi",
        "will": 3,
        "crys": (25, 40),
        "dia": (18, 30),
        "risk_hp": 4,
        "art_chance": 45,
    },
    "cursed_crypt": {
        "title": "💀 La'natlangan Maqbara",
        "will": 4,
        "crys": (35, 55),
        "dia": (25, 42),
        "risk_hp": 6,
        "art_chance": 60,
    },
}

_ev_places = [
    "Oltin Voha", "Qadimiy Kutubxona", "Zulmat G'ori", "Bulutlar Cho'qqisi",
    "Sirli Karvonsaroy", "Sharq Bozori", "Tosh Qal'a", "Yashirin Vodiy",
    "Sehirli O'rmon", "Koinot Darvozasi", "Marjon Sohili", "Muzlik Dara",
    "Olovli Krater", "Abadiyat Bog'i", "Tumanli Ko'prik", "Sulton Xazinasi"
]

_ev_scenarios = [
    ("yashirin oltin sandiqni ochdingiz", "diamonds", 7, "✨ Omadli topilma!"),
    ("qadimiy kristall g'origa duch keldingiz", "crystals", 10, "💎 Charaqlagan kristallar!"),
    ("tog' ustalari bilan granit almashdingiz", "granite", 14, "🪨 Qurilish uchun zo'r zaxira!"),
    ("savdo karvonini qaroqchilardan qutqardingiz", "gold", 65, "🛡 Qahramonlik mukofoti!"),
    ("donishmand cholning sirli duosini oldingiz", "diamonds", 10, "🧙🏻‍♂ Ruhiy quvvat!"),
    ("yo'qolgan xazina xaritasini topdingiz", "crystals", 13, "🗺 Yangi yo'l ochildi!"),
    ("qadimiy obelisk sirini yechdingiz", "granite", 18, "🏛 Qadimiy bilim!"),
    ("shifobaxsh buloqdan kuch oldingiz", "gold", 80, "💧 Tanangiz tetiklashdi!"),
    ("sulton elchisining maxsus sovg'asiga ega bo'ldingiz", "diamonds", 14, "👑 Qirollik marhamati!"),
    ("yulduz toshlari yomg'iriga guvoh bo'ldingiz", "crystals", 16, "🌠 Samoviy ne'mat!"),
    ("afsonaviy sarkarda qabrini ziyorat qildingiz", "granite", 22, "⚔️ Ajdodlar ruhi qo'lladi!"),
    ("sharq savdogarlari bilan foydali bitim tuzdingiz", "gold", 95, "🐫 Savdo barakasi!"),
    ("sirli portal ortidagi xonaga kirdingiz", "diamonds", 16, "🌀 Vaqt va makon siri!"),
    ("ajdarho qo'riqlayotgan xazinadan ulush oldingiz", "crystals", 20, "🐉 Jasorat mukofoti!"),
    ("amirlikning maxfiy omborini topdingiz", "granite", 26, "🏰 Buyuk kashfiyot!"),
]

EVENTS_150 = []
for _e_i in range(240):
    _pl = _ev_places[_e_i % len(_ev_places)]
    _act_txt, _field, _amt, _mood = _ev_scenarios[_e_i % len(_ev_scenarios)]
    EVENTS_150.append({
        "id": _e_i + 1,
        "text": f"📜 <b>[Sarguzasht #{_e_i + 1}]</b> <b>{_pl}</b> hududida {_act_txt}! <i>{_mood}</i>",
        "field": _field,
        "amount": _amt + (_e_i % 6),
    })
