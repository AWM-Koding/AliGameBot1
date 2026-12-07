from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Saroylar Jangi🛕"), KeyboardButton(text="Sahroga chiqish🏜")],
        [KeyboardButton(text="Mening Lordim🧝‍♂"), KeyboardButton(text="Resurslar🛖")],
        [KeyboardButton(text="Sarguzashtlar🏕"), KeyboardButton(text="Hujum Qilish⚔")],
        [KeyboardButton(text="Portal ochish✡️"), KeyboardButton(text="Kvestlar📜")],
        [KeyboardButton(text="Akademiya🕌"), KeyboardButton(text="Reytinglar🎖")],
        [KeyboardButton(text="Do'kon🏦"), KeyboardButton(text="Xazinaxona🏨")],
        [KeyboardButton(text="Qirollik Saroyi🏰"), KeyboardButton(text="Yer osti dunyosi🌖")],
        [KeyboardButton(text="Oshxona🏪"), KeyboardButton(text="Labaratoriya💉")],
        [KeyboardButton(text="Buyuk Ipak Yo'li🐫"), KeyboardButton(text="Gildiya🕍")],
        [KeyboardButton(text="Binolar🏘"), KeyboardButton(text="Amirliklar haqida🏛")],
        [KeyboardButton(text="Sayoxat⛩")],
    ],
    resize_keyboard=True,
)

lord_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Qo'mondon🤺"), KeyboardButton(text="Qurol-aslaha🎽")],
        [KeyboardButton(text="Qobiliyatlar📚"), KeyboardButton(text="Ko'nikmalar🌟")],
        [KeyboardButton(text="Artefaktlar🏺"), KeyboardButton(text="Avatar🪞")],
        [KeyboardButton(text="Qayta nomlash📝"), KeyboardButton(text="🔙 Asosiy menyu")],
    ],
    resize_keyboard=True,
)
