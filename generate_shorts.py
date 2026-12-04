from __future__ import annotations

import asyncio
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from textwrap import wrap

import edge_tts
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
WORK = ROOT / "work"
W, H = 1080, 1920
VOICE = "hi-IN-SwaraNeural"
FONT = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"

# Original, age-appropriate Hindi scripts. No scary or graphic content.
VIDEOS = [
    {
        "category": "कहानी",
        "title": "छोटी चींटी की बड़ी सीख",
        "narration": "एक बगीचे में एक छोटी चींटी रहती थी। एक दिन उसे रास्ते में अनाज का दाना मिला। दाना उसके लिए बड़ा था, फिर भी उसने हार नहीं मानी। वह थोड़ा आगे बढ़ी, आराम किया और फिर कोशिश की। आखिरकार वह दाना अपने घर तक ले गई। सीख यह है कि धैर्य और लगातार कोशिश से मुश्किल काम भी आसान हो सकता है।",
        "scenes": [
            ("एक सुंदर बगीचा", "जहाँ रहती थी एक छोटी चींटी"),
            ("मिला अनाज का दाना", "दाना चींटी के लिए बहुत बड़ा था"),
            ("धीरे-धीरे कोशिश", "थोड़ा चलो, आराम करो, फिर कोशिश करो"),
            ("मंज़िल मिल गई!", "सीख: धैर्य से काम आसान होता है"),
        ],
    },
    {
        "category": "ABC और सीखना",
        "title": "आज सीखें तीन रंग",
        "narration": "आज हम तीन प्यारे रंग सीखेंगे। पहला है लाल, जैसे टमाटर। दूसरा है पीला, जैसे केला। तीसरा है हरा, जैसे पत्ते। चलो एक बार फिर बोलें—लाल, पीला और हरा। अपने आसपास इन रंगों वाली चीज़ें ढूँढना बहुत मज़ेदार है।",
        "scenes": [
            ("रंगों का समय!", "आज सीखेंगे तीन प्यारे रंग"),
            ("लाल रंग", "टमाटर जैसा लाल"),
            ("पीला रंग", "पके केले जैसा पीला"),
            ("हरा रंग", "पेड़ के पत्तों जैसा हरा"),
        ],
    },
    {
        "category": "जानवरों की दुनिया",
        "title": "हाथी और उसकी सूँड़",
        "narration": "हाथी एक बड़ा और समझदार जानवर है। उसकी लंबी सूँड़ बहुत काम आती है। वह सूँड़ से पानी पी सकता है, चीज़ें उठा सकता है और अपने शरीर पर पानी डाल सकता है। हाथी परिवार के साथ रहना पसंद करते हैं। हमें सभी जानवरों के साथ दया और सम्मान से पेश आना चाहिए।",
        "scenes": [
            ("मिलिए हाथी से", "एक बड़ा और प्यारा जानवर"),
            ("लंबी सूँड़", "पानी पीने और चीज़ें उठाने में मदद"),
            ("पानी की मस्ती", "हाथी सूँड़ से पानी छिड़क सकता है"),
            ("याद रखें", "जानवरों के साथ दया रखें"),
        ],
    },
    {
        "category": "मज़ेदार ज्ञान",
        "title": "इंद्रधनुष कैसे बनता है?",
        "narration": "क्या आपने बारिश के बाद आसमान में इंद्रधनुष देखा है? जब सूरज की रोशनी पानी की छोटी-छोटी बूँदों से गुजरती है, तो रोशनी अलग-अलग रंगों में दिखाई दे सकती है। इसी से हमें सुंदर इंद्रधनुष दिखता है। प्रकृति सचमुच कमाल की है!",
        "scenes": [
            ("आसमान में रंग!", "क्या आपने इंद्रधनुष देखा है?"),
            ("बारिश की बूँदें", "हवा में पानी की छोटी बूँदें"),
            ("सूरज की रोशनी", "रोशनी बूँदों से गुजरती है"),
            ("सुंदर इंद्रधनुष", "प्रकृति के रंग कितने प्यारे हैं"),
        ],
    },
    {
        "category": "कहानी",
        "title": "मिल-जुलकर काम",
        "narration": "एक पेड़ पर दो छोटी चिड़ियाँ रहती थीं। तेज़ हवा के बाद उनका घोंसला थोड़ा बिखर गया। एक चिड़िया तिनके लाई और दूसरी उन्हें सही जगह रखने लगी। दोनों ने मिलकर घोंसला फिर से सजा लिया। सीख यह है कि मिल-जुलकर काम करने से काम आसान और मज़ेदार बन जाता है।",
        "scenes": [
            ("दो प्यारी चिड़ियाँ", "एक पेड़ पर उनका छोटा घर"),
            ("हवा चली", "घोंसले के कुछ तिनके बिखर गए"),
            ("मिलकर मदद", "एक तिनके लाई, दूसरी सजाने लगी"),
            ("घर फिर तैयार", "सीख: साथ मिलकर काम करें"),
        ],
    },
    {
        "category": "ABC और सीखना",
        "title": "गिनती सीखें 1 से 5",
        "narration": "चलो आज एक से पाँच तक गिनती सीखें। एक सूरज, दो आँखें, तीन रंगीन गेंदें, चार पहिए और पाँच उँगलियाँ। अब मेरे साथ बोलो—एक, दो, तीन, चार, पाँच। रोज़ थोड़ी-थोड़ी प्रैक्टिस करने से गिनती याद हो जाती है।",
        "scenes": [
            ("गिनती का खेल", "आज सीखेंगे एक से पाँच"),
            ("1 और 2", "एक सूरज, दो आँखें"),
            ("3 और 4", "तीन गेंदें, चार पहिए"),
            ("5!", "पाँच उँगलियाँ — शाबाश!"),
        ],
    },
    {
        "category": "जानवरों की दुनिया",
        "title": "मधुमक्खी का काम",
        "narration": "मधुमक्खियाँ फूलों पर जाती हैं और रस इकट्ठा करती हैं। फूलों पर जाते समय वे पराग को एक फूल से दूसरे फूल तक पहुँचाने में भी मदद करती हैं। इस प्रक्रिया को परागण कहते हैं। इससे कई पौधों को फल और बीज बनाने में मदद मिलती है। इसलिए मधुमक्खियाँ प्रकृति के लिए बहुत उपयोगी हैं।",
        "scenes": [
            ("नन्ही मधुमक्खी", "फूलों के पास उड़ती हुई"),
            ("फूलों से रस", "मधुमक्खी रस इकट्ठा करती है"),
            ("परागण", "फूलों को पराग पहुँचाने में मदद"),
            ("प्रकृति की दोस्त", "मधुमक्खियाँ बहुत उपयोगी हैं"),
        ],
    },
    {
        "category": "मज़ेदार ज्ञान",
        "title": "पेड़ हमारे दोस्त",
        "narration": "पेड़ हमें कई तरह से मदद करते हैं। वे हवा को बेहतर बनाने में योगदान देते हैं, छाया देते हैं और कई पक्षियों तथा जानवरों को घर देते हैं। कुछ पेड़ों से हमें फल भी मिलते हैं। चलो पौधों की देखभाल करें और पेड़ों को सुरक्षित रखें।",
        "scenes": [
            ("पेड़ हमारे दोस्त", "प्रकृति का अनमोल उपहार"),
            ("ठंडी छाया", "धूप में आराम देती है"),
            ("पक्षियों का घर", "कई जीव पेड़ों पर रहते हैं"),
            ("चलो देखभाल करें", "पौधे लगाएँ और पानी दें"),
        ],
    },
]

def font(size):
    return ImageFont.truetype(FONT, size=size)

def centered(draw, text, y, fnt, color):
    box = draw.textbbox((0, 0), text, font=fnt)
    x = (W - (box[2] - box[0])) // 2
    draw.text((x, y), text, font=fnt, fill=color)

def make_scene(category, heading, body, index, path):
    palettes = [
        ((24, 58, 99), (60, 141, 173)),
        ((87, 58, 122), (209, 107, 165)),
        ((30, 102, 85), (139, 191, 101)),
        ((163, 78, 50), (229, 168, 75)),
    ]
    c1, c2 = palettes[index % len(palettes)]
    img = Image.new("RGB", (W, H))
    pix = img.load()
    for y in range(H):
        t = y / (H - 1)
        col = tuple(int(c1[k] * (1-t) + c2[k] * t) for k in range(3))
        for x in range(W):
            pix[x, y] = col
    d = ImageDraw.Draw(img)
    d.ellipse((70, 240, 250, 420), fill="#FFFFFF")
    d.ellipse((830, 330, 1010, 510), fill="#FFE8A3")
    d.rounded_rectangle((65, 570, 1015, 1420), radius=55,
                        fill="#FFF9E9", outline="#FFFFFF", width=8)
    d.rounded_rectangle((105, 110, 975, 230), radius=45, fill="#FFFFFF")
    centered(d, category, 140, font(54), "#26324A")
    centered(d, heading, 720, font(72), "#24314A")
    lines = []
    for part in body.split("\n"):
        lines.extend(wrap(part, width=22) or [""])
    y = 930
    for line in lines[:5]:
        centered(d, line, y, font(54), "#26324A")
        y += 100
    centered(d, "सीखें • सोचें • मुस्कुराएँ", 1530, font(43), "#FFFFFF")
    centered(d, f"{index + 1}/4", 1740, font(38), "#FFFFFF")
    img.save(path)

async def make_voice(text, target):
    await edge_tts.Communicate(text, VOICE, rate="+0%").save(str(target))

def build_video(video, number, date_key):
    folder = WORK / f"short_{number}"
    folder.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    images = []
    for i, (heading, body) in enumerate(video["scenes"]):
        p = folder / f"scene_{i:02d}.png"
        make_scene(video["category"], heading, body, i, p)
        images.append(p)

    audio = folder / "voice.mp3"
    asyncio.run(make_voice(video["narration"], audio))
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(audio)],
        check=True, capture_output=True, text=True)
    duration = max(12.0, float(probe.stdout.strip()) + 1.0)
    per_scene = duration / len(images)
    concat = folder / "scenes.txt"
    with concat.open("w", encoding="utf-8") as f:
        for p in images:
            f.write(f"file '{p.as_posix()}'\n")
            f.write(f"duration {per_scene:.3f}\n")
        f.write(f"file '{images[-1].as_posix()}'\n")

    safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in video["title"])
    target = OUT / f"{date_key}_short_{number}_{safe}.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat), "-i", str(audio),
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,"
               "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        "-movflags", "+faststart", str(target)
    ], check=True)
    print(f"Created {target}")

def main():
    now = datetime.now(timezone.utc)
    date_key = now.strftime("%Y%m%d")
    if os.getenv("GITHUB_EVENT_NAME") == "schedule":
        slot = 0 if now.hour < 8 else 1
        indices = [(now.timetuple().tm_yday * 2 + slot) % len(VIDEOS)]
    else:
        start = (now.timetuple().tm_yday * 2) % len(VIDEOS)
        indices = [start, (start + 1) % len(VIDEOS)]
    for number, idx in enumerate(indices, start=1):
        build_video(VIDEOS[idx], number, date_key)

if __name__ == "__main__":
    main()
