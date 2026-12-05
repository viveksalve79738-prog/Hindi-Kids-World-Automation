
from __future__ import annotations

import asyncio
import html
import json
import random
import re
import subprocess
from datetime import datetime
from pathlib import Path
from textwrap import wrap

import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
WORK = ROOT / "work"
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)

WIDTH, HEIGHT = 1080, 1920
FPS = 30

VOICES = ["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"]

FONT_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

def get_font(size):
    for path in FONT_PATHS:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

TITLE_FONT = get_font(76)
TEXT_FONT = get_font(54)
SMALL_FONT = get_font(34)

STORIES = [
    {
        "id": "funny_bear",
        "category": "Funny Cartoon",
        "title": "भालू की मजेदार योजना",
        "scenes": [
            "एक दिन भालू ने सोचा कि आज वह जंगल का सबसे तेज धावक बनेगा।",
            "उसने अपने जूते पहने और दौड़ना शुरू किया।",
            "लेकिन जूते इतने बड़े थे कि भालू बार बार फिसलने लगा।",
            "खरगोश हँसकर बोला, पहले जूते तो सही पहन लो दोस्त!",
            "भालू भी हँस पड़ा। उस दिन दौड़ से ज्यादा मजा सबको आया।"
        ]
    },
    {
        "id": "magic_hat",
        "category": "Fantasy",
        "title": "जादुई टोपी का रहस्य",
        "scenes": [
            "मीरा को जंगल में एक चमकती हुई जादुई टोपी मिली।",
            "टोपी पहनते ही उसके सिर पर रंग बिरंगे तारे चमकने लगे।",
            "तभी एक नन्हा ड्रैगन सामने आया और मदद माँगने लगा।",
            "मीरा ने टोपी की मदद से उसके लिए चमकता रास्ता बनाया।",
            "दोनों दोस्त बन गए और खुशी खुशी महल लौट गए।"
        ]
    },
    {
        "id": "rabbit_adventure",
        "category": "Animal Adventure",
        "title": "खरगोश का रोमांचक सफर",
        "scenes": [
            "चीकू खरगोश को नदी के पार एक रहस्यमयी चमक दिखाई दी।",
            "वह अपने दोस्त कछुए के साथ वहाँ जाने निकला।",
            "रास्ते में उन्हें एक छोटी चिड़िया मिली जिसे रास्ता नहीं पता था।",
            "दोनों ने चिड़िया की मदद की और साथ में आगे बढ़े।",
            "चमकती जगह पर उन्हें सुंदर फूलों का बगीचा मिला।"
        ]
    },
    {
        "id": "monkey_comedy",
        "category": "Comedy",
        "title": "बंदर बना शेफ",
        "scenes": [
            "मोंटू बंदर ने आज जंगल में शेफ बनने का फैसला किया।",
            "उसने फल और सब्जियाँ एक बड़े बर्तन में डाल दीं।",
            "फिर गलती से उसमें केले के छिलके भी डाल दिए।",
            "पहला निवाला खाते ही सभी दोस्त हँसने लगे।",
            "मोंटू बोला, अगली बार खाना बनाने की ट्रेनिंग जरूर लूँगा!"
        ]
    },
    {
        "id": "fox_rainbow",
        "category": "Fantasy Adventure",
        "title": "लोमड़ी और इंद्रधनुष",
        "scenes": [
            "नन्ही लोमड़ी को बारिश के बाद आसमान में इंद्रधनुष दिखा।",
            "उसने सोचा कि शायद उसके अंत में खजाना छिपा है।",
            "वह अपने दोस्तों के साथ पहाड़ी की ओर चल पड़ी।",
            "वहाँ उन्हें खजाना नहीं, बल्कि रंग बिरंगे फूल मिले।",
            "लोमड़ी बोली, दोस्तों के साथ सफर ही सबसे बड़ा खजाना है।"
        ]
    },
    {
        "id": "sleepy_lion",
        "category": "Funny Animal",
        "title": "आलसी शेर की कहानी",
        "scenes": [
            "जंगल का शेर आज बहुत आलसी महसूस कर रहा था।",
            "उसने घोषणा की कि आज कोई उसे परेशान नहीं करेगा।",
            "तभी एक नन्हा बंदर ढोल बजाते हुए वहाँ आ पहुँचा।",
            "शेर ने आँखें खोलीं और खुद भी नाचने लगा।",
            "उस दिन जंगल में सबने मिलकर खूब मस्ती की।"
        ]
    },
    {
        "id": "star_dragon",
        "category": "Magical Story",
        "title": "नन्हा ड्रैगन और तारा",
        "scenes": [
            "एक नन्हा ड्रैगन आसमान में चमकता तारा देख रहा था।",
            "उसने अपने पंख फैलाए और तारे के पास उड़ने लगा।",
            "रास्ते में उसे बादलों के पीछे एक छोटी चिड़िया मिली।",
            "ड्रैगन ने चिड़िया को सुरक्षित उसके घोंसले तक पहुँचाया।",
            "दोनों ने रात में चमकते तारों को देखकर खुशी मनाई।"
        ]
    },
    {
        "id": "penguin_dance",
        "category": "Comedy",
        "title": "पेंगुइन का डांस शो",
        "scenes": [
            "पिंटू पेंगुइन ने बर्फ पर डांस शो करने का फैसला किया।",
            "उसने अपने दोस्तों को भी शो में बुलाया।",
            "जैसे ही संगीत शुरू हुआ, पिंटू फिसलकर घूमने लगा।",
            "दोस्तों ने सोचा यह तो शानदार डांस स्टेप है!",
            "सबने मिलकर बर्फ पर मजेदार डांस किया।"
        ]
    }
]

SEARCH_QUERIES = [
    "funny animal cartoon story ideas for children",
    "magical fantasy adventure story ideas for kids",
    "funny cartoon character comedy story ideas",
    "animal friendship adventure story ideas"
]

def search_inspiration():
    query = random.choice(SEARCH_QUERIES)
    print("Searching story inspiration:", query)

    try:
        response = requests.get(
            "https://html.duckduckgo.com/html/",
            params={"q": query},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=12
        )
        response.raise_for_status()

        match = re.search(
            r'class="result__a"[^>]*>(.*?)</a>',
            response.text,
            re.S
        )
        if match:
            title = re.sub(r"<.*?>", "", match.group(1))
            title = html.unescape(title).strip()
            print("Search inspiration found:", title)
            return title

    except Exception as error:
        print("Search unavailable; using original story library:", error)

    return "Original cartoon story ideas"

def choose_story():
    used_file = OUT / "used_stories.json"

    try:
        used = json.loads(used_file.read_text(encoding="utf-8"))
    except Exception:
        used = []

    available = [s for s in STORIES if s["id"] not in used]

    if not available:
        used = []
        available = STORIES[:]

    story = random.choice(available)
    used.append(story["id"])

    used_file.write_text(
        json.dumps(used, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    return story

def draw_character(draw, x, y, kind, color, frame):
    # Simple original cartoon character illustration
    bounce = 18 if frame % 2 else 0
    y += bounce

    if kind == "rabbit":
        draw.ellipse((x-75, y-210, x-25, y-65), fill=color)
        draw.ellipse((x+25, y-210, x+75, y-65), fill=color)
    elif kind == "bear":
        draw.ellipse((x-100, y-155, x-35, y-90), fill=color)
        draw.ellipse((x+35, y-155, x+100, y-90), fill=color)

    draw.ellipse((x-110, y-120, x+110, y+100), fill=color)
    draw.ellipse((x-68, y-35, x-35, y), fill="white")
    draw.ellipse((x+35, y-35, x+68, y), fill="white")
    draw.ellipse((x-54, y-25, x-40, y-5), fill="#222222")
    draw.ellipse((x+42, y-25, x+56, y-5), fill="#222222")
    draw.ellipse((x-18, y+18, x+18, y+43), fill="#49302A")
    draw.arc((x-45, y+25, x+45, y+80), 0, 180, fill="#222222", width=6)

    draw.ellipse((x-90, y+75, x-25, y+140), fill=color)
    draw.ellipse((x+25, y+75, x+90, y+140), fill=color)

def make_scene_image(story, scene_text, index, search_hint):
    image = Image.new("RGB", (WIDTH, HEIGHT), "#77C9F2")
    draw = ImageDraw.Draw(image)

    # Sky gradient
    for y in range(HEIGHT):
        blend = y / HEIGHT
        color = (
            int(95 + 100 * blend),
            int(190 + 35 * blend),
            int(245 - 35 * blend)
        )
        draw.line((0, y, WIDTH, y), fill=color)

    # Clouds and landscape
    draw.ellipse((80, 180, 360, 360), fill="#FFFFFF")
    draw.ellipse((260, 150, 520, 350), fill="#FFFFFF")
    draw.ellipse((700, 220, 980, 410), fill="#FFFFFF")
    draw.rectangle((0, 1380, WIDTH, HEIGHT), fill="#55B86A")
    draw.ellipse((-200, 1250, 650, 1650), fill="#70CF75")
    draw.ellipse((450, 1250, 1300, 1680), fill="#48AA60")

    colors = ["#B87945", "#F4A6C1", "#F5C64D", "#8D7CE8"]
    color = colors[index % len(colors)]
    kinds = ["bear", "rabbit", "bear", "rabbit", "bear"]
    kind = kinds[index % len(kinds)]

    draw_character(draw, WIDTH // 2, 1150, kind, color, index)

    # Story title
    title_box = draw.textbbox((0, 0), story["title"], font=TITLE_FONT)
    title_width = title_box[2] - title_box[0]
    draw.text(
        ((WIDTH-title_width)//2, 95),
        story["title"],
        font=TITLE_FONT,
        fill="#FFFFFF",
        stroke_width=4,
        stroke_fill="#49306A"
    )

    # Scene narration card
    draw.rounded_rectangle(
        (65, 1510, 1015, 1810),
        radius=48,
        fill="#FFFFFF",
        outline="#F7D45A",
        width=8
    )

    lines = wrap(scene_text, width=25)
    y = 1570
    for line in lines[:3]:
        box = draw.textbbox((0, 0), line, font=TEXT_FONT)
        text_width = box[2] - box[0]
        draw.text(
            ((WIDTH-text_width)//2, y),
            line,
            font=TEXT_FONT,
            fill="#28234B"
        )
        y += 78

    draw.text(
        (70, 1850),
        "Hindi Kids Story",
        font=SMALL_FONT,
        fill="#FFFFFF"
    )

    path = WORK / f"scene_{index}.png"
    image.save(path)
    return path



def audio_duration(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True
    )
    return max(3.0, float(result.stdout.strip()) + 0.4)

async def create_voice(text, voice, output_path):
    fallback_voices = [
        voice,
        "hi-IN-SwaraNeural",
        "hi-IN-MadhurNeural"
    ]

    last_error = None

    for attempt in range(6):
        selected_voice = fallback_voices[
            attempt % len(fallback_voices)
        ]

        try:
            communicate = edge_tts.Communicate(
                text=text,
                voice=selected_voice,
                rate="-5%",
                pitch="+0Hz"
            )

            await communicate.save(str(output_path))

            if Path(output_path).exists() and Path(output_path).stat().st_size > 1000:
                print("Voice created:", selected_voice)
                return

        except Exception as error:
            last_error = error
            print(
                f"Voice attempt {attempt + 1} failed: {error}"
            )
            await asyncio.sleep(5 * (attempt + 1))

    raise RuntimeError(
        f"All Hindi voice attempts failed: {last_error}"
    )

def make_video(story, search_hint):
    clips = []

    for index, narration in enumerate(story["scenes"]):
        print(f"Creating scene {index + 1}/5")

        image_path = make_scene_image(
            story, narration, index, search_hint
        )
        audio_path = WORK / f"voice_{index}.mp3"
        clip_path = WORK / f"clip_{index}.mp4"

        voice = VOICES[index % len(VOICES)]
        asyncio.run(create_voice(narration, voice, audio_path))

        duration = audio_duration(audio_path)

        subprocess.run(
            [
                "ffmpeg", "-y",
                "-loop", "1",
                "-framerate", str(FPS),
                "-i", str(image_path),
                "-i", str(audio_path),
                "-vf",
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                "zoompan=z='min(zoom+0.0007,1.06)':d=1:"
                "s=1080x1920:fps=30,format=yuv420p",
                "-t", str(duration),
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-b:a", "128k",
                "-shortest",
                str(clip_path)
            ],
            check=True
        )

        clips.append(clip_path)

    concat_file = WORK / "concat.txt"
    concat_file.write_text(
        "".join(f"file '{clip.as_posix()}'\n" for clip in clips),
        encoding="utf-8"
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", story["id"])
    final_path = OUT / f"{safe_id}_{timestamp}.mp4"

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-movflags", "+faststart",
            str(final_path)
        ],
        check=True
    )

    metadata = {
        "title": story["title"],
        "category": story["category"],
        "search_inspiration": search_hint,
        "language": "Hindi",
        "voices": VOICES,
        "video": final_path.name
    }

    (OUT / f"{safe_id}_{timestamp}.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("VIDEO CREATED:", final_path)

def main():
    print("Starting Hindi Kids Shorts Automation")
    search_hint = search_inspiration()
    story = choose_story()

    print("Selected category:", story["category"])
    print("Selected story:", story["title"])

    make_video(story, search_hint)
    print("Finished successfully.")

if __name__ == "__main__":
    main()
