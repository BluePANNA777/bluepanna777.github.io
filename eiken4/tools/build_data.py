#!/usr/bin/env python3
"""eiken4/data/*.csv と reading.js を読みこんで、eiken4/index.html の中の単語・熟語・長文データを入れかえる。

使い方（リポジトリのいちばん上で）:
    python3 eiken4/tools/build_data.py

index.html の「// @@VOCAB_START」から「// @@VOCAB_END」までが自動で書きかわります。
"""
import csv
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"

# 9さい向けに合わないので入れない単語（暴力・たばこ・恋愛・商品名）
EXCLUDE = {"war", "kill", "spy", "fight", "smoke", "smoking", "girlfriend", "boyfriend", "coke", "fat", "max"}  # fat：子どもが きずつくかも / max：名前で まぎらわしい

# カードやリスニングで使う絵文字（ない単語は品詞のマークを出す）
EMOJI = {
    "apple": "🍎", "banana": "🍌", "bread": "🍞", "milk": "🥛", "egg": "🥚", "cake": "🍰", "cheesecake": "🍰",
    "dog": "🐶", "cat": "🐱", "bird": "🐦", "fish": "🐟", "horse": "🐴", "cow": "🐮", "pig": "🐷", "rabbit": "🐰",
    "sheep": "🐑", "monkey": "🐵", "lion": "🦁", "tiger": "🐯", "elephant": "🐘", "bear": "🐻", "frog": "🐸",
    "snake": "🐍", "mouse": "🐭", "rat": "🐀", "bee": "🐝", "butterfly": "🦋", "turkey": "🦃", "pet": "🐹",
    "book": "📕", "library": "📚", "school": "🏫", "hospital": "🏥", "park": "🏞️", "station": "🚉", "house": "🏠",
    "doghouse": "🛖", "train": "🚃", "bus": "🚌", "bike": "🚲", "bicycle": "🚲", "airplane": "✈️", "plane": "✈️",
    "car": "🚗", "taxi": "🚕", "truck": "🚚", "ship": "🚢", "boat": "⛵", "subway": "🚇", "jet": "🛩️",
    "rain": "☔", "rainy": "☔", "snow": "⛄", "snowy": "⛄", "sun": "☀️", "sunny": "☀️", "sunshine": "🌞",
    "cloud": "☁️", "cloudy": "☁️", "wind": "🌬️", "windy": "🌬️", "foggy": "🌫️", "moon": "🌙", "star": "⭐", "sky": "🌤️",
    "spring": "🌸", "summer": "🌻", "autumn": "🍁", "winter": "❄️",
    "birthday": "🎂", "music": "🎵", "piano": "🎹", "guitar": "🎸", "violin": "🎻", "trumpet": "🎺", "drum": "🥁",
    "soccer": "⚽", "baseball": "⚾", "tennis": "🎾", "basketball": "🏀", "volleyball": "🏐", "football": "🏈",
    "softball": "🥎", "racket": "🏸", "swim": "🏊", "swimming": "🏊", "swimming pool": "🏊", "pool": "🏊",
    "run": "🏃", "running": "🏃", "jogging": "🏃", "sing": "🎤", "singing": "🎤", "singer": "🎤", "cook": "🍳",
    "cooking": "🍳", "kitchen": "🍳", "sleep": "😴", "sleepy": "😴", "write": "✍️", "writing": "✍️",
    "pencil": "✏️", "pen": "🖊️", "camera": "📷", "letter": "✉️", "doctor": "🧑‍⚕️", "nurse": "🧑‍⚕️",
    "teacher": "🧑‍🏫", "student": "🧑‍🎓", "scientist": "🧑‍🔬", "engineer": "🧑‍🔧", "farmer": "🧑‍🌾",
    "morning": "🌅", "night": "🌙", "evening": "🌆", "clock": "🕰️", "phone": "📱", "telephone": "☎️",
    "smartphone": "📱", "mobile phone": "📱", "computer": "💻", "tv": "📺", "television": "📺", "movie": "🎬",
    "cinema": "🎬", "theater": "🎭", "game": "🎮", "ball": "🏐", "tree": "🌳", "flower": "🌷", "rose": "🌹",
    "leaf": "🍃", "mountain": "⛰️", "hill": "⛰️", "river": "🏞️", "sea": "🌊", "beach": "🏖️", "island": "🏝️",
    "lake": "🏞️", "fire": "🔥", "water": "💧", "ice": "🧊", "chocolate": "🍫", "cookie": "🍪", "biscuit": "🍪",
    "candy": "🍬", "pizza": "🍕", "hamburger": "🍔", "burger": "🍔", "sandwich": "🥪", "curry": "🍛", "rice": "🍚",
    "pasta": "🍝", "soup": "🍲", "salad": "🥗", "juice": "🧃", "coffee": "☕", "tea": "🍵", "cheese": "🧀",
    "meat": "🍖", "chicken": "🍗", "beef": "🥩", "corn": "🌽", "potato": "🥔", "tomato": "🍅", "carrot": "🥕",
    "pumpkin": "🎃", "strawberry": "🍓", "grape": "🍇", "orange": "🍊", "lemon": "🍋", "peach": "🍑",
    "cherry": "🍒", "melon": "🍈", "pineapple": "🍍", "fruit": "🍉", "vegetable": "🥦", "ice cream": "🍦",
    "pancake": "🥞", "pie": "🥧", "butter": "🧈", "bean": "🫘", "snack": "🍿", "dessert": "🍮",
    "hat": "👒", "cap": "🧢", "shirt": "👕", "t-shirt": "👕", "shoe": "👟", "sock": "🧦", "dress": "👗",
    "jacket": "🧥", "coat": "🧥", "jeans": "👖", "pants": "👖", "trousers": "👖", "glove": "🧤", "umbrella": "☂️",
    "bag": "👜", "wallet": "👛", "key": "🔑", "money": "💰", "gift": "🎁", "present": "🎁", "party": "🎉",
    "festival": "🏮", "picnic": "🧺", "camp": "⛺", "tent": "⛺", "camping": "🏕️", "map": "🗺️", "ticket": "🎫",
    "robot": "🤖", "kite": "🪁", "toy": "🧸", "box": "📦", "plate": "🍽️", "dish": "🍽️", "fork": "🍴",
    "chopsticks": "🥢", "scissors": "✂️", "bed": "🛏️", "bedroom": "🛏️", "chair": "🪑", "sofa": "🛋️", "couch": "🛋️",
    "door": "🚪", "window": "🪟", "bath": "🛁", "bathroom": "🛁", "shower": "🚿", "toilet": "🚽", "soap": "🧼",
    "family": "👪", "baby": "👶", "boy": "👦", "girl": "👧", "man": "👨", "woman": "👩", "mother": "👩",
    "father": "👨", "mom": "👩", "dad": "👨", "grandma": "👵", "grandmother": "👵", "grandfather": "👴",
    "grandpa": "👴", "king": "👑", "prince": "🤴", "princess": "👸", "heart": "❤️", "eye": "👁️", "ear": "👂",
    "nose": "👃", "mouth": "👄", "hand": "✋", "foot": "🦶", "leg": "🦵", "arm": "💪", "tooth": "🦷", "hair": "💇",
    "happy": "😊", "sad": "😢", "angry": "😠", "hungry": "😋", "tired": "😪", "sick": "🤒", "fever": "🤒",
    "headache": "🤕", "laugh": "😆", "smile": "😊", "cry": "😭", "surprised": "😲",
    "art": "🎨", "paint": "🎨", "paintbrush": "🖌️", "math": "🔢", "science": "🔬", "english": "🔤",
    "homework": "📝", "test": "📝", "exam": "📝", "calendar": "📅", "zoo": "🦒", "aquarium": "🐠",
    "museum": "🏛️", "temple": "🛕", "church": "⛪", "bank": "🏦", "hotel": "🏨", "restaurant": "🍽️", "cafe": "☕",
    "store": "🏪", "shop": "🏪", "supermarket": "🛒", "shopping": "🛍️", "city": "🏙️", "town": "🏘️",
    "village": "🏡", "farm": "🚜", "airport": "🛫", "bridge": "🌉", "tower": "🗼", "stadium": "🏟️",
    "gym": "🏋️", "garden": "🏡", "world": "🌏", "japan": "🗾", "bell": "🔔", "flag": "🚩", "newspaper": "📰",
    "magazine": "📖", "dictionary": "📖", "notebook": "📓", "textbook": "📘", "ruler": "📏", "ghost": "👻",
    "idea": "💡", "dance": "💃", "dancing": "💃", "skiing": "⛷️", "hiking": "🥾", "fishing": "🎣", "surf": "🏄",
    "travel": "🧳", "trip": "🧳", "vacation": "🏖️", "photo": "📸", "picture": "🖼️", "painting": "🖼️",
    "email": "📧", "mail": "📬", "internet": "🌐", "medicine": "💊", "bottle": "🧴", "contest": "🏆",
    "sport": "🏅", "sports": "🏅", "concert": "🎶", "song": "🎵", "comic": "📚", "cartoon": "📺",
    "monday": "📅", "tuesday": "📅", "wednesday": "📅", "thursday": "📅", "friday": "📅", "saturday": "📅",
    "sunday": "📅", "january": "🗓️", "february": "🗓️", "march": "🗓️", "april": "🗓️",
    "june": "🗓️", "july": "🗓️", "august": "🗓️", "september": "🗓️", "october": "🗓️", "november": "🗓️",
    "december": "🗓️", "one": "1️⃣", "two": "2️⃣", "three": "3️⃣", "four": "4️⃣", "five": "5️⃣", "six": "6️⃣",
    "seven": "7️⃣", "eight": "8️⃣", "nine": "9️⃣", "ten": "🔟", "uniform": "🥋", "stamp": "📮", "apron": "🧑‍🍳",
}

# 1つの英単語に 曜日・月 など同じ絵文字が多いものは、リスニングで出さない
LISTEN_NG = {"📅", "🗓️"}


def main():
    words, idioms = [], []
    skipped = []
    with open(ROOT / "data" / "words.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            w = r["word"].strip()
            if w.lower() in EXCLUDE:
                skipped.append(w)
                continue
            emo = EMOJI.get(w.lower(), "")
            words.append([w, r["meaning_ja"].strip(), r["part_of_speech"].strip(), r["level"].strip(),
                          r["example_en"].strip(), r["example_ja"].strip(), emo])
    with open(ROOT / "data" / "idioms.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            idioms.append([r["phrase"].strip(), r["meaning_ja"].strip(), r["example_en"].strip(), r["example_ja"].strip()])

    dump = lambda rows: "[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in rows) + "\n]"
    block = ("// @@VOCAB_START（tools/build_data.py が自動で作ります。ここは手で書きかえないでください）\n"
             "// たんご: [英語, いみ, 品詞, 級, 例文, 例文のいみ, 絵文字]\n"
             f"const WORD_ROWS = {dump(words)};\n"
             "// じゅくご: [英語, いみ, 例文, 例文のいみ]\n"
             f"const IDIOM_ROWS = {dump(idioms)};\n"
             f"const LISTEN_NG = {json.dumps(sorted(LISTEN_NG), ensure_ascii=False)};\n"
             "// @@VOCAB_END")
    html = HTML.read_text(encoding="utf-8")
    new, n = re.subn(r"// @@VOCAB_START.*?// @@VOCAB_END", lambda m: block, html, flags=re.S)
    if n != 1:
        raise SystemExit("index.html に @@VOCAB_START / @@VOCAB_END が見つかりません")
    # 長文（ボスせん）: data/reading.js をそのまま入れる
    reading = (ROOT / "data" / "reading.js").read_text(encoding="utf-8").strip()
    rblock = "// @@READING_START（tools/build_data.py が data/reading.js から自動で入れます）\n" + reading + "\n// @@READING_END"
    new, n = re.subn(r"// @@READING_START.*?// @@READING_END", lambda m: rblock, new, flags=re.S)
    if n != 1:
        raise SystemExit("index.html に @@READING_START / @@READING_END が見つかりません")
    HTML.write_text(new, encoding="utf-8")
    print(f"たんご {len(words)} 語（{sum(1 for w in words if w[3]=='5')} 5級 / {sum(1 for w in words if w[3]=='4')} 4級）, "
          f"じゅくご {len(idioms)} 個, 絵文字つき {sum(1 for w in words if w[6])} 語")
    print("のぞいた単語:", ", ".join(skipped))


if __name__ == "__main__":
    main()
