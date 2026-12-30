CREATE TABLE employee (
    airport     TEXT            NOT NULL,
    ssn         CHAR(9)         NOT NULL,
    name        TEXT            NOT NULL,
    password    TEXT            NOT NULL,
    address     TEXT            NOT NULL,
    phone       TEXT            NOT NULL,
    salary      NUMERIC(100, 2) NOT NULL CHECK (salary >= 0),
    PRIMARY KEY (airport, ssn)
);

CREATE TABLE manager (
    airport     TEXT    NOT NULL,
    ssn         CHAR(9) NOT NULL,
    PRIMARY KEY (airport, ssn),
    FOREIGN KEY (airport, ssn) REFERENCES employee(airport, ssn)
);

CREATE TABLE technician (
    airport     TEXT    NOT NULL,
    ssn         CHAR(9) NOT NULL,
    PRIMARY KEY (airport, ssn),
    FOREIGN KEY (airport, ssn) REFERENCES employee(airport, ssn)
);

CREATE TABLE atc (
    airport     TEXT    NOT NULL,
    ssn         CHAR(9) NOT NULL,
    PRIMARY KEY (airport, ssn),
    FOREIGN KEY (airport, ssn) REFERENCES employee(airport, ssn)
);

CREATE TABLE airplane_model (
    airport         TEXT    NOT NULL,
    model_number    TEXT    NOT NULL,
    capacity        INTEGER NOT NULL CHECK (capacity > 0),
    weight          INTEGER NOT NULL CHECK (weight > 0),
    PRIMARY KEY (airport, model_number)
);

CREATE TABLE airplane (
    airport         TEXT    NOT NULL,
    reg_number      TEXT    NOT NULL,
    model_number    TEXT    NOT NULL,
    PRIMARY KEY (airport, reg_number),
    FOREIGN KEY (airport, model_number) REFERENCES airplane_model(airport, model_number)
);

CREATE TABLE expert (
    airport         TEXT    NOT NULL,
    ssn             CHAR(9) NOT NULL,
    model_number    TEXT    NOT NULL,
    PRIMARY KEY (airport, ssn, model_number),
    FOREIGN KEY (airport, ssn)          REFERENCES technician(airport, ssn),
    FOREIGN KEY (airport, model_number) REFERENCES airplane_model(airport, model_number)
);

CREATE TABLE faa_test (
    airport         TEXT    NOT NULL,
    test_number     INTEGER NOT NULL,
    name            TEXT    NOT NULL,
    max_score       INTEGER NOT NULL CHECK (max_score > 0),
    PRIMARY KEY (airport, test_number)
);

CREATE TABLE test_event (
    airport         TEXT     NOT NULL,
    test_number     INTEGER  NOT NULL,
    ssn             CHAR(9)  NOT NULL,
    reg_number      TEXT     NOT NULL,
    date            DATE     NOT NULL,
    duration        INTERVAL NOT NULL,
    score           INTEGER  NOT NULL CHECK (score >= 0),
    PRIMARY KEY (airport, test_number, ssn, reg_number, date),
    FOREIGN KEY (airport, test_number) REFERENCES faa_test(airport, test_number),
    FOREIGN KEY (airport, ssn)         REFERENCES technician(airport, ssn),
    FOREIGN KEY (airport, reg_number)  REFERENCES airplane(airport, reg_number)
);

CREATE OR REPLACE FUNCTION check_test_score()
RETURNS TRIGGER AS $$
DECLARE
    v_max_score INTEGER;
BEGIN
    SELECT max_score INTO v_max_score
    FROM faa_test
    WHERE airport = NEW.airport
      AND test_number = NEW.test_number;

    IF NEW.score > v_max_score THEN
        RAISE EXCEPTION
            'Score % exceeds the maximum allowed score of % for test %.',
            NEW.score, v_max_score, NEW.test_number;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_check_test_score
BEFORE INSERT OR UPDATE ON test_event
FOR EACH ROW
EXECUTE FUNCTION check_test_score();

CREATE OR REPLACE PROCEDURE assign_technician_as_expert(
    p_airport       TEXT,
    p_ssn           CHAR(9),
    p_model_number  TEXT
)
LANGUAGE plpgsql AS $$
BEGIN

    IF NOT EXISTS (
        SELECT 1 FROM technician
        WHERE airport = p_airport AND ssn = p_ssn
    ) THEN
        RAISE EXCEPTION 'Technician with SSN % does not exist at airport %.', p_ssn, p_airport;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM airplane_model
        WHERE airport = p_airport AND model_number = p_model_number
    ) THEN
        RAISE EXCEPTION 'Airplane model % does not exist at airport %.', p_model_number, p_airport;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM expert
        WHERE airport = p_airport AND ssn = p_ssn AND model_number = p_model_number
    ) THEN
        INSERT INTO expert (airport, ssn, model_number)
        VALUES (p_airport, p_ssn, p_model_number);

        RAISE NOTICE 'Technician % assigned as expert for model % at airport %.', p_ssn, p_model_number, p_airport;
    ELSE
        RAISE NOTICE 'Technician % is already an expert for model % at airport %.', p_ssn, p_model_number, p_airport;
    END IF;
END;
$$;
