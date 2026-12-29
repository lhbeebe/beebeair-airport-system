# BeebeAir Airport Management System
 
A full-stack airport management system built on a normalized PostgreSQL database, with two clients on top of it: a Flask web interface and a Java Swing desktop application.
 
Built for CS430 (Database Systems) at Colorado State University.
 
![BeebeAir web interface](docs/screenshots/web-home.png)
 
## Overview
 
BeebeAir manages the core data an airport runs on: <!-- EDIT: list your real entities, e.g. --> airlines, aircraft, flights, gates, passengers, and bookings. The same database serves two very different clients:
 
- **Web interface (Flask):** browser-based access over ODBC
- **Desktop client (Java Swing):** a native application over JDBC
 
Building both against one schema meant the database design had to be solid on its own, independent of any single application.
 
## Features
 
<!-- EDIT: replace with what your app actually does -->
- Create, view, update, and delete records for flights, aircraft, and passengers
- Search and filter flights by airline, date, or destination
- Book and cancel passenger reservations
- Assign flights to gates
- Input validation and enforcement of database constraints (foreign keys, unique and check constraints)
 
## Tech Stack
 
| Layer | Technology |
|---|---|
| Database | PostgreSQL |
| Web client | Python, Flask, ODBC (pyodbc) |
| Desktop client | Java, Swing, JDBC |
| Design | ER modeling, normalization to BCNF |
 
## Database Design
 
The schema was designed from an entity-relationship model and normalized to **Boyce-Codd Normal Form (BCNF)** to eliminate redundancy and update anomalies.
 
![ER diagram](docs/er-diagram.png)
 
<!-- EDIT: list your real tables -->
Main tables:
 
- `airline`: carrier information
- `aircraft`: fleet, model, and capacity
- `flight`: scheduled flights with origin, destination, and times
- `gate`: terminal gates and assignments
- `passenger`: passenger details
- `booking`: links passengers to flights
 
The full schema is in [`database/schema.sql`](database/schema.sql). Sample data is in [`database/seed.sql`](database/seed.sql).
 
## Project Structure
 
<!-- EDIT: match your actual folders -->
```
beebeair-airport-system/
├── database/
│   ├── schema.sql        # Table definitions and constraints
│   └── seed.sql          # Sample data
├── web/                  # Flask web interface
│   ├── app.py
│   ├── templates/
│   └── requirements.txt
├── desktop/              # Java Swing client
│   └── src/
├── docs/                 # ER diagram and screenshots
├── .env.example          # Database connection template
└── README.md
```
 
## Getting Started
 
### Prerequisites
 
- PostgreSQL 14+
- Python 3.10+
- Java 17+
- PostgreSQL ODBC driver (psqlODBC) for the web client
- PostgreSQL JDBC driver for the desktop client
 
### 1. Set up the database
 
```bash
createdb beebeair
psql -d beebeair -f database/schema.sql
psql -d beebeair -f database/seed.sql
```
 
### 2. Configure the connection
 
Copy the example environment file and fill in your own database credentials:
 
```bash
cp .env.example .env
```
 
### 3. Run the web interface
 
```bash
cd web
pip install -r requirements.txt
python app.py
```
 
Then open http://localhost:5000.
 
### 4. Run the desktop client
 
<!-- EDIT: replace with your actual build/run steps -->
```bash
cd desktop
javac -cp ".:lib/postgresql.jar" -d out src/*.java
java -cp "out:lib/postgresql.jar" Main
```
 
## Screenshots
 
| Web interface | Desktop client |
|---|---|
| ![Web](docs/screenshots/web-flights.png) | ![Desktop](docs/screenshots/desktop-main.png) |
 
## What I Learned
 
- Translating real-world requirements into an ER model, then normalizing it to BCNF
- Designing a schema that holds up for more than one client application
- Connecting to the same database from Python (ODBC) and Java (JDBC)
- Using constraints in the database to protect data integrity instead of relying only on application code
 
## Author
 
**Liam Beebe**: [GitHub](https://github.com/lhbeebe) · [LinkedIn](https://www.linkedin.com/in/your-profile-name)
 
## License
 
This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
 
