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


def check_oneworld_aa(origin, date_str):
  """เช็กกลุ่ม oneworld (JAL บินตรง + Cathay Pacific ต่อเครื่อง) ผ่าน American Airlines API"""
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
          "maxStops": 1,  # 1 = รวมทั้งบินตรง (JAL) และแวะพัก 1 ครั้ง (Cathay Pacific)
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
      return (
          [],
          f"❌ [oneworld/AA] {origin} ({date_str}): HTTP {response.status_code}",
      )

    data = response.json()
    found_flights = []

    for slice_info in data.get("slices", []):
      segments = slice_info.get("segments", [])
      if not segments:
        continue

      # สร้างรหัสเที่ยวบินรวม (รองรับทั้งบินตรงและต่อเครื่อง)
      flight_codes = []
      for seg in segments:
        c = seg.get("flight", {}).get("carrierCode", "")
        n = seg.get("flight", {}).get("flightNumber", "")
        flight_codes.append(f"{c}{n}")
      flight_str = " / ".join(flight_codes)
      dep_time = segments[0].get("departureDateTime", "")
      stops = len(segments) - 1
      stop_text = "บินตรง" if stops == 0 else f"ต่อเครื่อง {stops} จุด"

      pricing_detail = slice_info.get("pricingDetail", [])
      available_cabins = []
      for price in pricing_detail:
        if price.get("seatsRemaining", 0) > 0:
          cabin = price.get("productType", "Unknown")
          miles = price.get("perPassengerAwardPoints", 0)
          seats = price.get("seatsRemaining", 0)
          available_cabins.append(
              f"{cabin} ({seats} ที่นั่ง / {miles:,} ไมล์ AA)"
          )

      if available_cabins:
        flight_id = f"OW_{date_str}_{origin}_{flight_str}_{','.join(available_cabins)}"
        found_flights.append({
            "id": flight_id,
            "alliance": "oneworld (JAL / Cathay)",
            "flight": f"{flight_str} ({stop_text})",
            "route": f"{origin} -> {DESTINATION}",
            "date": date_str,
            "dep_time": dep_time,
            "cabins": available_cabins,
        })
    return (
        found_flights,
        f"✅ [oneworld] {origin} ({date_str}): ว่าง {len(found_flights)} ไฟลต์",
    )

  except Exception as e:
    return [], f"⚠️ [oneworld] {origin} ({date_str}): Error ({str(e)[:30]})"


def check_star_alliance_ua(origin, date_str):
  """เช็กกลุ่ม Star Alliance (ANA / การบินไทย TG) ผ่าน United Airlines API"""
  url = "https://www.united.com/api/flight/FetchFlights"
  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
      ),
      "Accept": "application/json",
      "Content-Type": "application/json",
      "Origin": "https://www.united.com",
      "Referer": "https://www.united.com/en/us/fsr/choose-flights",
  }

  payload = {
      "SearchTypeSelection": 1,
      "SortType": "bestmatches",
      "SortTypeDescending": False,
      "Trips": [{
          "Origin": origin,
          "Destination": DESTINATION,
          "DepartDate": date_str,
          "Index": 1,
          "TripIndex": 1,
          "SearchRadiusMilesOrigin": 0,
          "SearchRadiusMilesDestination": 0,
          "DepartTimeApprox": 0,
          "SearchFiltersIn": {
              "StopCountMax": 0,  # 0 = เน้นบินตรง (ANA / การบินไทย)
              "StopCountMin": 0,
              "CarrierDefault": True,
              "CarrierPartners": True,
          },
      }],
      "CabinPreferenceMain": "economy",
      "PaxInfoList": [{"PaxType": 1}],
      "AwardTravel": True,
      "NGRP": True,
      "CalendarLengthOfStay": 0,
      "PetCount": 0,
      "RecentSearchKey": f"{origin}{DESTINATION}{date_str}",
      "Characteristics": [
          {"Code": "SOFT_LOGGED_IN", "Value": False},
          {"Code": "UsePassedCartId", "Value": False},
      ],
  }

  try:
    response = requests.post(url, headers=headers, json=payload, timeout=20)
    if response.status_code != 200:
      return (
          [],
          f"❌ [Star Alliance/UA] {origin} ({date_str}): HTTP"
          f" {response.status_code}",
      )

    data = response.json()
    found_flights = []

    trips = data.get("data", {}).get("Trips", [])
    for trip in trips:
      for flight in trip.get("Flights", []):
        carrier = flight.get("MarketingCarrier", "")
        flight_num = flight.get("FlightNumber", "")
        dep_time = flight.get("DepartDateTime", "")

        available_cabins = []
        for prod in flight.get("Products", []):
          prices = prod.get("Prices", [])
          if prices and prod.get("BookingCode"):
            cabin_name = prod.get("Description", prod.get("CabinType", "Award"))
            miles = prices[0].get("Amount", 0)
            if miles > 0:
              available_cabins.append(f"{cabin_name} ({miles:,} ไมล์ UA)")

        if available_cabins:
          flight_id = f"SA_{date_str}_{origin}_{carrier}{flight_num}_{','.join(available_cabins)}"
          found_flights.append({
              "id": flight_id,
              "alliance": "Star Alliance (ANA / TG)",
              "flight": f"{carrier}{flight_num} (บินตรง)",
              "route": f"{origin} -> {DESTINATION}",
              "date": date_str,
              "dep_time": dep_time,
              "cabins": available_cabins,
          })
    return (
        found_flights,
        f"✅ [Star Alliance] {origin} ({date_str}): ว่าง {len(found_flights)}"
        " ไฟลต์",
    )

  except Exception as e:
    return (
        [],
        f"⚠️ [Star Alliance] {origin} ({date_str}): Error ({str(e)[:30]})",
    )


def main():
  state = load_state()
  notified_set = set(state.get("notified_ids", []))
  last_daily_report = state.get("last_daily_report", "")

  new_alerts = 0
  scan_logs = []
  state_changed = False

  # 1. สแกนทั้ง 2 พันธมิตร (oneworld + Star Alliance)
  for date_str in TARGET_DATES:
    for origin in ORIGINS:
      ow_flights, ow_log = check_oneworld_aa(origin, date_str)
      sa_flights, sa_log = check_star_alliance_ua(origin, date_str)

      scan_logs.append(ow_log)
      scan_logs.append(sa_log)

      for f in ow_flights + sa_flights:
        if f["id"] not in notified_set:
          msg = (
              f"✈️ <b>พบที่นั่งรางวัลว่าง! [{f['alliance']}]</b>\n"
              f"📅 <b>วันที่:</b> {f['date']}\n"
              f"🛫 <b>เส้นทาง:</b> {f['route']} — <b>{f['flight']}</b>\n"
              f"🕒 <b>เวลาออก:</b> {f['dep_time']}\n"
              "💺 <b>ชั้นโดยสารที่ว่าง:</b>\n- "
              + "\n- ".join(f["cabins"])
          )
          send_telegram(msg)
          notified_set.add(f["id"])
          new_alerts += 1
          state_changed = True

  # 2. ส่งรายงานประจำวัน (วันละ 1 ครั้ง ช่วง 09:00 น. เวลาไทย)
  now_bkk = get_bkk_now()
  today_str = now_bkk.strftime("%Y-%m-%d")

  if (
      new_alerts == 0
      and now_bkk.hour == DAILY_REPORT_HOUR_TH
      and last_daily_report != today_str
  ):
    summary_msg = (
        f"📅 <b>รายงานประจำวัน ({today_str} | {now_bkk.strftime('%H:%M')} น.)</b>\n"
        "สรุปผลการสแกนทั้ง 2 พันธมิตร:\n\n" + "\n".join(scan_logs)
    )
    send_telegram(summary_msg)
    last_daily_report = today_str
    state_changed = True
    print("Sent daily status report.")

  if state_changed:
    state["notified_ids"] = list(notified_set)
    state["last_daily_report"] = last_daily_report
    save_state(state)
    print("Updated state file.")
  else:
    print("Scan finished. No new alerts.")


if __name__ == "__main__":
  main()
