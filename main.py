import os, requests, datetime as dt
from linebot.v3.messaging import MessagingApi, Configuration, ApiClient, PushMessageRequest, TextMessage

ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
USER_ID = os.getenv("LINE_USER_ID")  # 後でRailwayに追加する環境変数

LAT, LON = 34.6937, 135.5023  # 大阪の緯度経度

def weathercode_to_ja(code: int):
    table = {0:"快晴 ☀️",1:"晴れ 🌤",2:"薄曇り ⛅",3:"曇り ☁️",
             61:"雨(弱) 🌦",63:"雨(中) 🌧",65:"雨(強) 🌧",
             80:"にわか雨(弱) 🌦",81:"にわか雨(中) 🌧",82:"にわか雨(強) ⛈",
             95:"雷雨 ⛈"}
    return table.get(code, f"天気コード:{code}")

def fetch_today_osaka():
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={LAT}&longitude={LON}"
        "&timezone=Asia%2FTokyo"
        "&daily=weathercode,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
    )
    r = requests.get(url, timeout=10); r.raise_for_status()
    d = r.json()["daily"]

    today = dt.date.today().isoformat()
    idx = d["time"].index(today)
    return {
        "label": weathercode_to_ja(int(d["weathercode"][idx])),
        "tmax": d["temperature_2m_max"][idx],
        "tmin": d["temperature_2m_min"][idx],
        "ppop": d["precipitation_probability_max"][idx],
        "date": today
    }

def push_message(text: str):
    api = MessagingApi(ApiClient(Configuration(access_token=ACCESS_TOKEN)))
    req = PushMessageRequest(to=USER_ID, messages=[TextMessage(text=text)])
    api.push_message(req)

if __name__ == "__main__":
    w = fetch_today_osaka()
    msg = (
        f"🌀大阪の本日の天気\n📅 {w['date']}\n"
        f"🌤 天気: {w['label']}\n"
        f"🌡 最高/最低: {w['tmax']}℃ / {w['tmin']}℃\n"
        f"☔ 降水確率(最大): {w['ppop']}%"
    )
    push_message(msg)
    print("送信完了！")