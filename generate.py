#!/usr/bin/env python3
"""E1002 (800x480, Spectra 6) weather dashboard image generator.

Region: current location (label "현재 위치"). Data: Open-Meteo (no API key).
Run hourly on the home server; the E1002 wakes, downloads weather.png,
refreshes, and deep-sleeps.
"""
import json, math, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

import os
LAT, LON = float(os.environ["LAT"]), float(os.environ["LON"])
REGION = ""
OUT = "weather.png"

url = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}"
    "&current=temperature_2m,weather_code"
    "&daily=weather_code,temperature_2m_max,temperature_2m_min,"
    "precipitation_probability_max,precipitation_sum,wind_gusts_10m_max"
    "&past_days=1&forecast_days=8&timezone=Asia%2FSeoul"
)
with urllib.request.urlopen(url, timeout=20) as r:
    data = json.load(r)

cur = data["current"]
daily = data["daily"]
now = datetime.now(ZoneInfo("Asia/Seoul"))

CODES = {0: ("맑음", "sun"), 1: ("대체로 맑음", "part"), 2: ("구름많음", "part"),
         3: ("흐림", "cloud"), 45: ("안개", "cloud"), 48: ("안개", "cloud"),
         51: ("이슬비", "rain"), 53: ("이슬비", "rain"), 55: ("이슬비", "rain"),
         61: ("비", "rain"), 63: ("비", "rain"), 65: ("많은 비", "rain"),
         71: ("눈", "snow"), 73: ("눈", "snow"), 75: ("많은 눈", "snow"),
         80: ("소나기", "rain"), 81: ("소나기", "rain"), 82: ("소나기", "rain"),
         85: ("눈", "snow"), 86: ("눈", "snow"), 95: ("뇌우", "rain")}
def desc(code): return CODES.get(code, ("흐림", "cloud"))

days = []
for i, dstr in enumerate(daily["time"]):
    d = datetime.fromisoformat(dstr)
    label, kind = desc(daily["weather_code"][i])
    days.append(dict(date=d, label=label, kind=kind,
                     hi=round(daily["temperature_2m_max"][i]),
                     lo=round(daily["temperature_2m_min"][i]),
                     pop=daily["precipitation_probability_max"][i] or 0,
                     rain=daily["precipitation_sum"][i] or 0,
                     gust=daily["wind_gusts_10m_max"][i] or 0))
yday, today, week = days[0], days[1], days[2:9]
WD = "월화수목금토일"

diff = today["lo"] - yday["lo"]
if today["lo"] <= -12: alert = "겨울잠 자던 곰도 일어날 추위!"
elif today["hi"] >= 33: alert = "아이스크림이 3초 컷인 더위!"
elif today["kind"] == "snow" and today["rain"] >= 5: alert = "눈사람 공장 풀가동 중!"
elif today["rain"] >= 30: alert = "하늘에 구멍 났나 봐요!"
elif today["gust"] >= 14: alert = "머리 모양은 포기하는 날!"
elif today["pop"] >= 70: alert = ("눈이 펑펑, 발자국 남기기 좋은 날!" if today["kind"] == "snow" else "우산 없으면 샤워 확정!")
elif today["label"] == "안개": alert = "앞이 안 보여요, 거북이 운전!"
else:
    cheers = ["오늘도 힘내요, 곰처럼 우직하게!", "좋은 하루, 커피 한 잔의 여유!",
              "따뜻한 차 한 잔 어때요?", "무리하지 말고 천천히, 거북이처럼!",
              "오늘도 수고 많으세요, 토닥토닥!", "기분 좋은 하루, 콧노래 장전!",
              "작은 행복이 숨어 있는 하루!", "하늘도 응원하는 하루예요!",
              "오늘의 운세: 대체로 맑음!", "맛있는 거 먹고 힘내기!", "개가튼 하루 오늘도 아자핑!"]
    import random
    alert = random.choice(cheers)
verdict = (f"어제보다 최저 {diff:+d}° " + ("더 추움" if diff < 0 else "더 따뜻함" if diff > 0 else "비슷함")
           + f" · {alert}")

W, H = 800, 480
WHITE = (255, 255, 255); BLACK = (0, 0, 0); RED = (200, 0, 0)
YELLOW = (255, 220, 0); BLUE = (0, 60, 180); GRAY = (90, 90, 90)
img = Image.new("RGB", (W, H), WHITE); d = ImageDraw.Draw(img)
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def f(sz, bold=False): return ImageFont.truetype(BOLD if bold else REG, sz)
def text(x, y, s, sz=20, color=BLACK, bold=False, anchor="la"):
    d.text((x, y), s, font=f(sz, bold), fill=color, anchor=anchor)
def sun(cx, cy, r=18):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=YELLOW, outline=BLACK, width=2)
    for a in range(0, 360, 45):
        d.line([cx+math.cos(math.radians(a))*(r+4), cy+math.sin(math.radians(a))*(r+4),
                cx+math.cos(math.radians(a))*(r+11), cy+math.sin(math.radians(a))*(r+11)],
               fill=BLACK, width=3)
def cloud(cx, cy, s=1.0):
    d.ellipse([cx-34*s, cy-8*s, cx+6*s, cy+22*s], fill=WHITE, outline=BLACK, width=2)
    d.ellipse([cx-12*s, cy-24*s, cx+30*s, cy+22*s], fill=WHITE, outline=BLACK, width=2)
    d.rectangle([cx-32*s, cy+8*s, cx+28*s, cy+21*s], fill=WHITE)
    d.line([cx-32*s, cy+21*s, cx+28*s, cy+21*s], fill=BLACK, width=2)
def icon(kind, cx, cy, s=1.0):
    if kind == "sun": sun(cx, cy, int(20*s))
    elif kind == "part": sun(cx+16*s, cy-14*s, int(13*s)); cloud(cx-4*s, cy+6*s, 0.9*s)
    elif kind == "rain":
        cloud(cx, cy-6*s, 0.9*s)
        for dx in (-18, 0, 18):
            d.line([cx+dx*s, cy+22*s, cx+(dx-6)*s, cy+34*s], fill=BLUE, width=3)
    elif kind == "snow":
        cloud(cx, cy-6*s, 0.9*s)
        for dx in (-18, 0, 18):
            text(cx+dx*s, cy+20*s, "*", 22, BLUE, True, anchor="ma")
    else: cloud(cx, cy, 0.95*s)

# Stamp the next :00/:30 boundary, when the device will display this image.
from datetime import timedelta
stamp = now.replace(second=0, microsecond=0)
stamp += timedelta(minutes=(30 - stamp.minute % 30) % 30 or 30) if stamp.minute % 30 or now.second else timedelta(0)
text(24, 14, stamp.strftime("%m/%d %H:%M 기준"), 18, GRAY)
d.line([24, 48, 776, 48], fill=BLACK, width=2)

# yesterday
text(24, 62, "어제", 30, BLACK, True)
text(110, 72, f"{yday['date']:%m/%d} {WD[yday['date'].weekday()]}", 19, GRAY)
icon(yday["kind"], 70, 145)
text(140, 122, yday["label"], 28, BLACK, True)
text(24, 195, "최고", 17, GRAY); text(200, 195, "최저", 17, GRAY)
text(24, 218, f"{yday['hi']}°", 62, RED, True)
text(200, 218, f"{yday['lo']}°", 62, BLUE, True)
text(24, 300, "강수량", 17, GRAY)
text(362, 300, f"{yday['rain']:.0f}mm" if yday["rain"] else "--mm", 20, BLUE, anchor="ra")

d.line([400, 62, 400, 335], fill=BLACK, width=2)

# today
d.rectangle([424, 66, 484, 102], fill=YELLOW)
text(454, 71, "오늘", 26, BLACK, True, anchor="ma")
text(496, 72, f"{today['date']:%m/%d} {WD[today['date'].weekday()]}", 19, GRAY)
text(776, 62, f"현재 {round(cur['temperature_2m'])}°", 24, BLACK, True, anchor="ra")
text(776, 94, desc(cur["weather_code"])[0], 19, GRAY, anchor="ra")
icon(today["kind"], 472, 145)
text(522, 122, today["label"], 28, BLACK, True)
text(424, 195, "최고", 17, GRAY); text(632, 195, "최저", 17, GRAY)
text(424, 218, f"{today['hi']}°", 62, RED, True)
text(632, 218, f"{today['lo']}°", 62, BLUE, True)
text(424, 300, "강수확률", 17, GRAY)
text(776, 300, f"{today['pop']:.0f}%", 20, BLUE, anchor="ra")

d.rectangle([24, 336, 776, 370], fill=BLACK)
text(400, 337, verdict, 22, YELLOW, True, anchor="ma")

x0, cw = 24, (776-24)/7
for i, day in enumerate(week):
    x = x0 + i*cw
    if i: d.line([x, 378, x, 472], fill=GRAY, width=1)
    text(x+cw/2, 380, f"{WD[day['date'].weekday()]} {day['date']:%m/%d}", 16, BLACK, True, anchor="ma")
    icon(day["kind"], x+cw/2, 420, 0.55)
    text(x+cw/2, 450, f"{day['hi']}° / {day['lo']}°", 16, BLACK, anchor="ma")

img.save(OUT)
print("saved", OUT, "|", verdict)
