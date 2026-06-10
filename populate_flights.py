import mysql.connector
import random

# --- Update these for your database ---
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "madhan@23"
DB_NAME = "skywings"

# --- Major cities ---
indian_cities = [
    "Delhi (DEL)", "Mumbai (BOM)", "Chennai (MAA)", "Bangalore (BLR)", "Hyderabad (HYD)"
]
world_cities = [
    "London (LHR)", "New York (JFK)", "Dubai (DXB)", "Singapore (SIN)", "Paris (CDG)"
]

# --- Typical expensive flight prices (in INR) ---
base_prices = [29999, 31299, 28499, 33999, 27899]

# --- Generate unique flight codes ---
def flight_code(num):
    return f"SW{200+num}"

# --- Generate times ---
def rand_time(start="00:00"):
    hour = random.randint(0, 23)
    minute = random.choice([0, 15, 30, 45])
    return f"{hour:02d}:{minute:02d}"

def random_duration():
    # Duration 7–10 hours for overseas
    hours = random.randint(7, 10)
    minutes = random.choice([0, 15, 30])
    return hours, minutes

# --- Database populate logic ---
def populate_flights():
    con = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME
    )
    cur = con.cursor()
    idx = 0
    inserts = []
    for src in indian_cities:
        for dst in world_cities:
            if src != dst:
                for flight_num in range(3):  # 3 flights each route
                    # India to World
                    fc = flight_code(idx)
                    depart = rand_time()
                    dur_h, dur_m = random_duration()
                    # Calculate arrive time
                    dh, dm = map(int, depart.split(":"))
                    ah = (dh + dur_h + ((dm+dur_m)//60)) % 24
                    am = (dm + dur_m) % 60
                    arrive = f"{ah:02d}:{am:02d}"
                    price = random.choice(base_prices)
                    inserts.append((fc, src, dst, depart, arrive, price, None))
                    idx += 1

    for dst in indian_cities:
        for src in world_cities:
            if src != dst:
                for flight_num in range(3):  # 3 flights each route
                    # World to India
                    fc = flight_code(idx)
                    depart = rand_time()
                    dur_h, dur_m = random_duration()
                    dh, dm = map(int, depart.split(":"))
                    ah = (dh + dur_h + ((dm+dur_m)//60)) % 24
                    am = (dm + dur_m) % 60
                    arrive = f"{ah:02d}:{am:02d}"
                    price = random.choice(base_prices)
                    inserts.append((fc, src, dst, depart, arrive, price, None))
                    idx += 1

    cur.executemany("""
        INSERT INTO flight
        (id, source, destination, depart_time, arrive_time, price, gate_assigned)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, inserts)

    con.commit()
    cur.close()
    con.close()
    print(f"Populated {len(inserts)} international flights!")

if __name__ == "__main__":
    populate_flights()
