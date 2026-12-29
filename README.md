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
 
The full schema is in [`make_database.sql`](make_database.sql).
 
## Project Structure
 
```
beebeair-airport-system/
├── make_database.sql      # Creates the schema and constraints
├── manager_app.py         # Flask web interface (ODBC)
├── AirplaneTestApp.java   # Java Swing desktop client (JDBC)
├── password.py            # Database credentials (default: guest)
├── docs/                  # ER diagram and screenshots
├── LICENSE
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
psql -d beebeair -f make_database.sql
```
 
### 2. Configure the connection
 
Database credentials are in `password.py`, which defaults to the `guest` password. Edit that file to match your own PostgreSQL setup.
 
### 3. Run the web interface
 
```bash
pip install flask pyodbc
python manager_app.py
```
 
Then open http://localhost:5000.
 
### 4. Run the desktop client
 
Download the [PostgreSQL JDBC driver](https://jdbc.postgresql.org/download/) and place the `.jar` in the project folder. Then:
 
```bash
javac -cp ".:postgresql.jar" AirplaneTestApp.java
java -cp ".:postgresql.jar" AirplaneTestApp
```
 
On Windows, use `;` instead of `:` in the classpath.
 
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
 
