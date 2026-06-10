# -------------------------------------------
# SkyWings Airline Management System
# Final Project Code - Ordered and Commented
# -------------------------------------------

# ---------- Import Statements ----------
import flet as ft
import mysql.connector
import random
import string
import hashlib
import os
import base64
import datetime
import webbrowser
import io

from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
import matplotlib.pyplot as plt
from PIL import Image
import qrcode

# ---------- Database Configuration ----------
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "Aarie@05"
DB_NAME = "Skywings"

# ---------- Database Setup SQL ----------
"""
CREATE DATABASE IF NOT EXISTS skywings;
USE skywings;

CREATE TABLE IF NOT EXISTS customer (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    phone VARCHAR(20),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS flight (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source VARCHAR(50),
    destination VARCHAR(50),
    depart_time VARCHAR(20),
    arrive_time VARCHAR(20),
    price INT,
    gate_assigned VARCHAR(10) DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS booking (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    flight_id INT,
    ticket_code VARCHAR(10),
    seat VARCHAR(4),
    passenger_name VARCHAR(50),
    passport_number VARCHAR(20),
    checked_in BOOLEAN DEFAULT 0,
    baggage_info VARCHAR(100) DEFAULT '',
    special_request VARCHAR(100) DEFAULT '',
    FOREIGN KEY (customer_id) REFERENCES customer(id),
    FOREIGN KEY (flight_id) REFERENCES flight(id)
);

CREATE TABLE IF NOT EXISTS staff (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    phone VARCHAR(20),
    username VARCHAR(50) UNIQUE,
    password VARCHAR(100)
);
"""
# ---------- Image Assets ----------
Home = "E:/aarie/Skywings final/assets/Home.png"
staff = "E:/aarie/Skywings final/assets/Staff.png"
login = "E:/aarie/Skywings final/assets/login.jpg"
signup = "E:/aarie/Skywings final/assets/signup.png"
adminwel = "E:/aarie/Skywings final/assets/adminwel.png"
admin = "E:/aarie/Skywings final/assets/admin.png"
addemp = "E:/aarie/Skywings final/assets/addemp.jpg"
stafflog = "E:/aarie/Skywings final/assets/stafflog.png"
pax = "E:/aarie/Skywings final/assets/pax.jpg"
pay = "E:/aarie/Skywings final/assets/pay.png"
seatimg = "E:/aarie/Skywings final/assets/seat.png"
success = "E:/aarie/Skywings final/assets/success.png"
dash = "E:/aarie/Skywings final/assets/dash.jpg"
hist = "E:/aarie/Skywings final/assets/hist.png"
pdfbg = "E:/aarie/Skywings final/assets/pdfbg.png"
pdflo = "E:/aarie/Skywings final/assets/pdflo.png"
# ---------- Global State ----------
tab_selected = [0]   # For staff portal tabs

# ===============================
#        DATABASE FUNCTIONS
# ===============================

def get_db():
    """Establish a database connection and return it."""
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME
    )

def hash_password(password):
    """Hash a password with a random salt using sha256."""
    salt = os.urandom(16)
    pwd_hash = hashlib.sha256(salt + password.encode('utf-8')).hexdigest()
    return f"{salt.hex()}${pwd_hash}"

def verify_password(stored_password, provided_password):
    """Verify password by matching the hash with stored salt/hash."""
    try:
        salt_hex, pwd_hash = stored_password.split('$')
        salt = bytes.fromhex(salt_hex)
        check_hash = hashlib.sha256(salt + provided_password.encode('utf-8')).hexdigest()
        return check_hash == pwd_hash
    except Exception:
        return False

def check_user(email, password):
    """Authenticate a customer by email and password."""
    con = get_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT * FROM customer WHERE email=%s", (email,))
    user = cur.fetchone()
    con.close()
    return user if user and verify_password(user["password"], password) else None

def create_user(name, phone, email, password):
    """Add a new customer to database."""
    con = get_db()
    cur = con.cursor()
    try:
        hashed_pwd = hash_password(password)
        cur.execute(
            "INSERT INTO customer (name, phone, email, password) VALUES (%s, %s, %s, %s)",
            (name, phone, email, hashed_pwd)
        )
        con.commit()
        return True
    except mysql.connector.errors.IntegrityError:
        return False
    finally:
        con.close()

def update_flight_price(fid, new_price):
    con = get_db()
    cur = con.cursor()
    cur.execute("UPDATE flight SET price=%s WHERE id=%s", (new_price, fid))
    con.commit()
    con.close()

def get_flights(source=None, destination=None):
    """Return flights. If source/destination provided, filter accordingly."""
    con = get_db()
    cur = con.cursor(dictionary=True)
    if source and destination:
        cur.execute("SELECT * FROM flight WHERE source=%s AND destination=%s", (source, destination))
    else:
        cur.execute("SELECT * FROM flight")
    flights = cur.fetchall()
    con.close()
    return flights

def get_flight_by_id(fid):
    con = get_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT * FROM flight WHERE id=%s", (fid,))
    flight = cur.fetchone()
    con.close()
    return flight

def get_total_flights():
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM flight")
    count = cur.fetchone()[0]
    con.close()
    return count

def get_recent_passengers(limit=5):
    con = get_db()
    cur = con.cursor(dictionary=True)
    cur.execute("""
        SELECT b.passenger_name, b.ticket_code, f.source, f.destination
        FROM booking b
        JOIN flight f ON b.flight_id = f.id
        ORDER BY b.id DESC
        LIMIT %s
    """, (limit,))
    passengers = cur.fetchall()
    con.close()
    return passengers

def get_revenue_report():
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT SUM(f.price) FROM booking b JOIN flight f ON b.flight_id = f.id")
    total_income = cur.fetchone()[0]
    con.close()
    return total_income or 0

def get_flight_revenue_data():
    con = get_db()
    cur = con.cursor()
    cur.execute("""
        SELECT f.id, SUM(f.price) as revenue
        FROM booking b
        JOIN flight f ON b.flight_id = f.id
        GROUP BY f.id
        ORDER BY f.id
    """)
    data = cur.fetchall()
    con.close()
    flight_ids = [row[0] for row in data]
    flight_revenue = [row[1] for row in data]
    return flight_ids, flight_revenue

def create_revenue_graph():
    """Draw flight revenue graph, return as base64 PNG."""
    flight_ids, flight_revenue = get_flight_revenue_data()
    if not flight_ids or not flight_revenue:
        return None
    markers, colors = [], []
    for i in range(len(flight_revenue)):
        if i == 0 or flight_revenue[i] >= flight_revenue[i-1]:
            markers.append('+'); colors.append('green')
        else:
            markers.append('x'); colors.append('red')
    plt.figure(figsize=(6,3))
    for x, y, m, c in zip(flight_ids, flight_revenue, markers, colors):
        plt.scatter(x, y, marker=m, color=c, s=120)
        plt.text(x, y+100, f"{y}", ha='center', fontsize=8)
    plt.plot(flight_ids, flight_revenue, linestyle='--', color='blue', alpha=0.5)
    plt.title("Flight Revenue Trend")
    plt.xlabel("Flight ID")
    plt.ylabel("Revenue (₹)")
    plt.tight_layout()
    plt.grid(True)
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)
    img_bytes = buf.read()
    buf.close()
    return base64.b64encode(img_bytes).decode('utf-8')

# ===============================
#      PDF and Utility Functions
# ===============================

def generate_boarding_pass_pdf(flight, bookings, date, filename=None):
    """Generate a PDF boarding pass for given bookings and save to disk."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    width, height = letter
    # Set your logo/background paths
    logo_path = pdflo
    bg_image_path = pdfbg

    y_start = height - 120
    card_height = 140
    card_width = width - 80
    card_x = 40

    cards_per_page = 3
    vertical_gap = 40

    for idx, b in enumerate(bookings):
        if idx % cards_per_page == 0:
            if idx != 0:
                c.showPage()
            if bg_image_path:
                try:
                    c.drawImage(bg_image_path, 0, 0, width=width, height=height, mask='auto')
                except Exception as e:
                    print(f"Background image could not be loaded: {e}")
            c.setFillColorRGB(0.12, 0.23, 0.39)
            c.setFont("Helvetica-Bold", 27)
            c.drawCentredString(width / 2, height - 42, "E-Boarding Pass")
            try:
                if logo_path:
                    c.drawImage(
                        logo_path,
                        width // 2 - 76,
                        height - 140,
                        width=175,
                        height=128,
                        mask='auto',
                        preserveAspectRatio=True,
                        anchor='c'
                    )
            except Exception:
                pass

        pos_in_page = idx % cards_per_page
        y = y_start - pos_in_page * (card_height + vertical_gap)
        card_y = y - card_height

        # Card rectangle
        c.setStrokeColorRGB(0.12, 0.23, 0.39)
        c.setLineWidth(2)
        c.setFillColorRGB(0.90, 0.95, 1)
        c.roundRect(card_x, card_y, card_width, card_height, 16, fill=1, stroke=1)

        # Flight number from ticket code
        ticket_code = str(b.get('tcode', ''))
        flight_number = get_flight_number_by_ticket_code(ticket_code)
        c.setFillColorRGB(0.12, 0.23, 0.39)
        c.setFont("Helvetica-Bold", 15)
        c.drawString(card_x + 15, card_y + card_height - 20, f"Flight: {flight_number}")
        c.drawRightString(card_x + card_width - 18, card_y + card_height - 20, "ECONOMY CLASS")

        # Other details...
        c.setFont("Helvetica-Bold", 12)
        c.drawString(card_x + 18, card_y + card_height - 44, "AIRLINE:")
        c.setFont("Helvetica", 12)
        c.drawString(card_x + 92, card_y + card_height - 44, str(flight.get("airline", "SkyWings")).upper())
        c.setFont("Helvetica-Bold", 12)
        c.drawString(card_x + 12, card_y + card_height - 62, "PASSENGER:")
        c.setFont("Helvetica", 12)
        c.drawString(card_x + 97, card_y + card_height - 62, str(b.get("name", "--")).upper())

        fromto_y = card_y + card_height - 44
        c.setFont("Helvetica-Bold", 12)
        c.drawString(card_x + 220, fromto_y, "FROM:")
        c.setFont("Helvetica", 12)
        c.drawString(card_x + 270, fromto_y, f'{flight.get("source", "--")}')
        c.setFont("Helvetica-Bold", 12)
        c.drawString(card_x + 400, fromto_y, "TO:")
        c.setFont("Helvetica", 12)
        c.drawString(card_x + 425, fromto_y, f'{flight.get("destination", "--")}')

        dep_time = str(flight.get("depart_time", "--"))
        arr_time = str(flight.get("arrive_time", "--"))
        c.setFont("Helvetica-Bold", 17)
        c.drawCentredString(card_x + card_width / 2 - 35, card_y + card_height - 20, dep_time)
        c.drawCentredString(card_x + card_width / 2 + 55, card_y + card_height - 20, arr_time)

        # Grid details
        grid_y_label = card_y + card_height - 92
        grid_y_value = card_y + card_height - 108
        x0 = card_x + 18
        steps = [0, 110, 210, 270, 340]

        labels = ["DEPARTURE", "ARRIVAL", "GATE", "SEAT", "TICKET"]
        vals = [
            str(date),
            str(date),
            str(flight.get("gate_assigned", "--")),
            str(b.get('seat', "--")),
            str(b.get('tcode', "--"))
        ]
        for i, lbl in enumerate(labels):
            c.setFont("Helvetica-Bold", 9)
            c.setFillColorRGB(0.12, 0.23, 0.39)
            c.drawString(x0 + steps[i], grid_y_label, lbl)
            c.setFont("Helvetica", 10.7)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(x0 + steps[i], grid_y_value, vals[i])

        # Add QR code for ticket
        qr_img = qrcode.make(vals[-1])
        if hasattr(qr_img, "get_image"):
            qr_img = qr_img.get_image()
        qr_img_reader = ImageReader(qr_img)
        c.drawImage(qr_img_reader, card_x + card_width - 77, card_y + 19, width=65, height=65, mask='auto')

        c.setFillColorRGB(0.40, 0.40, 0.40)
        c.setFont("Helvetica-Oblique", 8.5)
        c.drawString(card_x + 18, card_y + 12, "Gate closes 15 min before departure. Bring valid ID and ticket code.")

    c.save()
    buf.seek(0)
    documents_folder = os.path.expanduser("~/Documents")
    if not filename:
        filename = os.path.join(documents_folder, "boarding_pass.pdf")
    with open(filename, "wb") as f:
        f.write(buf.read())
    print(f"Boarding pass PDF saved at {filename}")
    return filename

def get_flight_number_by_ticket_code(ticket_code):
    con = get_db()
    cur = con.cursor()
    cur.execute(
        "SELECT f.id FROM booking b JOIN flight f ON b.flight_id=f.id WHERE b.ticket_code=%s",
        (ticket_code,)
    )
    row = cur.fetchone()
    con.close()
    return str(row[0]) if row else "--"

def get_total_bookings():
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM booking")
    total = cur.fetchone()[0]
    con.close()
    return total

def book_flight(customer_id, flight_id, ticket_code, seat, passenger_name, passport_number):
    con = get_db()
    cur = con.cursor()
    cur.execute(
        "INSERT INTO booking (customer_id, flight_id, ticket_code, seat, passenger_name, passport_number) VALUES (%s, %s, %s, %s, %s, %s)",
        (customer_id, flight_id, ticket_code, seat, passenger_name, passport_number)
    )
    con.commit()
    con.close()

def get_booking_history(customer_id):
    con = get_db()
    cur = con.cursor(dictionary=True)
    cur.execute("""
        SELECT b.id,
               f.source,
               f.destination,
               f.depart_time,
               f.arrive_time,
               f.price,
               b.ticket_code,
               b.seat
        FROM booking b
        JOIN flight f ON b.flight_id = f.id
        WHERE b.customer_id = %s
        ORDER BY b.id DESC
        """, (customer_id,))
    bookings = cur.fetchall()
    con.close()
    return bookings

def get_booking_by_id(bid):
    con = get_db()
    cur = con.cursor(dictionary=True)
    cur.execute("""
        SELECT b.*, f.source, f.destination, f.depart_time, f.arrive_time, f.price
        FROM booking b
        JOIN flight f ON b.flight_id=f.id
        WHERE b.id=%s
    """, (bid,))
    booking = cur.fetchone()
    con.close()
    return booking

def get_booking_by_ticket_code(ticket_code):
    con = get_db()
    cur = con.cursor(dictionary=True)
    cur.execute("""
        SELECT b.*, f.source, f.destination, f.depart_time, f.arrive_time, f.price
        FROM booking b
        JOIN flight f ON b.flight_id=f.id
        WHERE b.ticket_code=%s
    """, (ticket_code,))
    booking = cur.fetchone()
    con.close()
    return booking

def update_checkin_status(booking_id, checked_in=True):
    con = get_db()
    cur = con.cursor()
    cur.execute("UPDATE booking SET checked_in=%s WHERE id=%s", (checked_in, booking_id))
    con.commit()
    con.close()

def update_booking_info(booking_id, baggage_info, special_request):
    con = get_db()
    cur = con.cursor()
    cur.execute(
        "UPDATE booking SET baggage_info=%s, special_request=%s WHERE id=%s",
        (baggage_info, special_request, booking_id)
    )
    con.commit()
    con.close()

def assign_gate_to_flight(flight_id, gate_no):
    con = get_db()
    cur = con.cursor()
    cur.execute("UPDATE flight SET gate_assigned=%s WHERE id=%s", (gate_no, flight_id))
    con.commit()
    con.close()

def get_flights_by_search(search_term):
    con = get_db()
    cur = con.cursor(dictionary=True)
    cur.execute(
        "SELECT * FROM flight WHERE source LIKE %s OR destination LIKE %s OR id LIKE %s",
        (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%")
    )
    flights = cur.fetchall()
    con.close()
    return flights

# =========== Password Utility for UI ===========
def password_field(label="Password", width=300):
    password_visible = [False]
    pw_field = ft.TextField(
        label=label,
        password=True,
        width=width,
        suffix=ft.IconButton(
            icon=ft.Icons.REMOVE_RED_EYE,
            tooltip="Show/Hide Password",
            on_click=lambda e: toggle_password()
        )
    )
    def toggle_password():
        password_visible[0] = not password_visible[0]
        pw_field.password = not password_visible[0]
        pw_field.suffix.icon = (
            ft.Icons.REMOVE_RED_EYE if not password_visible[0] else ft.Icons.VISIBILITY_OFF
        )
        pw_field.update()
    return pw_field

# =========== Employee & Staff ===========
def add_employee(name, phone, username, password):
    con = get_db()
    cur = con.cursor()
    try:
        hashed_pwd = hash_password(password)
        cur.execute(
            "INSERT INTO staff (name, phone, username, password) VALUES (%s, %s, %s, %s)",
            (name, phone, username, hashed_pwd)
        )
        con.commit()
        return True
    except mysql.connector.errors.IntegrityError:
        return False
    finally:
        con.close()

def check_staff_login(username, password):
    con = get_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT * FROM staff WHERE username=%s", (username,))
    staff = cur.fetchone()
    con.close()
    if staff and verify_password(staff["password"], password):
        return staff
    return None

# ===============================
#         UI APPLICATION
# ===============================

def main(page: ft.Page):
    # --- Window Setup ---
    page.title = "SkyWings Airline Management System"
    page.window_width = 500
    page.window_height = 700
    page.bgcolor = ft.Colors.BLUE_100
    page.update()

    # --- State Variables ---
    user = {"id": None, "name": None, "email": None}         # For logged-in customer
    staff_user = {"id": None, "name": None, "username": None}# For logged-in staff
    superadmin_logged = [False]                              # Track superadmin login

    # --- Routing Helpers ---
    def go_to_home(_=None):
        page.views.clear()
        page.views.append(home_view())
        page.update()

    def go_to_login(_=None):
        page.views.clear()
        page.views.append(login_view())
        page.update()

    def go_to_signup(_=None):
        page.views.clear()
        page.views.append(signup_view())
        page.update()

    def go_to_dashboard(_=None):
        page.views.clear()
        page.views.append(dashboard_view(page))
        page.update()

    def go_to_booking_history(_=None):
        page.views.clear()
        page.views.append(booking_history_view())
        page.update()

    def go_to_admin_login(_=None):
        page.views.clear()
        page.views.append(admin_login_view())
        page.update()

    def go_to_superadmin_portal(_=None):
        page.views.clear()
        page.views.append(superadmin_portal())
        page.update()

    def go_to_add_employee(_=None):
        page.views.append(add_employee_view())
        page.update()

    def go_to_staff_login(_=None):
        page.views.clear()
        page.views.append(staff_login_view())
        page.update()

    def go_to_staff_dashboard(_=None):
        page.views.clear()
        page.views.append(staff_dashboard_view())
        page.update()

    # --- Home/Portal UI ---
    def home_view():
        return ft.View(
            "/",
            [
                ft.Stack([
                    ft.Image(
                        src=Home,
                        fit=ft.ImageFit.COVER,
                        expand=True,
                        width=float('inf'),
                        height=float('inf'),
                        opacity=1
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("SkyWings", size=36, weight="bold", color=ft.Colors.BLUE_900),
                            ft.Text("Choose your portal:", size=18),
                            ft.ElevatedButton("User", on_click=go_to_login, width=150),
                            ft.ElevatedButton("Staff", on_click=go_to_staff_login, width=150),
                            ft.ElevatedButton("Admin", on_click=go_to_admin_login, width=150)
                        ], horizontal_alignment="center", alignment="center"),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ], expand=True
                )]
        )

    # --- Staff Dashboard UI ---
    def staff_dashboard_view():
        def reload_tab(idx):
            tab_selected[0] = idx
            page.views.clear()
            page.views.append(staff_dashboard_view())
            page.update()

        # Tab: Check-In
        def checkin_tab():
            search_bid = ft.TextField(label="Booking ID / Ticket Code", width=170)
            search_btn = ft.ElevatedButton("Search", width=70)
            msg = ft.Text("", color=ft.Colors.RED)
            display_row = ft.Row()
            action_row = ft.Row()
            booking_data = [None]

            def staff_checkin_search(_):
                bid_or_code = search_bid.value.strip()
                if not bid_or_code:
                    msg.value = "Enter booking ID or ticket code!"
                    page.update()
                    return
                if bid_or_code.isdigit():
                    b = get_booking_by_id(int(bid_or_code))
                else:
                    b = get_booking_by_ticket_code(bid_or_code)
                if not b:
                    msg.value = "Booking not found."
                    booking_data[0] = None
                    display_row.controls = []
                    action_row.controls = []
                else:
                    booking_data[0] = b
                    msg.value = ""
                    try:
                        baggage_count = [int(b.get('baggage_info', '0'))]
                    except:
                        baggage_count = [0]
                    baggage_text = ft.Text(str(baggage_count[0]), size=20, weight="bold")
                    def inc_bag(_):
                        baggage_count[0] += 1
                        baggage_text.value = str(baggage_count[0])
                        page.update()
                    def dec_bag(_):
                        if baggage_count[0] > 0:
                            baggage_count[0] -= 1
                            baggage_text.value = str(baggage_count[0])
                            page.update()
                    display_row.controls = [
                        ft.Text(f"Name: {b['passenger_name']}", width=140),
                        ft.Text(f"Seat: {b['seat']}", width=60),
                        ft.Text("No. of Baggages:", color=ft.Colors.BLUE_800),
                        ft.IconButton(ft.Icons.REMOVE, on_click=dec_bag),
                        baggage_text,
                        ft.IconButton(ft.Icons.ADD, on_click=inc_bag),
                        ft.Text(f"Status: {'Checked-In' if b.get('checked_in') else 'Not Checked-In'}", width=120,
                                color=(ft.Colors.GREEN if b.get('checked_in') else ft.Colors.RED)),
                        ft.Text(f"Special: {b.get('special_request', 'No') or 'No'}", width=140)
                    ]
                    action_row.controls = [
                        ft.ElevatedButton(
                            "Check-In" if not b.get('checked_in') else "Checked-In",
                            bgcolor=(ft.Colors.GREEN_400 if b.get('checked_in') else ft.Colors.BLUE_400),
                            disabled=b.get('checked_in', False),
                            on_click=lambda e: do_checkin(b['id'])
                        )
                    ]
                page.update()

            def do_checkin(bid):
                update_checkin_status(bid, True)
                msg.value = "Checked-In successfully."
                staff_checkin_search(None)

            search_btn.on_click = staff_checkin_search

            return ft.Column([
                ft.Text("Staff Check-In Panel", size=24, weight="bold", color=ft.Colors.BLUE_700),
                ft.Row([search_bid, search_btn]),
                msg,
                ft.Divider(),
                display_row,
                action_row,
            ], alignment="center", horizontal_alignment="center")

        # Tab: Gate Assign
        def gate_assign_tab():
            search_field = ft.TextField(label="Search Flight (ID, Source, Dest)", width=250)
            suggestion_col = ft.Column(spacing=4)
            gate_layout_col = ft.Column([])
            msg = ft.Text("", color=ft.Colors.RED)
            assigned_info_col = ft.Column([])

            selected_flight = [None]
            gate_selected = [None]

            def flight_suggest(_):
                term = search_field.value.strip()
                if not term:
                    suggestion_col.controls.clear()
                    msg.value = ""
                else:
                    suggestion_col.controls.clear()
                    flights = get_flights_by_search(term)
                    for f in flights[:7]:
                        suggestion_col.controls.append(ft.ElevatedButton(
                            f"{f['id']}: {f['source']}→{f['destination']} ({f['depart_time']})",
                            on_click=lambda e, ff=f: select_flight(ff)
                        ))
                    msg.value = "" if flights else "No matches found."
                page.update()

            def select_flight(f):
                selected_flight[0] = f
                msg.value = f"Select a gate for Flight {f['id']}"
                suggestion_col.controls.clear()
                assigned_info_col.controls.clear()
                draw_gate_layout()
                page.update()

            def draw_gate_layout():
                gates = [f"G{i}" for i in range(1, 9)] + [f"G{i}" for i in range(9, 17)]
                row1 = [make_gate_btn(g, 1) for g in gates[:8]]
                row2 = [
                    ft.Row([make_gate_btn("G17", 2), ft.Container(width=440), make_gate_btn("G18", 2)],
                           alignment="spaceBetween")
                ]
                row3 = [make_gate_btn(g, 3) for g in gates[8:]]
                gate_layout_col.controls = [
                    ft.Text("Select Gate:", size=18, color=ft.Colors.BLUE_600),
                    ft.Row(row1, alignment="center"),
                    *row2,
                    ft.Row(row3, alignment="center")
                ]

            def make_gate_btn(gate, row):
                color = ft.Colors.GREY_200
                if gate_selected[0] == gate:
                    color = ft.Colors.GREEN_400
                return ft.ElevatedButton(
                    gate, width=60, height=34, bgcolor=color,
                    on_click=lambda e, g=gate: select_gate(g)
                )

            def select_gate(gate_no):
                gate_selected[0] = gate_no
                draw_gate_layout()
                assigned_info_col.controls.clear()
                assigned_info_col.controls.append(ft.ElevatedButton("Assign Gate", on_click=assign_gate))
                page.update()

            def assign_gate(_):
                assign_gate_to_flight(selected_flight[0]['id'], gate_selected[0])
                msg.value = f"Gate {gate_selected[0]} assigned to Flight {selected_flight[0]['id']}"
                assigned_info_col.controls.clear()
                def post_to_notice_tab(_):
                    tab_selected[0] = 2  # Noticeboard tab
                    page.views.clear()
                    page.views.append(staff_dashboard_view())
                    page.snack_bar = ft.SnackBar(ft.Text(
                        f"Flight {selected_flight[0]['id']} will arrive at gate {gate_selected[0]}. (Paste this in notice.)"),
                        open=True)
                    page.update()
                assigned_info_col.controls.append(ft.Column([
                    ft.Text(f"Gate {gate_selected[0]} assigned successfully!", color=ft.Colors.GREEN, size=22),
                    ft.Text(f"Flight {selected_flight[0]['id']} will arrive at gate {gate_selected[0]}"),
                    ft.ElevatedButton("Post to Noticeboard", on_click=post_to_notice_tab),
                    ft.ElevatedButton("Back to Home", on_click=go_to_staff_dashboard)
                ]))
                page.update()

            search_field.on_change = flight_suggest
            return ft.Column([
                ft.Text("Staff Gate Assignment Panel", size=24, weight="bold", color=ft.Colors.BLUE_700),
                search_field,
                msg,
                suggestion_col,
                ft.Divider(),
                gate_layout_col,
                assigned_info_col
            ], alignment="center", horizontal_alignment="center")

        # Tab: Noticeboard
        def notice_board_tab():
            notice_msg = ft.TextField(label="Enter notice for flight panel", width=250)
            notice_response = ft.Text("")
            def post_notice(_):
                if notice_msg.value.strip():
                    notice_response.value = "Your message posted in flight panel."
                    notice_response.color = ft.Colors.GREEN
                    notice_msg.value = ""
                else:
                    notice_response.value = "Message cannot be empty."
                    notice_response.color = ft.Colors.RED
                page.update()
            return ft.Column([
                ft.Text("Post a Notice to Flight Panel", size=24, weight="bold", color=ft.Colors.BLUE_700),
                notice_msg,
                ft.ElevatedButton("Post to Noticeboard", on_click=post_notice),
                notice_response
            ], alignment="center", horizontal_alignment="center")

        tab_names = ["Check-In", "Gate Assign", "Noticeboard"]
        tab_content = [
            checkin_tab(),
            gate_assign_tab(),
            notice_board_tab()
        ]
        tabs = [
            ft.ElevatedButton(
                n,
                on_click=lambda e, idx=idx: reload_tab(idx),
                bgcolor=ft.Colors.BLUE_300 if tab_selected[0] == idx else ft.Colors.GREY_100,
                color=ft.Colors.BLACK
            )
            for idx, n in enumerate(tab_names)
        ]
        logout_btn = ft.TextButton("Logout", on_click=lambda e: [staff_user.clear(), go_to_home()])
        return ft.View(
            "/staffdash",
            [
                ft.AppBar(title=ft.Text(f"Staff Dashboard - {staff_user.get('name', 'Staff')}"), actions=[logout_btn]),
                ft.Stack([
                    ft.Image(
                        src=staff,
                        fit=ft.ImageFit.COVER,
                        expand=True,
                        width=float('inf'),
                        height=float('inf'),
                        opacity=0.55
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Row(tabs + [ft.Container(width=30)], alignment="center"),
                            ft.Divider(),
                            tab_content[tab_selected[0]],
                        ], alignment="center", horizontal_alignment="center"),
                        alignment=ft.alignment.center,
                        expand=True
                    ),
                ], expand=True),
            ]
        )

    def login_view():
        email = ft.TextField(label="Email", width=300)
        pw = password_field(label="Password", width=300)
        msg = ft.Text("", color=ft.Colors.RED)

        def do_login(_):
            u = check_user(email.value, pw.value)
            if u:
                user.update({"id": u["id"], "name": u["name"], "email": u["email"]})
                go_to_dashboard()
            else:
                msg.value = "Invalid email or password."
                page.update()

        return ft.View(
            "/login",
            [
                ft.Stack([
                    ft.Image(
                        src=login,
                        fit=ft.ImageFit.COVER,
                        opacity=0.79
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("User Login", size=24, weight="bold"),
                            email, pw,
                            ft.ElevatedButton("Login", on_click=do_login, width=120),
                            msg,
                            ft.TextButton("New User? Sign Up", on_click=go_to_signup)
                        ], horizontal_alignment="center", alignment="center", spacing=15),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ]
                )
            ]
        )

    def signup_view():
        name = ft.TextField(label="Name", width=280)
        phone = ft.TextField(label="Phone No.", width=280)
        email = ft.TextField(label="Email", width=280)
        pw = ft.TextField(label="Password", password=True, width=280)
        msg = ft.Text("", color=ft.Colors.RED)

        def is_valid_email(email):
            if "@" not in email or "." not in email:
                return False
            at = email.index("@")
            dot = email.rindex(".")
            return at > 0 and dot > at and dot < len(email) - 1

        def do_signup(_):
            if not all([name.value, phone.value, email.value, pw.value]):
                msg.value = "All fields required."
                msg.color = ft.Colors.RED
            elif not is_valid_email(email.value.strip()):
                msg.value = "Enter a valid email address."
                msg.color = ft.Colors.RED
            elif create_user(name.value, phone.value, email.value, pw.value):
                msg.value = "Sign up successful! Please login."
                msg.color = ft.Colors.GREEN
            else:
                msg.value = "Email already registered."
                msg.color = ft.Colors.RED
            page.update()

        return ft.View(
            "/signup",
            [ft.Stack([
                ft.Image(
                    src=signup,
                    fit=ft.ImageFit.COVER,
                    opacity=0.55
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Sign Up", size=24, weight="bold"),
                        name, phone, email, pw,
                        ft.ElevatedButton("Sign Up", on_click=do_signup, width=120),
                        msg,
                        ft.TextButton("Back to Login", on_click=go_to_login)
                    ], horizontal_alignment="center", alignment="center", spacing=12),
                    alignment=ft.alignment.center,
                    expand=True
                )
            ]
            )])

    def admin_login_view():
        uname = ft.TextField(label="Username", width=300)
        pw = password_field(label="Password", width=300)
        msg = ft.Text("", color=ft.Colors.RED)

        def do_admin_login(_):
            if uname.value == "superadmin" and pw.value == "superadmin123":
                superadmin_logged[0] = True
                go_to_superadmin_portal()
            else:
                msg.value = "Invalid Superadmin credentials."
                page.update()

        return ft.View(
            "/adminlogin",
            [
                ft.Stack([
                    ft.Image(
                        src=adminwel,
                        fit=ft.ImageFit.COVER,
                        opacity=0.7
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Superadmin Login", size=24, weight="bold"),
                            uname, pw,
                            ft.ElevatedButton("Login", on_click=do_admin_login, width=150),
                            msg,
                            ft.TextButton("Back to Home", on_click=go_to_home)
                        ], horizontal_alignment="center", alignment="center", spacing=15),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ]
                )])

    def superadmin_portal():
        revenue = get_revenue_report()
        total_flights = get_total_flights()
        recent_pass = get_recent_passengers()
        total_bookings = get_total_bookings()
        graph_base64 = create_revenue_graph()
        graph_img = (
            ft.Image(
                src_base64=graph_base64,
                width=400,
                height=200,
                fit=ft.ImageFit.CONTAIN
            ) if graph_base64 else ft.Text("No revenue data to plot.")
        )

        def logout(_):
            superadmin_logged[0] = False
            go_to_home()

        return ft.View(
            "/superadmin",
            [
                ft.AppBar(title=ft.Text("Superadmin Portal"), actions=[
                    ft.TextButton("Add Employee", on_click=go_to_add_employee),
                    ft.TextButton("Logout", on_click=logout)
                ]),
                ft.Stack([
                    ft.Image(
                        src=admin,
                        fit=ft.ImageFit.COVER,
                        opacity=0.7
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Dashboard", size=22, weight="bold"),
                            ft.Text(f"Total Revenue: ₹{revenue}", size=18, color=ft.Colors.GREEN),
                            ft.Text(f"Total Flights on Fleet: {total_flights}", size=18),
                            ft.Text(f"Total Bookings: {total_bookings}", size=18),
                            ft.Text("Recent Passengers:", size=16),
                            ft.Column([
                                ft.Text(
                                    f"{p['passenger_name']} - {p['ticket_code']} ({p['source']} → {p['destination']})")
                                for p in recent_pass
                            ], spacing=6),
                            ft.Text("Flight Revenue Trend:", size=16, weight="bold"),
                            graph_img,
                        ], horizontal_alignment="center", spacing=16),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ])
            ]
        )

    def add_employee_view():
        name = ft.TextField(label="Employee Name", width=250)
        phone = ft.TextField(label="Phone Number", width=250)
        uname = ft.TextField(label="Username", width=250)
        pw = ft.TextField(label="Password", password=True, width=250)
        msg = ft.Text("")

        def do_add_emp(_):
            if all([name.value, phone.value, uname.value, pw.value]):
                if add_employee(name.value, phone.value, uname.value, pw.value):
                    msg.value = "Employee added successfully."
                    msg.color = ft.Colors.GREEN
                else:
                    msg.value = "Username already exists."
                    msg.color = ft.Colors.RED
            else:
                msg.value = "Fill all fields."
                msg.color = ft.Colors.RED
            page.update()

        def exit_add_emp(_):
            page.views.pop()
            go_to_superadmin_portal()

        return ft.View(
            "/addemployee",
            [
                ft.Stack([
                    ft.Image(
                        src=addemp,
                        fit=ft.ImageFit.COVER,
                        opacity=0.7
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Add Employee", size=22, weight="bold"),
                            name, phone, uname, pw,
                            ft.ElevatedButton("Add", on_click=do_add_emp, width=120),
                            msg,
                            ft.TextButton("Exit", on_click=exit_add_emp)
                        ], horizontal_alignment="center", alignment="center", spacing=12),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ]
                )])

    def staff_login_view():
        uname = ft.TextField(label="Username", width=300)
        pw = password_field(label="Password", width=300)
        msg = ft.Text("", color=ft.Colors.RED)

        def do_staff_login(_):
            staff = check_staff_login(uname.value, pw.value)
            if staff:
                staff_user.update({"id": staff["id"], "name": staff["name"], "username": staff["username"]})
                go_to_staff_dashboard()
            else:
                msg.value = "Invalid credentials."
                page.update()

        return ft.View(
            "/stafflogin",
            [
                ft.Stack([
                    ft.Image(
                        src=stafflog,
                        fit=ft.ImageFit.COVER,
                        opacity=0.7
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Staff Login", size=24, weight="bold"),
                            uname, pw,
                            ft.ElevatedButton("Login", on_click=do_staff_login, width=150),
                            msg,
                            ft.TextButton("Back to Home", on_click=go_to_home)
                        ], horizontal_alignment="center", alignment="center", spacing=15),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ]
                )])

    def passenger_info_view(flight_id, pax_count, date):
        fields = []
        for i in range(pax_count):
            fields.append(ft.TextField(label=f"Passenger {i + 1} Name", width=220))
            fields.append(ft.TextField(label=f"Passenger {i + 1} Passport", width=220))
        msg = ft.Text("")

        def next_page(_):
            passengers = []
            for i in range(pax_count):
                name = fields[i * 2].value.strip()
                passport = fields[i * 2 + 1].value.strip()
                if not name or not passport or len(passport) != 6:
                    msg.value = f"Fill valid name and 6-char passport for Passenger {i + 1}."
                    msg.color = ft.Colors.RED
                    page.update()
                    return
                passengers.append({"name": name, "passport": passport})
            page.views.pop()
            page.views.append(payment_view(flight_id, passengers, date))
            page.update()

        return ft.View(
            "/passengerinfo",
            [
                ft.Stack([
                    ft.Image(
                        src=pax,
                        fit=ft.ImageFit.COVER,
                        expand=True,
                        opacity=0.79
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Passenger Details", size=24, weight="bold"),
                            *fields,
                            ft.ElevatedButton("Next", on_click=next_page),
                            msg
                        ], alignment="center", horizontal_alignment="center", spacing=12),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ]
                )])

    def payment_view(flight_id, passengers, date):
        card_number = ft.TextField(label="Card Number", width=250)
        card_cvv = ft.TextField(label="CVV", width=100, password=True, can_reveal_password=True)
        msg = ft.Text("")
        billing_name = passengers[0]["name"]

        def next_page(_):
            card = card_number.value.strip()
            cvv = card_cvv.value.strip()
            if not card.isdigit() or len(card) != 16:
                msg.value = "Enter a valid 16-digit card number."
                msg.color = ft.Colors.RED
            elif not cvv.isdigit() or len(cvv) != 3:
                msg.value = "Enter a valid 3-digit CVV."
                msg.color = ft.Colors.RED
            else:
                msg.value = ""
                page.views.pop()
                page.views.append(seat_selection_view(flight_id, passengers, date))
            page.update()

        return ft.View(
            "/payment",
            [
                ft.Stack([
                    ft.Image(
                        src=pay,
                        fit=ft.ImageFit.COVER,
                        expand=True,
                        opacity=0.75
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text(f"Billing Name: {billing_name}", size=18, weight="bold"),
                            card_number,
                            card_cvv,
                            ft.ElevatedButton("Pay", on_click=next_page),
                            msg
                        ], alignment="center", horizontal_alignment="center", spacing=14),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ]
                )])

    def seat_selection_view(flight_id, passengers, date):

        f = get_flight_by_id(flight_id)
        pax_count = len(passengers)
        selected_seats = []
        seat_buttons = {}
        seat_rows = []
        seat_labels = []
        for row in range(1, 11):
            left = [f"{row}{col}" for col in "ABC"]
            right = [f"{row}{col}" for col in "DEF"]
            seat_labels.append((left, right))

        def seat_click(seat):
            if seat in selected_seats:
                selected_seats.remove(seat)
                seat_buttons[seat].bgcolor = ft.Colors.GREY_200
            else:
                if len(selected_seats) >= pax_count:
                    old = selected_seats.pop(0)
                    seat_buttons[old].bgcolor = ft.Colors.GREY_200
                selected_seats.append(seat)
                seat_buttons[seat].bgcolor = ft.Colors.GREEN_400
            page.update()

        for left, right in seat_labels:
            left_btns = []
            right_btns = []
            for seat in left:
                btn = ft.ElevatedButton(
                    seat, width=60, height=40, bgcolor=ft.Colors.GREY_200,
                    on_click=lambda e, s=seat: seat_click(s)
                )
                seat_buttons[seat] = btn
                left_btns.append(btn)
            for seat in right:
                btn = ft.ElevatedButton(
                    seat, width=60, height=40, bgcolor=ft.Colors.GREY_200,
                    on_click=lambda e, s=seat: seat_click(s)
                )
                seat_buttons[seat] = btn
                right_btns.append(btn)
            seat_rows.append(
                ft.Row(
                    left_btns + [ft.Container(width=40)] + right_btns, alignment="center"
                )
            )

        msg = ft.Text("")

        def continue_booking(_):
            if len(selected_seats) != pax_count:
                msg.value = f"Select {pax_count} seats."
                msg.color = ft.Colors.RED
                page.update()
                return
            bookings = []
            for i, pax in enumerate(passengers):
                tcode = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
                bookings.append(
                    {"name": pax["name"], "passport": pax["passport"], "seat": selected_seats[i], "tcode": tcode,
                     "date": date}
                )
                book_flight(
                    customer_id=user["id"],
                    flight_id=flight_id,
                    ticket_code=tcode,
                    seat=selected_seats[i],
                    passenger_name=pax["name"],
                    passport_number=pax["passport"]
                )
            page.views.pop()
            page.views.append(booking_success_view(f, bookings, date))
            page.update()

        return ft.View(
            "/seatselect",
            [
                ft.AppBar(title=ft.Text("Select Seats")),
                ft.Stack([
                    ft.Image(
                        src=seatimg,
                        fit=ft.ImageFit.COVER,
                        expand=True,
                        opacity=0.78
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text(f"{f['source']} → {f['destination']}", size=20, weight="bold"),
                            ft.Text(f"Departure: {f['depart_time']}  Arrival: {f['arrive_time']}", size=14),
                            ft.Column(seat_rows, spacing=12, alignment="center"),
                            ft.ElevatedButton("Continue", on_click=continue_booking, width=180),
                            msg
                        ], horizontal_alignment="center", alignment="center", spacing=20),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ]
                )])

    def booking_success_view(flight, bookings, date):
        def exit_to_dash(_):
            page.views.pop()
            go_to_dashboard()

        def download_pdf(_):
            filename = generate_boarding_pass_pdf(flight, bookings, date)
            import pathlib, webbrowser, os
            path = pathlib.Path(filename).absolute()
            opened = webbrowser.open(f"file://{path}")
            if not opened:
                os.system(f"open '{filename}'")

        return ft.View(
            "/booked",
            [
                ft.Stack([
                    ft.Image(
                        src=success,
                        fit=ft.ImageFit.COVER,
                        opacity=0.7
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Flight Booked!", size=24, weight="bold", color=ft.Colors.GREEN),
                            ft.Text(f"{flight['source']} → {flight['destination']}", size=18),
                            ft.Text(f"Departure: {flight['depart_time']}  Arrival: {flight['arrive_time']}", size=14),
                            ft.Text("Passengers:", size=18, weight="bold"),
                            *[
                                ft.Text(f"{b['name']} | {b['passport']} | Seat: {b['seat']} | Code: {b['tcode']}", size=16)
                                for b in bookings
                            ],
                            ft.ElevatedButton("Download Boarding Pass", on_click=download_pdf, width=200),
                            ft.ElevatedButton("Exit", on_click=exit_to_dash, width=100)
                        ], horizontal_alignment="center", alignment="center", spacing=15),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ])
            ]
        )

    def dashboard_view(page):
        flights = get_flights()
        sources = list(set([f["source"] for f in flights]))
        destinations = list(set([f["destination"] for f in flights]))
        pax_field = ft.TextField(label="No. of Passengers", width=120, value="1")

        src = ft.Dropdown(label="Source", width=200, options=[
            ft.dropdown.Option(s) for s in sources
        ])
        dst = ft.Dropdown(label="Destination", width=200, options=[
            ft.dropdown.Option(d) for d in destinations
        ])

        date_selected = ft.TextField(label="Date", width=150, read_only=True)
        date_picker = ft.DatePicker(
            on_change=lambda e: [setattr(date_selected, "value", str(e.data).split("T")[0]), page.update()]
        )

        def show_date_picker(e):
            date_picker.open = True
            page.update()

        date_row = ft.Row(
            [
                date_selected,
                ft.IconButton(ft.Icons.CALENDAR_MONTH, on_click=show_date_picker),
                date_picker
            ],
            alignment="center",
            vertical_alignment="center"
        )

        centered_date_row = ft.Container(
            content=date_row,
            alignment=ft.alignment.center,
            padding=ft.padding.all(8)
        )
        flights_column = ft.Column(spacing=12)
        msg = ft.Text("", color=ft.Colors.RED)
        price_dialog = ft.AlertDialog(title=ft.Text("Flight Price"))

        def search_flights(_):
            flights_column.controls.clear()
            if not src.value or not dst.value:
                msg.value = "Select both source and destination."
                page.update()
                return
            if not date_selected.value:
                msg.value = "Please select a date!"
                page.update()
                return
            try:
                pax_count = int(pax_field.value)
                if pax_count < 1 or pax_count > 9:
                    msg.value = "Enter pax between 1 and 9."
                    page.update()
                    return
            except:
                msg.value = "Invalid pax number."
                page.update()
                return
            found = get_flights(src.value, dst.value)
            if not found:
                msg.value = "No flights found!"
                page.update()
                return
            msg.value = ""
            for f in found:
                bar = ft.Row([
                    ft.Text(f"{f['source']} → {f['destination']}", size=18, weight="bold"),
                    ft.Text(f"Dep: {f['depart_time']}  Arr: {f['arrive_time']}", size=14),
                    ft.Text(f"₹{f['price']}", size=16, weight="bold", color=ft.Colors.GREEN),
                    ft.IconButton(icon=ft.Icons.AIRPLANE_TICKET, tooltip="Book",
                                  on_click=lambda e, fid=f['id'], pcount=pax_count: go_to_booking(fid, pcount,
                                                                                                  date_selected.value)),
                ], alignment="spaceBetween")
                flights_column.controls.append(bar)
            page.update()

        def show_price(fid):
            f = get_flight_by_id(fid)
            price_dialog.title = ft.Text("Flight Price")
            price_dialog.content = ft.Text(f"Flight {f['source']} → {f['destination']}\nPrice: ₹{f['price']}")
            page.dialog = price_dialog
            price_dialog.open = True
            page.update()

        def go_to_booking(fid, pax_count, date):
            page.views.append(passenger_info_view(fid, pax_count, date))
            page.update()

        def go_booking_hist(_):
            go_to_booking_history()

        def logout(_):
            user.clear()
            go_to_home()

        return ft.View(
            "/dashboard",
            [
                ft.AppBar(title=ft.Text(f"Welcome, {user['name']}"), actions=[
                    ft.TextButton("Booking History", on_click=go_booking_hist),
                    ft.TextButton("Logout", on_click=logout)
                ]),
                price_dialog,
                ft.Stack([
                    ft.Image(
                        src=dash,
                        fit=ft.ImageFit.COVER,
                        opacity=0.47
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Search for Flights", size=20, weight="bold"),
                            src, dst,
                            pax_field,
                            centered_date_row,
                            ft.ElevatedButton("Search", on_click=search_flights),
                            flights_column,
                            msg
                        ], horizontal_alignment="center", alignment="center", spacing=12),
                        alignment=ft.alignment.center,
                        expand=True
                    )
                ])
            ]
        )

    def booking_history_view():
        bookings = get_booking_history(user["id"])
        rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(b["ticket_code"])),
                    ft.DataCell(ft.Text(f"{b['source']} → {b['destination']}")),
                    ft.DataCell(ft.Text(b["depart_time"])),
                    ft.DataCell(ft.Text(b["arrive_time"])),
                    ft.DataCell(ft.Text(str(b["price"]))),
                    ft.DataCell(ft.Text(b["seat"])),
                ]
            )
            for b in bookings
        ]
        table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Ticket")),
                ft.DataColumn(ft.Text("Route")),
                ft.DataColumn(ft.Text("Dep")),
                ft.DataColumn(ft.Text("Arr")),
                ft.DataColumn(ft.Text("Price")),
                ft.DataColumn(ft.Text("Seat")),
            ],
            rows=rows,
            width=480
        )

        def logout(_):
            user.clear()
            go_to_home()

        return ft.View(
            "/history",
            [
                ft.AppBar(title=ft.Text("Booking History"), actions=[
                    ft.TextButton("Dashboard", on_click=go_to_dashboard),
                    ft.TextButton("Logout", on_click=logout)
                ]), ft.Stack([
                ft.Image(
                    src=hist,
                    fit=ft.ImageFit.COVER,
                    opacity=0.7
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Your Booked Flights", size=20, weight="bold"),
                        table
                    ], horizontal_alignment="center", alignment="center", spacing=12),
                    alignment=ft.alignment.center,
                    expand=True
                )
            ]
            )])
    go_to_home()

ft.app(target=main)
