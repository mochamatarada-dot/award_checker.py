from datetime import datetime, timedelta, timezone
import json
import os
import requests

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

TARGET_DATES = ["2027-10-25", "2027-10-26"]
ORIGINS = ["NRT", "HND"]
DESTINATION = "BKK"
STATE_FILE = "notified_flights.json"

# ตั้งเวลาส่งรายงานประจำวัน (ชั่วโมงตามเวลาไทย 0-23 เช่น 9 = ช่วง 09:00-09:59 น.)
DAILY_REPORT_HOUR_TH = 9


def get_bkk_now():
  tz_bkk = timezone(timedelta(hours=7))
  return datetime.now(tz_bkk)


def load_state():
  if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf-8") as f:
      data = json.load(f)
      # รองรับทั้งโครงสร้างเก่า (list) และโครงสร้างใหม่ (dict)
      if isinstance(data, list):
        return {"notified_ids": data, "last_daily_report": ""}
      return data
  return {"notified_ids": [], "last_daily_report": ""}


def save_state(state):
  with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump(state, f, indent=2)


def send_telegram(message):
  if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    print("Missing Telegram credentials. Message:", message)
    return
  url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
  payload = {
      "chat_id": TELEGRAM_CHAT_ID,
      "text": message,
      "parse_mode": "HTML",
  }
  res = requests.post(url, json=payload, timeout=15)
  print("Telegram API status:", res.status_code)


def check_aa_awards(origin, date_str):
  url = "https://www.aa.com/booking/api/search/itinerary"
  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
      ),
      "Accept": "application/json, text/plain, */*",
      "Content-Type": "application/json",
      "Origin": "https://www.aa.com",
      "Referer": "https://www.aa.com/booking/find-flights",
  }

  payload = {
      "metadata": {"selectedProducts": [], "tripType": "OneWay", "udo": {}},
      "passengers": [{"type": "adult", "count": 1}],
      "requestHeader": {"clientId": "AAcom"},
      "slices": [{
          "allCarriers": True,
          "cabin": "",
          "departureDate": date_str,
          "destination": DESTINATION,
          "destinationNearbyAirports": False,
          "maxStops": 0,
          "origin": origin,
          "originNearbyAirports": False,
      }],
      "tripOptions": {
          "searchType": "Award",
          "corporateBooking": False,
          "locale": "en_US",
      },
      "loyaltyInfo": None,
  }

  try:
    response = requests.post(url, headers=headers, json=payload, timeout=20)
    if response.status_code != 200:
      status_msg = f"[{origin} {date_str}] HTTP {response.status_code}"
      print(status_msg)
      return [], f"❌ {origin} ({date_str}): เชื่อมต่อไม่ได้ (HTTP {response.status_code})"

    data = response.json()
    found_flights = []

    for slice_info in data.get("slices", []):
      segments = slice_info.get("segments", [])
      if not segments:
        continue

      carrier = segments[0].get("flight", {}).get("carrierCode", "")
      flight_num = segments[0].get("flight", {}).get("flightNumber", "")
      dep_time = segments[0].get("departureDateTime", "")

      pricing_detail = slice_info.get("pricingDetail", [])
      available_cabins = []
      for price in pricing_detail:
        if price.get("seatsRemaining", 0) > 0:
          cabin = price.get("productType", "Unknown")
          miles = price.get("perPassengerAwardPoints", 0)
          seats = price.get("seatsRemaining", 0)
          available_cabins.append(f"{cabin} ({seats} ที่นั่ง / {miles:,} ไมล์)")

      if available_cabins:
        flight_id = f"{date_str}_{origin}_{carrier}{flight_num}_{','.join(available_cabins)}"
        found_flights.append({
            "id": flight_id,
            "carrier": carrier,
            "flight": f"{carrier}{flight_num}",
            "route": f"{origin} -> {DESTINATION}",
            "date": date_str,
            "dep_time": dep_time,
            "cabins": available_cabins,
        })
    return found_flights, f"✅ {origin} ({date_str}): เช็กสำเร็จ (ว่าง {len(found_flights)} ไฟลต์)"

  except Exception as e:
    print(f"Error checking {origin} on {date_str}: {e}")
    return [], f"⚠️ {origin} ({date_str}): Error ({str(e)[:40]})"


def main():
  state = load_state()
  notified_set = set(state.get("notified_ids", []))
  last_daily_report = state.get("last_daily_report", "")

  new_alerts = 0
  scan_logs = []
  state_changed = False

  # 1. เช็กที่นั่งว่างทุกครั้งที่รัน
  for date_str in TARGET_DATES:
    for origin in ORIGINS:
      flights, log_text = check_aa_awards(origin, date_str)
      scan_logs.append(log_text)
      for f in flights:
        if f["id"] not in notified_set:
          msg = (
              "✈️ <b>พบที่นั่งรางวัลว่าง!</b>\n"
              f"📅 <b>วันที่:</b> {f['date']}\n"
              f"🛫 <b>เส้นทาง:</b> {f['route']} (ไฟลต์ {f['flight']})\n"
              f"🕒 <b>เวลาออก:</b> {f['dep_time']}\n"
              "💺 <b>ชั้นโดยสารที่ว่าง:</b>\n- "
              + "\n- ".join(f["cabins"])
          )
          send_telegram(msg)
          notified_set.add(f["id"])
          new_alerts += 1
          state_changed = True

  # 2. เช็กเงื่อนไขการส่งรายงานประจำวัน (ส่งวันละ 1 ครั้ง ช่วง 09:00 น. เวลาไทย)
  now_bkk = get_bkk_now()
  today_str = now_bkk.strftime("%Y-%m-%d")

  if (
      new_alerts == 0
      and now_bkk.hour == DAILY_REPORT_HOUR_TH
      and last_daily_report != today_str
  ):
    summary_msg = (
        f"📅 <b>รายงานประจำวัน ({today_str} | {now_bkk.strftime('%H:%M')} น.)</b>\n"
        "ยังไม่มีที่นั่งรางวัลว่างเพิ่มเติม:\n\n" + "\n".join(scan_logs)
    )
    send_telegram(summary_msg)
    last_daily_report = today_str
    state_changed = True
    print("Sent daily status report.")

  # บันทึกสถานะลงไฟล์เพื่อป้องกันการส่งซ้ำ
  if state_changed:
    state["notified_ids"] = list(notified_set)
    state["last_daily_report"] = last_daily_report
    save_state(state)
    print("Updated state file.")
  else:
    print("No new alerts and not time for daily report.")


if __name__ == "__main__":
  main()
