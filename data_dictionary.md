# Data Dictionary — restaurant_sales.csv (Insta Bites)

Synthetic sales data modeled on the real Insta Bites menu, Aug 1 2025 – Jan 31 2026 (6 months), open 8am-8pm every day. Line-item level (one row per menu item per order).

| Column | Description |
|---|---|
| order_id | Unique order ID (multiple rows share an order_id — one per item) |
| date | Order date (YYYY-MM-DD) |
| day_of_week | Day name |
| hour | Hour of day order was placed (8-19) |
| day_part | Morning (8-10) / Lunch (11-13) / Afternoon (14-16) / Evening (17-19) |
| category | Banh Mi / Bowl / Side / Drink |
| item | Menu item name (from the real menu) |
| quantity | Units of this item in the order line |
| unit_price | Menu price per unit |
| revenue | quantity * unit_price |
| food_cost | Estimated cost of goods for this line (prices are real; food costs are estimated since actuals weren't provided — treat margin figures as directional, not exact) |
| gross_margin | revenue - food_cost |
| party_size | Number of people in the party |
| staff_on_shift | Number of staff working that hour |
| wait_time_min | Simulated order wait/prep time (minutes) |
| is_weekend | True for Saturday/Sunday |

## Calibration
- Banh mi volume: ~120/day on weekdays, ~200/day on weekends (matches actual: generated avg was 120.5 weekday / 203.7 weekend)
- Best sellers, in order: Roasted Pork Banh Mi Heo Quay > Classic Banh Mi Dac Biet > Chargrilled Pork Banh Mi Thit Nuong — matches actual
- Best-selling drinks: Vietnamese Black Coffee Den Da and Vietnamese Milk Coffee Sua Da — matches actual
- Hours: 8am-8pm, 7 days/week, no closures

## Known patterns baked into the data (for your analysis to find)
1. **Lunch rush is understaffed, worse on weekends** — wait times jump to ~7.5 min (weekday lunch) and ~10.3 min (weekend lunch), vs ~3.9 min the rest of the day. Staffing increases for lunch/evening but not proportionally to the weekend volume spike.
2. **Sodas are a thin-margin volume mover** — ~50% margin vs ~62-64% on your top banh mi sellers and ~71-73% on Vietnamese coffee, which is actually your *best-margin* item, not just best-selling.

Food costs are estimates I assigned to create a realistic margin structure (not your actual COGS) — swap in real numbers if you have them and the underlying pattern (banh mi & coffee margins are the money-makers; bread/soda are cheap loss-leaders) should still hold directionally.
