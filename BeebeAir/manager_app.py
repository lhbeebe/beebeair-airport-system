import os
import pyodbc
import hashlib
from functools import wraps
from flask import Flask, session, request, render_template, redirect, url_for

# START-STUDENT-CODE
# Define the DSN for the ODBC connection to your PostgreSQL database.
DSN = "DSN=lhbeebe"
# END-STUDENT-CODE

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return wrapper


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hashed):
    return hash_password(password) == hashed


def parse_float(value):
    return float(value) if value.replace('.', '', 1).isdigit() else None


def parse_int(value):
    return int(value) if value.isdigit() else None


def get_employees():
    # START-STUDENT-CODE
    # 1. Connect to the database using pyodbc and DSN.
    # 2. Retrieve employees with their roles (Manager, Technician, ATC) or blank.
    # 3. Close the connection and return the result.

    employees = []

    try:
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execute('''
            SELECT e.ssn, e.name, e.address, e.phone, e.salary,
                CASE
                    WHEN m.ssn IS NOT NULL THEN 'Manager'
                    WHEN t.ssn IS NOT NULL THEN 'Technician'
                    WHEN a.ssn IS NOT NULL THEN 'ATC'
                    ELSE ''
                END AS role
            FROM employee e
            LEFT JOIN manager m ON e.ssn = m.ssn AND e.airport = m.airport
            LEFT JOIN technician t ON e.ssn = t.ssn AND e.airport = t.airport
            LEFT JOIN atc a ON e.ssn = a.ssn AND a.airport = a.airport
            ''')
        employees = cursor.fetchall()
        cnxn.close()
    except Exception as ex:
        print("get_employees error:", ex)

    # END-STUDENT-CODE
    return employees


def get_airplane_models():

    models = []
    try:
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execute('SELECT model_number, capacity, weight FROM airplane_model')
        models = cursor.fetchall()
        cnxn.close()
    except Exception as ex:
        print("get_airplane_models error:", ex)
    # END-STUDENT-CODE
    return models


def get_airplanes():

    airplanes = []
    try:
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execut('SELECT reg_number, model_number, FROM airplane')
        airplanes = cursor.fetchall()
        cnxn.close()

    except Exception as ex:
        print("get_airplanes error:", ex)
    # END-STUDENT-CODE
    return airplanes


def get_faa_tests():

    faa_tests = []
    try:
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execute('SELECT test_number, name, max_score, FROM faa_test')
        faa_tests = cursor.fetchall()
        cnxn.close()
    except Exception as ex:
        print("faa_tests error:", ex)
    # END-STUDENT-CODE
    return faa_tests


def get_airworthiness_tests():

    tests = []
    try:
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execute('''
                    SELECT test_number, ssn, reg_number, date, duration, score 
                    FROM test_event
                    ORDER BY date DESC
                    ''')
        tests = cursor.fetchall()
        cnxn.close()
    except Exception as ex:
        print("get_airworthiness_tests error:",ex)
    return tests


@app.route('/')
@login_required
def index():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()
            cursor.execute('''
                SELECT e.password
                FROM employee e
                JOIN manager m ON e.ssn = m.ssn AND e.airport = m.airport
                WHERE e.ssn = ?
            ''', (username,))
            user = cursor.fetchone()
            cnxn.close()
        except Exception as ex:
            print("login error:", ex)
            user = None

        if user and verify_password(password, user[0]):
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return render_template('login.html', message="Authentication error!")

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))


@app.route('/employee/add', methods=['GET', 'POST'])
@login_required
def employee_add():
    employees = get_employees()

    if request.method == 'POST':
        ssn = request.form['ssn'].strip()
        name = request.form['name'].strip() or None
        password = request.form['password'].strip() or None
        address = request.form['address'].strip() or None
        phone = request.form['phone'].strip() or None
        salary = request.form['salary'].strip()
        specialization = request.form.get('specialization')

        salary = parse_float(salary)
        password_hashed = hash_password(password) if password else None

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            airport_row = cursor.execute(
                'SELECT airport FROM employee WHERE ssn = ?', (session['username'],)
            ).fetchone()
            airport = airport_row[0] if airport_row else 'DEN'

            existing = cursor.execute(
                'SELECT ssn FROM employee WHERE ssn = ?', (ssn,)
            ).fetchone()

            if not existing:
                cursor.execute('''
                    INSERT INTO employee (airport, ssn, name, password, address, phone, salary)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (airport, ssn, name, password, address, phone, salary))

                if specialization == 'Manager':
                    cursor.execute('INSERT INTO manager (airport, ssn) VALUES (?, ?)', (airport, ssn))
                elif specialization == 'Technician':
                    cursor.execute('INSERT INTO technician (airport, ssn) VALUES (?,?)', (airport, ssn))
                elif specialization == "ATC":
                    cursor.execute('INSERT INTO atc (airport, ssn) VALUES (?,?)', (airport, ssn))

                cnxn.commit()

            cnxn.close()
        except Exception as ex:
            print("employee_add error:", ex)

        return redirect(url_for('employee_add'))

    return render_template('employees.html', employees=employees, action='Add')


@app.route('/employee/update', methods=['GET', 'POST'])
@login_required
def employee_update():
    employees = get_employees()

    if request.method == 'POST':
        ssn = request.form['ssn'].strip()
        name = request.form['name'].strip() or None
        password = request.form['password'].strip() or None
        address = request.form['address'].strip() or None
        phone = request.form['phone'].strip() or None
        salary = request.form['salary'].strip()
        specialization = request.form.get('specialization')

        salary = parse_float(salary)
        password_hashed = hash_password(password) if password else None

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            existing = cursor.execute('SELECT airprot FROM employee WHERE ssn = ?', (ssn)).fetchone()

            if existing:
                airport = existing[0]

                fields = []
                values = []
                if name:
                    fields.append('name = ?')
                    values.append(name)
                if password_hashed:
                    fields.append('password = ?')
                    values.append(password)
                if address:
                    fields.append('address = ?')
                    values.append(address)
                if phone:
                    fields.append('phone = ?')
                    values.append(phone)
                if salary is not None:
                    fields.append('salary = ?')
                    values.append(salary)

                if fields:
                    values.append(ssn)
                    cursor.execute(
                        f"UPDATE employee SET {', '.join(fields)} WHERE ssn = ?", values
                    )

                if specialization:
                    cursor.execute('DELETE FROM manager WHERE ssn = ?', (ssn,))
                    cursor.execute('DELETE FROM technician WHERE ssn = ?', (ssn,))
                    cursor.execute('DELETE FROM atc WHERE ssn = ?', (ssn,))

                    if specialization == 'Manager':
                        cursor.execute('INSERT INTO manager (airport, ssn) VALUES (?, ?)', (airport, ssn))
                    elif specialization == 'Technician':
                        cursor.execute('INSERT INTO technician (airport, ssn) VALUES (?, ?)', (airport, ssn))
                    elif specialization == 'ATC':
                        cursor.execute('INSERT INTO atc (airport, ssn) VALUES (?, ?)', (airport, ssn))

                cnxn.commit()

            cnxn.close()
        except Exception as ex:
            print("employee_update error:", ex)

        return redirect(url_for('employee_update'))

    return render_template('employees.html', employees=employees, action='Update')


@app.route('/employee/delete', methods=['GET', 'POST'])
@login_required
def employee_delete():
    employees = get_employees()

    if request.method == 'POST':
        ssn = request.form['ssn'].strip()

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            deps = cursor.execute(
                'SELECT COUNT(*) FROM test_event WHERE ssn = ?', (ssn,)
            ).fetchone()

            if deps == 0:
                cursor.execute('DELETE FROM manager WHERE ssn = ?', (ssn,))
                cursor.execute('DELETE FROM technician WHERE ssn = ?', (ssn,))
                cursor.execute('DELETE FROM atc WHERE ssn = ?', (ssn,))
                cursor.execute('DELETE FROM expert WHERE ssn = ?', (ssn,))
                cursor.execute('DELETE FROM employee WHERE ssn = ?', (ssn,))
                cnxn.commit()
            else:
                print(f"cannot delete employee {ssn}: has existing test events.")

            cnxn.close()
        except Exception as ex:
            print("employee_delete error:", ex)

        return redirect(url_for('employee_delete'))

    return render_template('employees.html', employees=employees, action='Delete')


@app.route('/expertise', methods=['GET', 'POST'])
@login_required
def expertise():

    if request.method == 'POST':
        ssn = request.form['ssn'].strip()
        model_number = request.form['model_number'].strip()
        action = request.form['action']

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            airport_row = cursor.execute(
                'SELECT airport FROM employee WHERE ssn = ?', (ssn,)
            ).fetchone()
            airport = airport_row[0] if airport_row else 'DEN'

            if action == "add":
                exists = cursor.execute(
                    'SELECT 1 FROM expert WHERE ssn = ? AND model_number = ?', (ssn, model_number)
                ).fetchone()
                if not exists:
                    cursor.execute(
                        'INSERT INTO expert (airport, ssn, model_number) VALUES (?, ?, ?)', (airport, ssn, model_number)
                    )
            elif action == "remove":
                cursor.execute(
                    'DELETE FROM expert WHERE ssn = ? AND model_number = ?', (ssn, model_number)
                )
            cnxn.commit()
            cnxn.close()
        except Exception as ex:
            print("expertise error:", ex)

    technicians = []
    models = []

    try:
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execute('''
            SELECT t.name, e.name,
                STRIN_AGG(ex.model_number, ', ') AS expertise
            FROM technician t
            JOIN employee e ON t.ssn = e.ssn AND t.airport = e.airport
            LEFT JOIN expert ex ON t.ssn = ex.ssn AND t.airport = ex.airport
            GROUP BY t.ssn, e.name        
            ''')
        technicians = cursor.fetchall()
        cursor.execute('SELECT model_number FROM airplane_model')
        models = cursor.fetchall()
        cnxn.close()
    except Exception as ex:
        print("expertise fetch error:", ex)

    formatted_technicians = [
        (tech[0], tech[1], tech[2] if tech[2] is not None else '') for tech in technicians
    ]

    return render_template('expertise.html', technicians=formatted_technicians, models=models)


@app.route('/update_salaries', methods=['GET', 'POST'])
@login_required
def update_salaries():
    if request.method == 'POST':
        percentage = parse_float(request.form['percentage'].strip())
        if percentage is not None:
            percentage = round(percentage, 2) / 100

            try:
                cnxn = pyodbc.connect(DSN)
                cursor = cnxn.cursor()

                cursor.execute(
                    'UPDATE employee SET salary = salary * (1 + ?)',
                    (percentage,)
                )
                cnxn.commit()
                cnxn.close()
            except Exception as ex:
                print("update_salaries error:", ex)
            # END-STUDENT-CODE

        return redirect(url_for('index'))

    return render_template('salary.html')


@app.route('/models/add', methods=['GET', 'POST'])
@login_required
def model_add():
    if request.method == 'POST':
        model_number = request.form['model_number'].strip()
        capacity = parse_int(request.form['capacity'].strip())
        weight = parse_float(request.form['weight'].strip())

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            airport_row = cursor.execute(
                'SELECT airport FROM employee WHERE ssn = ?', (session['username'],)
            ).fetchone()
            airport = airport_row[0] if airport_row else 'DEN'

            exists = cursor.execute(
                'SELECT 1 FROM airplane_model WHERE model_number = ?', (model_number,)
            ).fetchone()

            if not exists:
                cursor.execute(
                    'INSERT INTO airplane_model (airport, model_number, capacity, weight) VALUES (?, ?, ?, ?)',
                    (airport, model_number, capacity, weight)
                )
                cnxn.commit()
            cnxn.close()
        except Exception as ex:
            print("model_add error:", ex)

    return render_template('models.html', models=get_airplane_models(), action="Add")


@app.route('/models/update', methods=['GET', 'POST'])
@login_required
def model_update():
    if request.method == 'POST':
        model_number = request.form['model_number'].strip()
        capacity = request.form['capacity'].strip() or None
        weight = request.form['weight'].strip() or None

        capacity = parse_int(capacity) if capacity else None
        weight = parse_float(weight) if weight else None

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            exists = cursor.execute(
                'SELECT 1 FROM airplane_model WHERE model_number = ?', (model_number,)
            ).fetchone()

            if exists:
                fields = []
                values = []

                if capacity is not None:
                    fields.append('capacity = ?')
                    values.append(capacity)
                if weight is not None:
                    fields.append('weight = ?')
                    values.append(weight)
                
                if fields:
                    values.append (model_number)
                    cursor.execute(
                        f"UPDATE airplane_model SET {', '.join(fields)}WHERE model_nubmer = ?",
                        values
                    )
                    cnxn.commit()
            cnxn.close()
        except Exception as ex:
            print("model_update error:", ex)

    return render_template('models.html', models=get_airplane_models(), action="Update")


@app.route('/models/delete', methods=['GET', 'POST'])
@login_required
def model_delete():
    if request.method == 'POST':
        model_number = request.form['model_number'].strip()

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            deps = cursor.execute(
                'SELECT COUNT(*) FROM airplane WHERE model_number = ?', (model_number,)
            ).fetchone()[0]

            if deps == 0:
                cursor.execute('DELETE FROM expert WHERE model_number = ?', (model_number))
                cursor.execute('DELETE FROM airplane_model WHERE model_number = ?', (model_number))
                cnxn.commit()
            else:
                print(f"Cannot delete model {model_number}: airplanes depend on it.")
            cnxn.close()
        except Exception as ex:
            print("model_delete error:", ex)

    return render_template('models.html', models=get_airplane_models(), action="Delete")


@app.route('/airplanes/add', methods=['GET', 'POST'])
@login_required
def airplane_add():

    if request.method == 'POST':
        reg_number = request.form['reg_number'].strip()
        model_number = request.form['model_number'].strip()

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            airport_row = cursor.execute(
                'SELECT airport FROM employee WEHRE ssn = ?', (session['username'],)
            ).fetchone()
            airport = airport_row[0] if airport_row else 'DEN'

            exists = cursor.execute(
                'SELECT 1 FROM airplane WHERE reg_number = ?', (reg_number)
            ).fetchone()

            if not exists:
                cursor.execute(
                    'INSERT INTO airplane (airport, reg_number, model_number) VALUES (?, ?, ?)',
                    (airport, reg_number, model_number)
                )
                cnxn.commit()

            cnxn.close()
        except Exception as ex:
            print("airplane_add error:", ex)

    models = []
    try:
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execute('SELECT model_number FROM airplane_model')
        models = cursor.fetchall()
        cnxn.close()
    except Exception as ex:
        print("airplane_add fetch models error:", ex)

    return render_template('airplanes.html', airplanes=get_airplanes(), models=models, action="Add")


@app.route('/airplanes/update', methods=['GET', 'POST'])
@login_required
def airplane_update():

    if request.method == 'POST':
        reg_number = request.form['reg_number'].strip()
        model_number = request.form['model_number'].strip()

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            exists = cursor.execute(
                'SELECT 1 FROM airplane WHERE reg_number = ?',
                (reg_number,) 
            ).fetchone()

            if exists and model_number:
                cursor.execute(
                    'UPDATE airplane SET model_number = ? WHERE reg_number = ?',
                    (model_number, reg_number)
                )
                cnxn.commit()
            cnxn.close()
        except Exception as ex:
            print("airplane_update error:", ex)

    models = []

    try:
        cnxn = pyodbc.connect()
        cursor = cnxn.cursor()
        cursor.execute('SELECT model_number FROM airplane_model')
        models = cursor.fetchall()
        cnxn.close()
    except Exception as ex:
        print("airplane_update fetch models error:", ex)

    return render_template('airplanes.html', airplanes=get_airplanes(), models=models, action="Update")


@app.route('/airplanes/delete', methods=['GET', 'POST'])
@login_required
def airplane_delete():

    if request.method == 'POST':
        reg_number = request.form['reg_number'].strip()

        try:
            cnxn = pyodbc.connect()
            cursor = cnxn.cursor()

            deps = cursor.execute(
                'SELECT COUNT(*) FROM test_event WHERE reg_number = ?', (reg_number,)
            ).fetchone()[0]

            if deps == 0:
                cursor.execute('DELETE FROM airplane WEHRE reg_number = ?', (reg_number,))
                cnxn.commit()
            else:
                print(f"Cannot delete airplane {reg_number}: has existing test events.")

            cnxn.close()
        except Exception as ex:
            print("airplane_delete error:", ex)

    return render_template('airplanes.html', airplanes=get_airplanes(), action="Delete")


@app.route('/faa_tests/add', methods=['GET', 'POST'])
@login_required
def faa_test_add():

    if request.method == 'POST':
        test_number = request.form['test_number'].strip()
        name = request.form['name'].strip()
        max_score = parse_float(request.form['max_score'].strip())

        try:
            cnxn = pyodbc.connet(DSN)
            cursor = cnxn.cursor()

            airport_row = cursor.execute(
                'SELECT airport FROM employee WHERE ssn = ?', (session['username'],)
            ).fetchone()

            airport = airport_row[0] if airport_row else 'DEN'

            exists = cursor.execute(
                'SELECT 1 FROM faa_test WHERE test_number = ?', (test_number,)
            ).fetchone()

            if not exists:
                cursor.execute(
                    'INSERT INTO faa_test (airport, test_number, name, max_score) VALUES (?, ?, ?, ?)',
                    (airport, test_number, name, max_score)
                )
                cnxn.commit()

            cnxn.close()
        except Exception as ex:
            print("faa_test_add error:", ex)

    return render_template('faa_tests.html', faa_tests=get_faa_tests(), action="Add")


@app.route('/faa_tests/update', methods=['GET', 'POST'])
@login_required
def faa_test_update():

    if request.method == 'POST':
        test_number = request.form['test_number'].strip()
        name = request.form['name'].strip() or None
        max_score = request.form['max_score'].strip() or None
        max_score = parse_float(max_score) if max_score else None

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            exists = cursor.execute(
                'SELECT 1 FROM faa_test WHERE test_number = ?', (test_number,)
            ).fetchone()

            if exists:
                fields = []
                values = []

                if name:
                    fields.append('name = ?')
                    values.append(name)
                if max_score:
                    fields.append('max_score = ?')
                    values.append(max_score)
                
                if fields:
                    values.append(test_number)
                    cursor.execute(
                        f"UPDATE faa_test SET {', '.join(fields)} WHERE test_number = ?",
                        values
                    )
                    cnxn.commit()
            cnxn.close()
        except Exception as ex:
            print("faa_test_update error:", ex)

    return render_template('faa_tests.html', faa_tests=get_faa_tests(), action="Update")


@app.route('/faa_tests/delete', methods=['GET', 'POST'])
@login_required
def faa_test_delete():

    if request.method == 'POST':
        test_number = request.form['test_number'].strip()

        try:
            cnxn = pyodbc.connect(DSN)
            cursor = cnxn.cursor()

            deps = cursor.execute(
                'SELECT COUNT(*) FROM test_event WHERE test_number = ?', (test_number,)
            ).fetchone()[0]

            if deps == 0:
                cursor.execute('DELETE FROM faa_test WHERE test_number = ?', (test_number,))
                cnxn.commit()
            else:
                print(f"Cannot delete FAA test {test_number}: has existing test events.")
            cnxn.close()
        except Exception as ex:
            print("faa_test_delete error:", ex)

    return render_template('faa_tests.html', faa_tests=get_faa_tests(), action="Delete")


@app.route('/tests')
@login_required
def tests():
    return render_template('tests.html', tests=get_airworthiness_tests())


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
