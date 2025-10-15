# smart_gear_rule_based.py
import json
from weather_api import get_weather_forecast


# --- Simple gear catalog (expand later / move to CSV) ---
# For now we only store names. Later we'll add descriptions, tags, weights, etc.
DEFAULT_GEAR = [
    "first aid kit",
    "headlamp",
    "map & compass",
    "sleeping bag (3-season)",
    "warm sleeping bag (cold)",
    "lightweight sleeping bag (warm)",
    "tent (2-person)",
    "tent footprint / tarp",
    "rain jacket",
    "waterproof stuff sacks",
    "hiking boots",
    "backpack (30L+)",
    "trekking poles",
    "camp stove",
    "fuel canister",
    "cookware",
    "food (extra)",
    "water filter",
    "insulated jacket",
    "thermal base layers",
    "sunhat / sunscreen",
    "sunglasses",
    "fishing rod",
    "tackle box",
    "multi-tool",
    "extra socks",
    "repair kit (duct tape, patch)",
]

# Activity -> gear mapping (simple)
ACTIVITY_RULES = {
    "hiking": ["hiking boots", "backpack (30L+)", "trekking poles", "extra socks", "map & compass"],
    "backpacking": ["tent (2-person)", "sleeping bag (3-season)", "backpack (30L+)", "camp stove", "water filter"],
    "fishing": ["fishing rod", "tackle box"],
    "cooking": ["camp stove", "fuel canister", "cookware", "multi-tool"],
    "relaxing": ["sunglasses", "sunhat / sunscreen"],
    "overlanding": ["repair kit (duct tape, patch)", "multi-tool"],
}


def recommend_gear(trip):
    """
    trip: dict with keys:
      - duration_days (int)
      - temp_c (float)  # expected average temp
      - rain_prob (0..100)  # chance of rain in percent
      - activities (list of strings)
      - num_people (int)
    returns: list of dicts [{'item':..., 'reason':...}, ...]
    """
    # normalize
    duration = int(trip.get("duration_days", 1))
    temp = float(trip.get("temp_c", 20.0))
    rain = float(trip.get("rain_prob", 0.0))
    activities = [a.lower() for a in trip.get("activities", [])]
    num_people = int(trip.get("num_people", 1))

    recommended = {}
    def add(item, reason):
        # keep the first reason if already added
        if item not in recommended:
            recommended[item] = reason

    # Always useful items
    add("first aid kit", "safety - always recommended")
    add("headlamp", "useful at night")
    add("multi-tool", "general-purpose")

    # Duration rules
    if duration >= 1:
        add("sleeping bag (3-season)", "shelter/comfort for 1+ day trips")
        add("tent (2-person)", "shelter")
        add("extra socks", "avoid blisters and damp feet")
    if duration >= 3:
        add("food (extra)", "longer trip -> more food")
        add("repair kit (duct tape, patch)", "longer trips need redundancy")

    # Temperature rules
    if temp <= 10:
        add("warm sleeping bag (cold)", "cold temp -> warm sleeping bag")
        add("insulated jacket", "cold -> insulation")
        add("thermal base layers", "cold -> layering")
    elif temp >= 25:
        add("lightweight sleeping bag (warm)", "warm temp -> lightweight sleep system")
        add("sunhat / sunscreen", "hot -> sun protection")
        add("sunglasses", "sun protection")
    else:
        # moderate temps: keep default 3-season sleeping bag already added

        pass

    # Rain rules
    if rain >= 40:
        add("rain jacket", "high chance of rain -> rain jacket")
        add("waterproof stuff sacks", "keep gear dry")
        add("tent footprint / tarp", "protect tent floor / additional shelter")

    # Activity-based rules
    for act in activities:
        if act in ACTIVITY_RULES:
            for item in ACTIVITY_RULES[act]:
                add(item, f"activity match: {act}")
        else:
            # unknown activity -> recommend map & compass as generic
            add("map & compass", f"unknown activity '{act}' -> navigation recommended")

    # Adjust by number of people (shareable items)
    if num_people >= 2:
        add("tent (2-person)", "shared shelter for >=2 people")
    else:
        add("tent (2-person)", "single person may still use a 2-person tent")

    # Return sorted list with reasons
    ordered = sorted(recommended.items(), key=lambda kv: kv[0].lower())
    return [{"item": k, "reason": v} for k, v in ordered]

if __name__ == "__main__":
    print("Smart Camping Gear Recommender")
    print("----------------------------------")

    city = input("Enter your trip city: ")
    weather = get_weather_forecast(city)
    print("Weather data:", weather)

    duration = int(input("Enter trip duration (days): "))
    num_people = int(input("Enter number of people: "))
    activities_input = input("Enter activities (comma-separated): ")
    activities = [a.strip() for a in activities_input.split(",") if a.strip()]

    trip = {
        "name": f"Trip to {city}",
        "duration_days": duration,
        "temp_c": weather["avg_temp_c"],
        "rain_prob": weather["rain_prob"] * 100,  # convert 0–1 to percentage
        "activities": activities,
        "num_people": num_people,
    }

    print(f"\n--- Trip: {trip['name']} ---")
    recs = recommend_gear(trip)
    print(json.dumps(recs, indent=2))

    
