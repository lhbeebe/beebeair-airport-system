# BeebeAir Airport Management System
 
A full-stack system for managing airport staff, aircraft, and FAA maintenance testing, built on a normalized PostgreSQL database with two clients: a Flask web interface for managers and a Java Swing desktop application for recording airplane tests.
 
Built for CS430 (Database Systems) at Colorado State University.
 
## Overview
 
BeebeAir tracks what an airport needs to keep its fleet airworthy:
 
- **Staff:** employees and their roles as managers, technicians, or air traffic controllers
- **Fleet:** airplane models and the individual airplanes registered to each model
- **Expertise:** which technicians are certified experts on which airplane models
- **FAA testing:** the catalog of FAA tests and every test a technician performs on an airplane, with date, duration, and score
 
All data is scoped by airport, so a single database can hold records for multiple airports.
 
The same database serves two clients:
 
- **Manager app (Flask, `manager_app.py`):** browser-based access over ODBC
- **Airplane test app (Java Swing, `AirplaneTestApp.java`):** a desktop client over JDBC
 
## Features
 
- Manage employees and assign them roles (manager, technician, air traffic controller)
- Track airplane models (capacity, weight) and registered airplanes
- Assign technicians as experts on specific airplane models through a stored procedure
- Record FAA test events: which technician tested which airplane, when, for how long, and the score
- Business rules enforced in the database itself, not just the application:
  - A trigger rejects any test score above that test's maximum
  - CHECK constraints block negative salaries and scores and non-positive capacities and weights
  - Composite foreign keys prevent records that point to staff, models, or airplanes that don't exist
 
## Tech Stack
 
| Layer | Technology |
|---|---|
| Database | PostgreSQL, PL/pgSQL (triggers, stored procedures) |
| Web client | Python, Flask, ODBC |
| Desktop client | Java, Swing, JDBC |
| Design | ER modeling, normalization to BCNF |
 
## Database Design
 
The schema was designed from an entity-relationship model and normalized to **Boyce-Codd Normal Form (BCNF)**. Employee roles use a specialization pattern: `manager`, `technician`, and `atc` each reference the shared `employee` table, so personal details are stored once.
 
```mermaid
erDiagram
    EMPLOYEE ||--o| MANAGER : "is a"
    EMPLOYEE ||--o| TECHNICIAN : "is a"
    EMPLOYEE ||--o| ATC : "is a"
    AIRPLANE_MODEL ||--o{ AIRPLANE : "has"
    TECHNICIAN ||--o{ EXPERT : "is expert in"
    AIRPLANE_MODEL ||--o{ EXPERT : "has experts"
    FAA_TEST ||--o{ TEST_EVENT : "performed as"
    TECHNICIAN ||--o{ TEST_EVENT : "performs"
    AIRPLANE ||--o{ TEST_EVENT : "is tested in"
 
    EMPLOYEE {
        text airport PK
        char ssn PK
        text name
        text address
        text phone
        numeric salary
    }
    AIRPLANE_MODEL {
        text airport PK
        text model_number PK
        int capacity
        int weight
    }
    AIRPLANE {
        text airport PK
        text reg_number PK
        text model_number FK
    }
    FAA_TEST {
        text airport PK
        int test_number PK
        text name
        int max_score
    }
    TEST_EVENT {
        text airport PK
        int test_number PK
        char ssn PK
        text reg_number PK
        date date PK
        interval duration
        int score
    }
```
 
### Tables
 
| Table | Purpose | Key |
|---|---|---|
| `employee` | All staff: name, address, phone, salary | (airport, ssn) |
| `manager` | Employees who are managers | (airport, ssn) → employee |
| `technician` | Employees who are technicians | (airport, ssn) → employee |
| `atc` | Employees who are air traffic controllers | (airport, ssn) → employee |
| `airplane_model` | Aircraft models with capacity and weight | (airport, model_number) |
| `airplane` | Individual aircraft by registration number | (airport, reg_number) |
| `expert` | Which technicians are experts on which models | (airport, ssn, model_number) |
| `faa_test` | Catalog of FAA tests and their maximum scores | (airport, test_number) |
| `test_event` | Each test a technician performs on an airplane | (airport, test_number, ssn, reg_number, date) |
 
### Database logic
 
- **`trg_check_test_score` (trigger):** before any insert or update on `test_event`, looks up the test's `max_score` and rejects scores that exceed it.
- **`assign_technician_as_expert` (stored procedure):** checks that the technician and the airplane model both exist at the airport, then adds the expert record. It skips duplicates instead of failing.
 
The full schema is in [`make_database.sql`](make_database.sql).
 
## Project Structure
 
```
beebeair-airport-system/
├── make_database.sql      # Tables, constraints, trigger, and stored procedure
├── manager_app.py         # Flask web interface (ODBC)
├── AirplaneTestApp.java   # Java Swing desktop client (JDBC)
├── password.py            # Database credentials (default: guest)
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
 
### 3. Run the manager web app
 
```bash
pip install flask pyodbc
python manager_app.py
```
 
Then open http://localhost:5000.
 
### 4. Run the airplane test app
 
Download the [PostgreSQL JDBC driver](https://jdbc.postgresql.org/download/) and place the `.jar` in the project folder. Then:
 
```bash
javac -cp ".:postgresql.jar" AirplaneTestApp.java
java -cp ".:postgresql.jar" AirplaneTestApp
```
 
On Windows, use `;` instead of `:` in the classpath.
 
## What I Learned
 
- Modeling a real domain with an ER diagram, including role specialization, then normalizing it to BCNF
- Using composite keys to scope every record to an airport
- Putting business rules in the database with triggers, stored procedures, and CHECK constraints, so every client follows them
- Connecting to the same database from Python (ODBC) and Java (JDBC)
 
## Future Improvements
 
- Hash employee passwords instead of storing them as plain text
- Add sample data for quicker setup and demos
- Add automated tests for the trigger and stored procedure
 
## Author
 
**Liam Beebe**: [GitHub](https://github.com/lhbeebe) · [LinkedIn](https://www.linkedin.com/in/liam-beebe-082b4b35a)
 
## License
 
This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
 
