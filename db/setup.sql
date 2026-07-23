CREATE TABLE IF NOT EXISTS staff (
    staff_id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(64) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('Doctor', 'Nurse', 'Receptionist'))
);

CREATE TABLE IF NOT EXISTS patients (
    patient_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL UNIQUE,
    date_of_birth DATE NOT NULL,
    medical_history TEXT
);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id SERIAL PRIMARY KEY,
    patient_id INT REFERENCES patients(patient_id) ON DELETE CASCADE,
    appointment_date TIMESTAMP NOT NULL,
    cause VARCHAR(255) NOT NULL,
    status VARCHAR(20) DEFAULT 'Scheduled' CHECK (status IN ('Scheduled', 'Completed', 'Cancelled')),
    CONSTRAINT unique_patient_time UNIQUE (patient_id, appointment_date)
);

CREATE INDEX IF NOT EXISTS idx_appointments_patient_id 
ON appointments(patient_id);

CREATE INDEX IF NOT EXISTS idx_appointments_date 
ON appointments(appointment_date);