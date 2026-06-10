# ✈️ Skywings Airline Management System

A full-featured, multi-user airline booking and staff management system built with Flet (Python GUI) and MySQL.  
Supports user sign-up, ticket booking, seat selection, staff check-in/gate assignment, admin analytics, and downloadable boarding passes.

---

## 📦 Folder Structure

```
skywings_airline/
│
├── Main.py               # Main application code
├── requirements.txt       # Python dependencies
├── schema.sql             # MySQL table/schema setup
├── images/                # All required backgrounds, icons, UI images
├── populate_flights.py    # Script to batch-fill international flights
└── README.md              # This instruction file
```

---

## ⚡ Quickstart Guide

### 1. **Install prerequisites**

- **Python 3.10+**
- **MySQL 5.7+/8+** running locally or accessible on your network

### 2. **Install Python dependencies**

```sh
pip install -r requirements.txt
```
_(installs Flet, flet-video, MySQL connector, and other required packages)_

---

### 3. **Set up the MySQL database**

- Open `schema.sql` (with Notepad, MySQL Workbench, or any SQL client)
- Copy **everything** and **paste into your MySQL Workbench** or MySQL CLI
- Execute/run to create the `skywings` database and all tables

---

### 4. **Add flight data (international routes)**

- Run the flight data population script:
    ```sh
    python populate_flights.py
    ```
- This fills your `flight` table with 3 direct flights between major Indian cities and major world cities, both ways

---

### 5. **Add images, videos, and assets**

- Put all images and background assets referenced in `Main.py` into `images/` (relative paths recommended)
- Place any video backgrounds in the `assets/` folder

---

### 6. **Set up database credentials**

- Edit `Final.py`—look for lines like:
    ```python
    DB_HOST = "localhost"
    DB_USER = "root"
    DB_PASS = "your_mysql_password"
    DB_NAME = "skywings"
    ```
- Update these to your local configuration

---

### 7. **Run the application**

```sh
python Main.py
```

---

### 8. **Login/Register**
- Open the app, use the portal buttons to sign up, log in as admin/staff, or perform bookings

---

## 🗂️ Other Details

### - `sample_data.sql` can be run to add test users, bookings, and staff for demo/testing.

### - **Asset & Video requirements**
  - For backgrounds, use `.jpg`, `.png` in `images/`
  - For animated/video backgrounds, use `.mp4` in `assets/` (used with flet-video, see home screen)

### - **Admin/Staff credentials**
  - Sample users can be added in `sample_data.sql` or by signing up via UI

### - **Resetting Data**
  - To erase all flight data, clear `booking` then `flight` tables (see instructions above in this README)

---

## 🙌 Credits

Developed by: Maddy Innovations Ltd
Developer: S.Madhan
UI Lead: C.Pretish Aarie
Perfectionist: R. Hari Krishna 
Skywings DB designed and implemented in Python (Flet) and MySQL  
Assets & images are property of respective authors

---

## 🛠️ Troubleshooting

- If app fails to run, check Python and MySQL versions
- Ensure `requirements.txt` installed without errors
- If you get `Video.__init__() got an unexpected keyword argument 'src'`, check your import:
  ```python
  from flet_video import Video
  ```
  and re-install flet-video:
  ```sh
  pip install flet-video
  ```

---

## 📃 License & Usage

For educational and demonstration purposes.  
Contact author for commercial use permissions.

---
