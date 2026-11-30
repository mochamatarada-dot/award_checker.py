import json
import os
import requests

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

TARGET_DATES = ["2027-10-25", "2027-10-26"]
ORIGINS = ["NRT", "HND"]
DESTINATION = "BKK"
STATE_FILE = "notified_flights.json"

# ตั้งค่า True = ส่งแจ้งเตือนเข้า Telegram แม้ยังไม่พบที่นั่งว่าง (เหมาะสำหรับทดสอบหรือเช็กรายรอบ)
# ตั้งค่า False = ส่งแจ้งเตือนเฉพาะตอนพบที่นั่งว่างเท่านั้น
NOTIFY_WHEN_EMPTY = True


def load_notified():
  if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf-8") as f:
      return set(json.load(f))
  return set()


def save_notified(notified_set):
  with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump(list(notified_set), f, indent=2)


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
  notified = load_notified()
  new_alerts = 0
  scan_logs = []

  for date_str in TARGET_DATES:
    for origin in ORIGINS:
      flights, log_text = check_aa_awards(origin, date_str)
      scan_logs.append(log_text)
      for f in flights:
        if f["id"] not in notified:
          msg = (
              "✈️ <b>พบที่นั่งรางวัลว่าง!</b>\n"
              f"📅 <b>วันที่:</b> {f['date']}\n"
              f"🛫 <b>เส้นทาง:</b> {f['route']} (ไฟลต์ {f['flight']})\n"
              f"🕒 <b>เวลาออก:</b> {f['dep_time']}\n"
              "💺 <b>ชั้นโดยสารที่ว่าง:</b>\n- "
              + "\n- ".join(f["cabins"])
          )
          send_telegram(msg)
          notified.add(f["id"])
          new_alerts += 1

  if new_alerts > 0:
    save_notified(notified)
    print(f"Sent {new_alerts} new alerts.")
  else:
    print("No new award seats found.")
    if NOTIFY_WHEN_EMPTY:
      summary_msg = (
          "🔍 <b>รายงานการเช็กตั๋วแลกไมล์ (ยังไม่พบที่นั่งว่าง)</b>\n\n"
          + "\n".join(scan_logs)
      )
      send_telegram(summary_msg)


if __name__ == "__main__":
  main()
