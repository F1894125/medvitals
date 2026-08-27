# MedVitals

Desktop application for managing clinic staff, patient records, and appointment schedules. Built with a modular Tkinter GUI and a containerized PostgreSQL database, packaged into a Windows executable with asset management and error handling.

<table style="margin-left:auto; margin-right:auto;">
    <thead>
        <tr>
            <th style="text-align:center;"><b>Login Window</b></th>
            <th style="text-align:center;"><b>Dashboard</b></th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td style="text-align:center;">
                <img src="medvitals_login_window.png" alt="MedVitals Login Window" height="350">
            </td>
            <td style="text-align:center;">
                <img src="medvitals_dashboard.png" alt="MedVitals Dashboard" height="350">
            </td>
        </tr>
    </tbody>
</table>

## 🚀 Tech Stack

**Python** - Core programming language.

**Tkinter** - For building the graphical user interface (GUI).

**PostgreSQL** - Database for storing staff credentials, patient medical history, and appointments.

**psycopg2** - For managing database connections and executing raw SQL queries.

**Docker & Docker Compose** - For containerizing and setting up the database.

**PyInstaller** - For bundling the source code, custom `.env` configuration, and image assets into a standalone `.exe`.

**python-decouple** - For secure environment variable management.

**hashlib** - For cryptographic SHA-256 password hashing.

---

## ✨ Features

✅ *Tabbed Notebook interface* using `ttk.Notebook` separating the patient directory and appointment schedules.

✅ *Complete CRUD operations* for patient and appointment records popup forms.

✅ Secure staff authentication system utilizing *SHA-256 password hashing*.

✅ Modular view router for navigation (login, registration, dashboard, logout).

✅ Custom logging utility and error tracking for database connection tracebacks.

✅ *Dockerized PostgreSQL database* mapped to host port 5433 to prevent collisions with local Postgres installations.

✅ Bundled into a *single executable* for minimum setup deployment.

---

## 🛠 Setup & Installation

**1. Clone the repository -**

> git clone https://github.com/F1894125/medvitals.git<br>
> cd medvitals

**2. Configure Environment Variables -**

Create a `.env` file in the root directory matching your container configuration:

> DB_HOST=127.0.0.1<br>
> DB_PORT=5433<br>
> DB_NAME=medvitals_db<br>
> DB_USER=postgres<br>
> DB_PASSWORD=your_secure_password<br>

**3. Build the Database Container -**

Ensure Docker Desktop is running, then spin up the PostgreSQL database (the `setup.sql` script will automatically initialize the tables:

> docker compose up -d

**4. Build the Standalone Executable -**

Use `PyInstaller` to compile the source code, embed the `.env` file, and package the visual assets into `dist/main.exe`:

> pyinstaller --clean --noconsole --onefile --add-data "assets;assets" --add-data ".env;." main.py

---

## 🌐 App Usage

First, ensure your Docker container is actively running. Launch the application by running `dist/main.exe`.

Navigate to the `Registration` window to create a new staff member account. Once created, return to the login screen and authenticate using your new credentials.

Upon successful login, you will be routed to the main Dashboard. Use the top tabs to switch between the Patient Directory and Appointment Schedules. Click the respective action buttons to trigger popup forms for adding, editing, or deleting records dynamically. To end your session, click the Logout button in the top-bar header.

---

## 📌 Future Improvements

⬆️ Implement Role-Based Access Control (RBAC) to differentiate permissions between standard nurses and administrative staff.

⬆️ Add a data export utility to generate PDF or CSV reports for patient histories and daily schedules.

⬆️ Transition database querying from raw SQL strings to an ORM like SQLAlchemy for advanced query building.

⬆️ Integrate visual data analytics (e.g., matplotlib charts) inside a new Dashboard tab to visualize appointment volume over time.

⬆️ Implement automated testing (pytest) for GUI routing logic and database interactions.

---

## 👨🏻‍💻 Author

**From the keyboard of Angsh, with a lot of head and heart.**

If you found this project helpful, consider giving it a ⭐ on GitHub and sharing your thoughts! If you have ideas for a new project, I'm open to collaborate!
Feel free to reach out to me on [LinkedIn](https://www.linkedin.com/in/dipangshuman).