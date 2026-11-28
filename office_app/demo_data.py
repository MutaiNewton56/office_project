"""
Realistic demo records for a Nairobi-based holding company with agriculture,
construction and transport divisions.

`build(today)` returns plain dicts (no Django imports) so the same data can be
loaded into the database by `manage.py seed_demo` and exported as JSON for the
frontend's offline demo mode. Records reference each other by an "id" that is
local to this file; the seed command maps those to real database rows.
"""
import random
from datetime import date, timedelta

COMPANY = {
    "name": "Kilele Holdings Ltd",
    "tagline": "Farming, building and moving Kenya",
    "city": "Nairobi",
    "currency": "KES",
}

DEPARTMENTS = [
    # id, name, code, division, description
    (1, "Administration", "ADM", "head_office", "Front office, procurement and company secretariat."),
    (2, "Finance", "FIN", "head_office", "Accounts, payroll, budgeting and statutory filings."),
    (3, "Human Resources", "HR", "head_office", "Recruitment, staff welfare, leave and training."),
    (4, "Poultry Unit", "PLT", "agriculture", "Layer and broiler houses at the Limuru farm."),
    (5, "Aquaculture", "AQU", "agriculture", "Tilapia and catfish ponds at the Kitengela site."),
    (6, "Piggery", "PIG", "agriculture", "Breeding and finishing pens at the Limuru farm."),
    (7, "Building Works", "BLD", "construction", "Residential and commercial building contracts."),
    (8, "Civil & Roads", "CIV", "construction", "Access roads, drainage and site works."),
    (9, "Taxi Services", "TAX", "transport", "Corporate and airport taxi fleet."),
    (10, "Haulage", "HAU", "transport", "Lorry fleet moving farm produce and building materials."),
]

# id, first, last, position, department id, employment type, salary, phone suffix
EMPLOYEES = [
    (1, "Grace", "Wanjiku", "Managing Director", 1, "permanent", 450000),
    (2, "Peter", "Otieno", "Office Administrator", 1, "permanent", 85000),
    (3, "Faith", "Achieng", "Receptionist", 1, "permanent", 42000),
    (4, "Samuel", "Kiprotich", "Finance Manager", 2, "permanent", 260000),
    (5, "Mercy", "Njeri", "Accountant", 2, "permanent", 120000),
    (6, "Dennis", "Mwangi", "Accounts Assistant", 2, "contract", 65000),
    (7, "Lucy", "Chebet", "HR Manager", 3, "permanent", 210000),
    (8, "Brian", "Odhiambo", "HR Officer", 3, "permanent", 90000),
    (9, "John", "Kamau", "Farm Manager", 4, "permanent", 180000),
    (10, "Esther", "Wambui", "Poultry Supervisor", 4, "permanent", 70000),
    (11, "Joseph", "Kariuki", "Farm Hand", 4, "casual", 28000),
    (12, "Ann", "Muthoni", "Veterinary Officer", 4, "contract", 140000),
    (13, "Kevin", "Omondi", "Aquaculture Supervisor", 5, "permanent", 75000),
    (14, "Ruth", "Akinyi", "Pond Attendant", 5, "casual", 26000),
    (15, "Daniel", "Kibet", "Piggery Supervisor", 6, "permanent", 72000),
    (16, "Moses", "Maina", "Farm Hand", 6, "casual", 26000),
    (17, "Catherine", "Njoroge", "Construction Manager", 7, "permanent", 290000),
    (18, "Patrick", "Ochieng", "Site Engineer", 7, "permanent", 190000),
    (19, "James", "Mutua", "Quantity Surveyor", 7, "contract", 170000),
    (20, "Stephen", "Wekesa", "Foreman", 7, "permanent", 85000),
    (21, "Agnes", "Nyambura", "Civil Engineer", 8, "permanent", 200000),
    (22, "Collins", "Barasa", "Plant Operator", 8, "contract", 68000),
    (23, "Victor", "Onyango", "Fleet Manager", 9, "permanent", 175000),
    (24, "Paul", "Ndungu", "Taxi Driver", 9, "permanent", 48000),
    (25, "Eric", "Kimani", "Taxi Driver", 9, "permanent", 48000),
    (26, "Hassan", "Abdi", "Taxi Driver", 9, "contract", 45000),
    (27, "George", "Rotich", "Lorry Driver", 10, "permanent", 60000),
    (28, "Michael", "Wafula", "Lorry Driver", 10, "permanent", 60000),
    (29, "Tom", "Langat", "Mechanic", 10, "permanent", 70000),
    (30, "Joyce", "Wairimu", "Dispatcher", 10, "permanent", 55000),
]

DEPARTMENT_HEADS = {1: 1, 2: 4, 3: 7, 4: 9, 5: 13, 6: 15, 7: 17, 8: 21, 9: 23, 10: 23}

CHICKEN_BATCHES = [
    # code, breed, house, number, age weeks, purpose, mortality, weeks ago acquired
    ("L-2401", "Isa Brown", "Layer house A", 2400, 38, "eggs", 64),
    ("L-2402", "Isa Brown", "Layer house B", 2200, 26, "eggs", 41),
    ("L-2503", "Kenbro (improved kienyeji)", "Free-range run", 800, 18, "eggs", 22),
    ("B-2511", "Cobb 500", "Broiler house 1", 1500, 4, "meat", 37),
    ("B-2512", "Cobb 500", "Broiler house 2", 1500, 2, "meat", 12),
    ("B-2513", "Ross 308", "Broiler house 3", 1200, 5, "meat", 29),
]

FISH_PONDS = [
    # name, species, quantity, size m², weeks since stocking, weeks to harvest
    ("Pond 1 – Kitengela", "tilapia", 4200, 600, 20, 4),
    ("Pond 2 – Kitengela", "tilapia", 3800, 600, 12, 12),
    ("Pond 3 – Kitengela", "catfish", 2500, 400, 16, 6),
    ("Pond 4 – Kitengela", "tilapia", 5000, 800, 4, 22),
    ("Hatchery tank", "tilapia", 12000, 120, 2, 26),
]

PIG_PENS = [
    ("Pen A", "breeders", 18, 185.0),
    ("Pen B", "weaners", 64, 14.5),
    ("Pen C", "growers", 52, 48.0),
    ("Pen D", "finishers", 40, 92.0),
    ("Pen E", "finishers", 36, 101.5),
]

PROJECTS = [
    # name, client, location, dept, manager, budget, spent, progress, status, start (weeks ago), length weeks
    ("Ruaka Heights Apartments", "Ruaka Heights Ltd", "Ruaka, Kiambu", 7, 18, 48_000_000, 31_200_000, 62, "active", 40, 64),
    ("Kitengela Shopping Arcade", "Kitengela Traders Sacco", "Kitengela", 7, 17, 22_500_000, 6_100_000, 24, "active", 14, 52),
    ("Limuru Farm Feed Store", "Kilele Agriculture (internal)", "Limuru", 7, 20, 3_800_000, 3_650_000, 100, "completed", 30, 16),
    ("Syokimau Access Road", "Machakos County Government", "Syokimau", 8, 21, 15_000_000, 11_900_000, 81, "active", 26, 34),
    ("Ngong Road Office Fit-out", "Savannah Insurance", "Ngong Road, Nairobi", 7, 19, 6_200_000, 450_000, 5, "planning", 2, 12),
    ("Thika Storm-water Drains", "Thika Municipality", "Thika", 8, 21, 9_400_000, 4_700_000, 46, "on_hold", 20, 30),
]

VEHICLES = [
    # id, type, plate, make/model, capacity, driver, status, mileage, service in days
    (1, "taxi", "KDA 412K", "Toyota Axio", "4 seats", 24, "on_trip", 86_400, 18),
    (2, "taxi", "KDB 078M", "Toyota Fielder", "4 seats", 25, "available", 64_100, 41),
    (3, "taxi", "KDC 935P", "Toyota Prius (hybrid)", "4 seats", 26, "available", 41_900, 7),
    (4, "taxi", "KDD 221A", "Mazda Demio", "4 seats", None, "maintenance", 112_300, -3),
    (5, "taxi", "KDG 560T", "Toyota Noah", "7 seats", 24, "available", 23_750, 63),
    (6, "lorry", "KCY 318B", "Isuzu FVZ", "10 tonnes", 27, "on_trip", 241_000, 12),
    (7, "lorry", "KDA 774Z", "Mitsubishi Fuso Fighter", "8 tonnes", 28, "available", 158_600, 30),
    (8, "lorry", "KCU 902H", "Isuzu NPR", "4 tonnes", None, "maintenance", 302_400, -10),
    (9, "pickup", "KDE 145S", "Toyota Hilux", "1 tonne", 20, "available", 77_800, 25),
    (10, "van", "KDF 667L", "Nissan NV350", "14 seats", 30, "available", 51_200, 45),
]

TAXI_ROUTES = [
    ("Westlands", "JKIA", 18, 3200), ("Kilimani", "Wilson Airport", 9, 1500),
    ("Upper Hill", "Westlands", 7, 900), ("CBD", "Karen", 16, 1800),
    ("Lavington", "Two Rivers Mall", 14, 1600), ("JKIA", "Gigiri", 24, 3500),
    ("Kileleshwa", "CBD", 6, 700), ("Runda", "JKIA", 32, 4200),
]
LORRY_ROUTES = [
    ("Limuru farm", "Wakulima Market, Nairobi", 34, 18000, "Eggs and pork delivery"),
    ("Mombasa Road depot", "Ruaka Heights site", 38, 26000, "Cement and steel bars"),
    ("Kitengela ponds", "City Market, Nairobi", 32, 15000, "Fresh tilapia"),
    ("Athi River quarry", "Syokimau road site", 22, 21000, "Ballast and murram"),
    ("Nairobi depot", "Nakuru", 160, 65000, "Animal feed collection"),
    ("Limuru farm", "Naivas DC, Nairobi", 30, 20000, "Broilers for retail"),
]

TASKS = [
    # title, dept, assignee, priority, status, due in days
    ("Submit monthly PAYE and NSSF returns", 2, 5, "high", "in_progress", 3),
    ("Reconcile October M-Pesa collections", 2, 6, "medium", "todo", 6),
    ("Vaccinate broiler batch B-2512 (Gumboro)", 4, 12, "high", "todo", 1),
    ("Order 120 bags of layers mash", 4, 10, "medium", "review", 2),
    ("Replace aerator in Pond 3", 5, 13, "high", "in_progress", -1),
    ("Sample fish weights before harvest", 5, 14, "low", "todo", 9),
    ("Book buyer for finisher pigs in Pen D", 6, 15, "medium", "todo", 12),
    ("Submit Ruaka valuation certificate #7", 7, 19, "high", "review", 4),
    ("Concrete pour – 5th floor slab", 7, 18, "high", "in_progress", 5),
    ("Renew NCA contractor licence", 7, 17, "medium", "todo", 20),
    ("Resume Thika drains after county approval", 8, 21, "medium", "todo", 15),
    ("Service KDD 221A and replace brake pads", 10, 29, "high", "in_progress", 0),
    ("Renew PSV insurance for taxi fleet", 9, 23, "high", "todo", -2),
    ("Onboard two new taxi drivers", 3, 8, "medium", "in_progress", 8),
    ("Draft 2026 staff training calendar", 3, 7, "low", "todo", 25),
    ("Quarterly fire-safety drill", 1, 2, "low", "done", -6),
    ("Update KRA PIN records for casual staff", 2, 5, "low", "done", -10),
    ("Fix leaking roof in Layer house B", 4, 11, "medium", "done", -4),
]

LEAVE = [
    # employee, type, start in days, length, status, reason
    (10, "annual", 6, 5, "pending", "Family visit in Nyeri."),
    (25, "sick", -2, 3, "approved", "Doctor's note attached."),
    (19, "annual", 14, 10, "pending", "December holiday."),
    (5, "compassionate", -20, 3, "approved", "Bereavement."),
    (14, "annual", 3, 2, "pending", "Graduation ceremony."),
    (22, "unpaid", -40, 7, "rejected", "Personal business during peak site works."),
    (8, "maternity", -30, 14, "approved", "Paternity leave."),
    (28, "annual", 21, 7, "pending", "Upcountry travel."),
]


def _months_back(today, n):
    year, month = today.year, today.month - n
    while month <= 0:
        month += 12
        year -= 1
    return year, month


def build(today=None):
    today = today or date.today()
    rng = random.Random(42)
    d = lambda days: today + timedelta(days=days)  # noqa: E731

    data = {"company": dict(COMPANY)}

    data["departments"] = [
        {"id": i, "name": n, "code": c, "division": dv, "description": desc, "head": DEPARTMENT_HEADS.get(i)}
        for i, n, c, dv, desc in DEPARTMENTS
    ]

    on_leave_now = {25, 8}
    employees = []
    for i, first, last, position, dept, etype, salary in EMPLOYEES:
        employees.append(
            {
                "id": i,
                "first_name": first,
                "last_name": last,
                "email": f"{first.lower()}.{last.lower()}@kilele.co.ke",
                "phone": f"+254 7{rng.randint(10, 99)} {rng.randint(100, 999)} {rng.randint(100, 999)}",
                "position": position,
                "department": dept,
                "employment_type": etype,
                "status": "on_leave" if i in on_leave_now else "active",
                "salary": salary,
                "hire_date": d(-rng.randint(60, 2400)).isoformat(),
            }
        )
    data["employees"] = employees

    data["chickens"] = [
        {
            "id": n + 1, "department": 4, "batch_code": code, "breed": breed, "house": house,
            "number": number, "age_in_weeks": age, "purpose": purpose, "mortality": mort,
            "date_acquired": d(-age * 7).isoformat(),
        }
        for n, (code, breed, house, number, age, purpose, mort) in enumerate(CHICKEN_BATCHES)
    ]
    data["fish_ponds"] = [
        {
            "id": n + 1, "department": 5, "pond_name": name, "species": sp, "fish_quantity": qty,
            "size_sqm": size, "stocked_on": d(-ago * 7).isoformat(), "expected_harvest": d(ahead * 7).isoformat(),
        }
        for n, (name, sp, qty, size, ago, ahead) in enumerate(FISH_PONDS)
    ]
    data["pig_pens"] = [
        {"id": n + 1, "department": 6, "pen_name": name, "stage": stage, "number_of_pigs": num, "avg_weight_kg": w}
        for n, (name, stage, num, w) in enumerate(PIG_PENS)
    ]
    data["projects"] = [
        {
            "id": n + 1, "name": name, "client": client, "location": loc, "department": dept, "manager": mgr,
            "budget": budget, "spent": spent, "progress": prog, "status": st,
            "start_date": d(-ago * 7).isoformat(), "end_date": d((length - ago) * 7).isoformat(),
        }
        for n, (name, client, loc, dept, mgr, budget, spent, prog, st, ago, length) in enumerate(PROJECTS)
    ]
    data["vehicles"] = [
        {
            "id": i, "department": 9 if vt in ("taxi", "van") else 10, "vehicle_type": vt, "plate_number": plate,
            "make_model": mm, "capacity": cap, "driver": drv, "status": st, "mileage_km": km,
            "next_service_date": d(svc).isoformat(),
        }
        for i, vt, plate, mm, cap, drv, st, km, svc in VEHICLES
    ]

    # Trips over the last ~6 months, plus a few scheduled ahead.
    trips = []
    trip_id = 1
    taxis = [v for v in VEHICLES if v[1] in ("taxi", "van")]
    lorries = [v for v in VEHICLES if v[1] in ("lorry", "pickup")]
    for days_ago in range(175, -8, -1):
        day = d(-days_ago)
        for _ in range(rng.choice([0, 1, 1, 2])):
            is_lorry = rng.random() < 0.4
            v = rng.choice(lorries if is_lorry else taxis)
            if is_lorry:
                origin, dest, km, fare, purpose = rng.choice(LORRY_ROUTES)
                fuel = round(km * 2 * rng.uniform(55, 70), -1)
            else:
                origin, dest, km, fare = rng.choice(TAXI_ROUTES)
                purpose = rng.choice(["Corporate client", "Airport transfer", "Staff shuttle", "Walk-in hire"])
                fuel = round(km * rng.uniform(14, 18), -1)
            if days_ago < 0:
                status = "scheduled"
            else:
                status = "cancelled" if rng.random() < 0.04 else "completed"
            trips.append(
                {
                    "id": trip_id, "vehicle": v[0], "driver": v[5] or (27 if is_lorry else 24),
                    "origin": origin, "destination": dest, "purpose": purpose, "trip_date": day.isoformat(),
                    "distance_km": km, "revenue": 0 if status == "cancelled" else round(fare * rng.uniform(0.9, 1.15), -1),
                    "fuel_cost": 0 if status == "cancelled" else fuel, "status": status,
                }
            )
            trip_id += 1
    data["trips"] = trips

    data["tasks"] = [
        {
            "id": n + 1, "title": t, "description": "", "department": dept, "assignee": who,
            "priority": pr, "status": st, "due_date": d(due).isoformat(),
        }
        for n, (t, dept, who, pr, st, due) in enumerate(TASKS)
    ]
    data["leave_requests"] = [
        {
            "id": n + 1, "employee": emp, "leave_type": lt, "start_date": d(start).isoformat(),
            "end_date": d(start + length - 1).isoformat(), "status": st, "reason": reason,
        }
        for n, (emp, lt, start, length, st, reason) in enumerate(LEAVE)
    ]

    # Finance: a believable month-by-month ledger for the last six months.
    tx = []
    tx_id = 1

    def add(day, desc, kind, category, division, dept, amount):
        nonlocal tx_id
        tx.append(
            {
                "id": tx_id, "date": day.isoformat(), "description": desc, "kind": kind, "category": category,
                "division": division, "department": dept, "amount": round(amount, -2),
                "reference": f"{'INV' if kind == 'income' else 'PV'}-{today.year % 100}{tx_id:04d}",
            }
        )
        tx_id += 1

    payroll = sum(e[6] for e in EMPLOYEES)
    for back in range(5, -1, -1):
        year, month = _months_back(today, back)
        last_day = today.day if back == 0 else 28
        growth = 1 + (5 - back) * 0.035

        def day(n):
            return date(year, month, min(n, last_day))

        # Agriculture
        add(day(5), "Egg sales – Wakulima Market", "income", "Produce sales", "agriculture", 4, rng.uniform(820_000, 960_000) * growth)
        add(day(18), "Egg sales – Naivas supply contract", "income", "Produce sales", "agriculture", 4, rng.uniform(640_000, 760_000) * growth)
        add(day(22), "Broiler sales – hotels and butcheries", "income", "Produce sales", "agriculture", 4, rng.uniform(700_000, 880_000) * growth)
        if back % 2 == 0:
            add(day(14), "Tilapia harvest – City Market", "income", "Produce sales", "agriculture", 5, rng.uniform(520_000, 690_000))
        if back % 3 == 1:
            add(day(25), "Finisher pigs – Farmers Choice", "income", "Produce sales", "agriculture", 6, rng.uniform(880_000, 1_050_000))
        add(day(3), "Layers and broiler feed – Unga Farm Care", "expense", "Feed", "agriculture", 4, rng.uniform(610_000, 720_000))
        add(day(10), "Fish feed and pond liming", "expense", "Feed", "agriculture", 5, rng.uniform(110_000, 160_000))
        add(day(12), "Pig feed and supplements", "expense", "Feed", "agriculture", 6, rng.uniform(190_000, 240_000))
        add(day(15), "Vaccines and vet services", "expense", "Veterinary", "agriculture", 4, rng.uniform(48_000, 85_000))

        # Construction
        add(day(8), "Ruaka Heights – interim certificate", "income", "Contract payments", "construction", 7, rng.uniform(3_600_000, 4_600_000))
        if back <= 3:
            add(day(20), "Kitengela Arcade – progress payment", "income", "Contract payments", "construction", 7, rng.uniform(1_400_000, 2_000_000))
        add(day(26), "Syokimau road – county payment", "income", "Contract payments", "construction", 8, rng.uniform(1_500_000, 2_300_000))
        add(day(6), "Cement, steel and blocks – Bamburi / Devki", "expense", "Materials", "construction", 7, rng.uniform(2_300_000, 3_000_000) * growth)
        add(day(16), "Casual site labour", "expense", "Labour", "construction", 7, rng.uniform(720_000, 900_000))
        add(day(19), "Ballast, murram and plant hire", "expense", "Materials", "construction", 8, rng.uniform(560_000, 820_000))

        # Transport
        month_trips = [t for t in trips if t["status"] == "completed" and t["trip_date"][:7] == f"{year}-{month:02d}"]
        taxi_rev = sum(t["revenue"] for t in month_trips if t["vehicle"] in {v[0] for v in taxis})
        lorry_rev = sum(t["revenue"] for t in month_trips if t["vehicle"] in {v[0] for v in lorries})
        fuel = sum(t["fuel_cost"] for t in month_trips)
        add(day(28), "Taxi fares – monthly takings", "income", "Transport fares", "transport", 9, taxi_rev + rng.uniform(180_000, 260_000))
        add(day(28), "Haulage invoices", "income", "Haulage", "transport", 10, lorry_rev + rng.uniform(220_000, 320_000))
        add(day(27), "Fuel – Rubis fleet card", "expense", "Fuel", "transport", 10, fuel + rng.uniform(40_000, 70_000))
        add(day(13), "Servicing, tyres and spares", "expense", "Maintenance", "transport", 10, rng.uniform(140_000, 260_000))
        if back == 4:
            add(day(2), "Annual comprehensive & PSV insurance", "expense", "Insurance", "transport", 9, 1_180_000)

        # Head office
        add(day(28), "Staff salaries", "expense", "Payroll", "head_office", 2, payroll)
        add(day(1), "Office rent – Westlands", "expense", "Rent & utilities", "head_office", 1, 280_000)
        add(day(9), "Electricity, water and internet", "expense", "Rent & utilities", "head_office", 1, rng.uniform(68_000, 92_000))

    data["transactions"] = [t for t in tx if t["date"] <= today.isoformat()]
    return data
