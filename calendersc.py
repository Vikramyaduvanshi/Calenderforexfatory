from bs4 import BeautifulSoup
import requests
from config import settings

# ScraperAPI key yahan dalein (https://www.scraperapi.com/ se free milti hai)
SCRAPER_API_KEY = settings.SCRAPER_API_KEY

def scrape_forex_factory_week(week_url):
    print(f"Fetching URL: {week_url}")
    
    # Cloudflare bypass karne ke liye ScraperAPI ka proxy URL banayein
    proxy_url = f"http://api.scraperapi.com?api_key={SCRAPER_API_KEY}&url={week_url}&render=true"
    
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(proxy_url, headers=headers, timeout=60)
        
        if response.status_code != 200:
            print(f"Failed to fetch page. Status Code: {response.status_code}")
            return []

        print("HTML fetched successfully! Parsing calendar data...")
        soup = BeautifulSoup(response.text, "html.parser")
        
        table = soup.find("table", class_="calendar__table")
        if not table:
            print("Calendar table not found on page.")
            return []

        rows = table.find_all("tr", class_="calendar__row")
        events = []
        
        current_date = ""
        current_time = ""

        for row in rows:
            # Date Column
            date_td = row.find("td", class_="calendar__date")
            if date_td and date_td.text.strip():
                current_date = date_td.text.strip()

            # Time Column
            time_td = row.find("td", class_="calendar__time")
            if time_td and time_td.text.strip():
                current_time = time_td.text.strip()

            # Currency & Event Column
            currency_td = row.find("td", class_="calendar__currency")
            event_td = row.find("td", class_="calendar__event")

            if currency_td and event_td:
                currency = currency_td.text.strip()
                event_title = event_td.text.strip()

                if not event_title:
                    continue

                # Impact Icon Check
                impact_span = row.find("span", class_="calendar__impact-icon")
                impact = "Low"
                if impact_span:
                    span_class = " ".join(impact_span.get("class", []))
                    if "red" in span_class or "high" in span_class:
                        impact = "High"
                    elif "ora" in span_class or "medium" in span_class:
                        impact = "Medium"

                # Numerical Values
                actual_td = row.find("td", class_="calendar__actual")
                forecast_td = row.find("td", class_="calendar__forecast")
                previous_td = row.find("td", class_="calendar__previous")

                events.append({
                    "date": current_date,
                    "time": current_time,
                    "currency": currency,
                    "event": event_title,
                    "impact": impact,
                    "actual": actual_td.text.strip() if actual_td else "",
                    "forecast": forecast_td.text.strip() if forecast_td else "",
                    "previous": previous_td.text.strip() if previous_td else ""
                })

        return events

    except Exception as e:
        print(f"Error while scraping: {str(e)}")
        return []

def weakcalender(date):
    # Forex Factory URL parameter me 'week' hota hai, 'weak' nahi
    target_url = f"https://www.forexfactory.com/calendar?week={date}.2026"
    data = scrape_forex_factory_week(target_url)
    return data 

def daycalender(day):
    target_url = f"https://www.forexfactory.com/calendar?day={day}.2026"
    data = scrape_forex_factory_week(target_url)
    return data