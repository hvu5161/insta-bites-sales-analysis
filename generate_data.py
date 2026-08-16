"""
Synthetic sales data generator — Insta Bites (real banh mi shop menu),
6 months, open 8am-8pm every day.

Calibrated to real business input:
  - ~120 banh mi sold on weekdays (Mon-Fri), ~200 on weekends (Sat-Sun)
  - Best sellers, in order: Roasted Pork > Classic > Chargrilled Pork
  - Best-selling drink: Vietnamese coffee (iced black/milk)

Baked-in patterns for the analysis to "discover":
  1. Lunch (11-2) and evening (5-7) rushes are understaffed relative to
     order volume -> longer wait times in those windows, worse on weekends.
  2. The $2 bread and $3.49 sodas move real volume but carry thin margins,
     while the banh mi entrees (especially the best sellers) carry the
     real margin.

Output: /home/claude/restaurant_sim/restaurant_sales.csv
"""

import numpy as np
import pandas as pd
from datetime import date, timedelta

rng = np.random.default_rng(42)

START = date(2025, 8, 1)
END = date(2026, 1, 31)  # ~6 months
DAYS = (END - START).days + 1

# ---------------------------------------------------------------
# Menu, from the actual Insta Bites menu screenshots.
# weight = relative popularity within its category.
# food_cost is an estimate (not provided) sized to create a realistic
# margin structure: bread & soda are cheap, thin-margin volume movers;
# banh mi and coffee carry the real margin.
# ---------------------------------------------------------------
BANH_MI = [
    # name, price, food_cost, weight
    ("Roasted Pork Banh Mi Heo Quay", 7.99, 2.90, 3.0),   # #1 best seller
    ("Classic Banh Mi Dac Biet",       6.49, 2.45, 2.6),   # #2 best seller
    ("Chargrilled Pork Banh Mi Thit Nuong", 6.49, 2.40, 2.2),  # #3 best seller
    ("Grilled Chicken Banh Mi Ga",     6.49, 2.35, 1.3),
    ("Eggs Banh Mi Trung",             6.49, 2.00, 1.1),
    ("Fatty Briske Banh Mi Gau",       7.99, 3.10, 0.9),
    ("Fish Cake Banh Mi Cha Ca",       7.99, 3.00, 0.6),
]

OTHER_FOOD = [
    ("Bowl", "Banh Hoi Heo Quay", 14.99, 5.80, 0.5),
    ("Side", "Plain Bread Banh Mi Khong (3 for $2)", 2.00, 1.55, 0.7),  # thin margin
]

DRINKS = [
    ("Vietnamese Black Coffee Den Da", 6.99, 1.90, 3.0),   # best-selling drink
    ("Vietnamese Milk Coffee Sua Da",  6.99, 2.00, 2.7),   # best-selling drink
    ("Hot Vietnamese Black Coffee Den Nong", 6.99, 1.85, 0.5),
    ("Hot Vietnamese Milk Coffee Sua Nong",  6.99, 1.95, 0.5),
    ("Cafe Muoi (salted foam)", 7.99, 2.40, 0.7),
    ("Thai Tea", 6.99, 2.10, 0.9),
    ("Coco Matcha", 7.99, 2.60, 0.6),
    ("Sprite Me-Berry", 6.99, 2.20, 0.6),
    ("Lemonade Nuoc Chanh Da", 5.99, 1.50, 0.9),
    ("Sodas (Coke/Diet Coke/Sprite)", 3.49, 1.75, 1.6),    # thin margin, high volume
    ("Sweet Tea", 3.19, 1.00, 0.9),
    ("Unsweet Tea", 3.19, 0.90, 0.6),
    ("Herbal Refresher Nuoc Mat", 3.49, 1.20, 0.4),
]

banh_mi_df = pd.DataFrame(BANH_MI, columns=["item", "unit_price", "food_cost", "weight"])
banh_mi_df["category"] = "Banh Mi"
other_df = pd.DataFrame(OTHER_FOOD, columns=["category", "item", "unit_price", "food_cost", "weight"])
drinks_df = pd.DataFrame(DRINKS, columns=["item", "unit_price", "food_cost", "weight"])
drinks_df["category"] = "Drink"

menu_df = pd.concat([banh_mi_df, other_df, drinks_df], ignore_index=True)

# ---------------------------------------------------------------
# Hours: open 8am-8pm every day (12 hourly buckets: 8..19)
# ---------------------------------------------------------------
HOURS = list(range(8, 20))

# Relative demand shape across the day (sums to 1) — lunch rush biggest,
# evening pickup second, slow mid-afternoon.
HOUR_WEIGHTS = {
    8: 0.03, 9: 0.04, 10: 0.06, 11: 0.14, 12: 0.20, 13: 0.14,
    14: 0.06, 15: 0.05, 16: 0.06, 17: 0.10, 18: 0.09, 19: 0.03,
}

def day_part_for_hour(h):
    if h < 11:
        return "Morning"
    if h < 14:
        return "Lunch"
    if h < 17:
        return "Afternoon"
    return "Evening"

# Staffing: does not scale up enough for lunch/evening peaks, and
# weekends get comparatively little extra help relative to their much
# higher volume -> baked-in understaffing pattern.
def staff_count(is_weekend, hour):
    if hour in (11, 12, 13):       # lunch rush
        base = 3
    elif hour in (17, 18):         # evening rush
        base = 3
    else:
        base = 2
    if is_weekend:
        base += 1                  # some extra help, but not proportional
    return base

rows = []
order_id = 1

for i in range(DAYS):
    d = START + timedelta(days=i)
    dow = d.weekday()  # 0=Mon..6=Sun
    is_weekend = dow in (5, 6)
    daily_sandwich_target = 200 if is_weekend else 120

    for hour in HOURS:
        expected_sandwiches = daily_sandwich_target * HOUR_WEIGHTS[hour]
        staff = staff_count(is_weekend, hour)
        capacity = staff * 4.5  # sandwiches/hour a fully-staffed hour can handle comfortably
        overload_ratio = max(expected_sandwiches / capacity, 1.0)

        # entree (banh mi/bowl) orders this hour
        n_entree_orders = rng.poisson(max(expected_sandwiches / 1.05, 0.1))
        # standalone drink-only orders (e.g. coffee run, no food)
        n_drink_only_orders = rng.poisson(max(expected_sandwiches * 0.15, 0.05))

        for _ in range(n_entree_orders):
            n_entrees = 2 if rng.random() < 0.10 else 1
            party_size = 2 if n_entrees == 2 else int(rng.choice([1, 1, 2, 3], p=[0.55, 0.05, 0.3, 0.1]))

            wait_time_min = round(rng.normal(4 + 8 * (overload_ratio - 1), 1.2), 1)
            wait_time_min = max(wait_time_min, 1.5)

            item_lines = []
            entree_pool = pd.concat([banh_mi_df, other_df[other_df.category == "Bowl"]])
            chosen_entrees = entree_pool.sample(
                n=n_entrees, replace=True, weights=entree_pool.weight, random_state=rng.integers(1e9)
            )
            for _, it in chosen_entrees.iterrows():
                item_lines.append((it["category"], it["item"], it["unit_price"], it["food_cost"], 1))

            if rng.random() < 0.75:  # drink attach rate
                d_item = drinks_df.sample(n=1, weights=drinks_df.weight, random_state=rng.integers(1e9)).iloc[0]
                item_lines.append(("Drink", d_item["item"], d_item["unit_price"], d_item["food_cost"], 1))

            if rng.random() < 0.08:  # bread side add-on
                b = other_df[other_df.category == "Side"].iloc[0]
                item_lines.append((b["category"], b["item"], b["unit_price"], b["food_cost"], 1))

            for cat, name, price, cost, qty in item_lines:
                revenue = round(price * qty, 2)
                total_cost = round(cost * qty, 2)
                rows.append({
                    "order_id": order_id, "date": d.isoformat(), "day_of_week": d.strftime("%A"),
                    "hour": hour, "day_part": day_part_for_hour(hour),
                    "category": cat, "item": name, "quantity": qty,
                    "unit_price": price, "discount": 0.0, "revenue": revenue,
                    "food_cost": total_cost, "gross_margin": round(revenue - total_cost, 2),
                    "party_size": party_size, "staff_on_shift": staff,
                    "wait_time_min": wait_time_min, "is_weekend": is_weekend,
                })
            order_id += 1

        for _ in range(n_drink_only_orders):
            d_item = drinks_df.sample(n=1, weights=drinks_df.weight, random_state=rng.integers(1e9)).iloc[0]
            wait_time_min = round(rng.normal(2.5 + 3 * (overload_ratio - 1), 0.8), 1)
            wait_time_min = max(wait_time_min, 1.0)
            revenue = round(d_item["unit_price"], 2)
            total_cost = round(d_item["food_cost"], 2)
            rows.append({
                "order_id": order_id, "date": d.isoformat(), "day_of_week": d.strftime("%A"),
                "hour": hour, "day_part": day_part_for_hour(hour),
                "category": "Drink", "item": d_item["item"], "quantity": 1,
                "unit_price": d_item["unit_price"], "discount": 0.0, "revenue": revenue,
                "food_cost": total_cost, "gross_margin": round(revenue - total_cost, 2),
                "party_size": 1, "staff_on_shift": staff,
                "wait_time_min": wait_time_min, "is_weekend": is_weekend,
            })
            order_id += 1

df = pd.DataFrame(rows)
out_path = "/home/claude/restaurant_sim/restaurant_sales.csv"
df.to_csv(out_path, index=False)

print(f"Rows: {len(df):,}")
print(f"Orders: {df.order_id.nunique():,}")
print(f"Date range: {df.date.min()} to {df.date.max()}")
print(f"Total revenue: ${df.revenue.sum():,.2f}")
print(f"Total gross margin: ${df.gross_margin.sum():,.2f}")

# quick sanity check on the calibration target
bm = df[df.category.isin(["Banh Mi"])]
avg_weekday = bm[~bm.is_weekend].groupby("date").quantity.sum().mean()
avg_weekend = bm[bm.is_weekend].groupby("date").quantity.sum().mean()
print(f"Avg banh mi/day, weekday: {avg_weekday:.1f} (target 120)")
print(f"Avg banh mi/day, weekend: {avg_weekend:.1f} (target 200)")
print(df.groupby("item").quantity.sum().sort_values(ascending=False).head(10))
