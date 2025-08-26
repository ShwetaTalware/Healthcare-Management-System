-- Create database
CREATE DATABASE IF NOT EXISTS healthcare_system;
USE healthcare_system;

-- Patients table
CREATE TABLE IF NOT EXISTS patients (
    patient_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    dob DATE NOT NULL,
    gender ENUM('Male', 'Female', 'Other') NOT NULL,
    blood_type VARCHAR(5),
    phone VARCHAR(15),
    email VARCHAR(100),
    address TEXT,
    registration_date DATE NOT NULL
);

-- Doctors table
CREATE TABLE IF NOT EXISTS doctors (
    doctor_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    specialization VARCHAR(100) NOT NULL,
    phone VARCHAR(15),
    email VARCHAR(100),
    hire_date DATE NOT NULL
);

-- Appointments table
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATETIME NOT NULL,
    purpose TEXT,
    status ENUM('Scheduled', 'Completed', 'Cancelled') DEFAULT 'Scheduled',
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
);

-- Medical_records table
CREATE TABLE IF NOT EXISTS medical_records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    visit_date DATE NOT NULL,
    diagnosis TEXT,
    prescription TEXT,
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
);

-- Create stored procedures
DELIMITER //

-- Procedure with exception handling
CREATE PROCEDURE add_patient(
    IN p_first_name VARCHAR(50),
    IN p_last_name VARCHAR(50),
    IN p_dob DATE,
    IN p_gender ENUM('Male', 'Female', 'Other'),
    IN p_blood_type VARCHAR(5),
    IN p_phone VARCHAR(15),
    IN p_email VARCHAR(100),
    IN p_address TEXT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SELECT 'Error occurred while adding patient' AS message;
    END;
    
    START TRANSACTION;
        INSERT INTO patients (
            first_name, last_name, dob, gender, 
            blood_type, phone, email, address, registration_date
        ) VALUES (
            p_first_name, p_last_name, p_dob, p_gender,
            p_blood_type, p_phone, p_email, p_address, CURDATE()
        );
        SELECT 'Patient added successfully' AS message;
    COMMIT;
END //

-- Procedure with cursor
CREATE PROCEDURE get_patient_appointments(IN p_patient_id INT)
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE a_id INT;
    DECLARE d_name VARCHAR(100);
    DECLARE a_date DATETIME;
    DECLARE a_purpose TEXT;
    DECLARE a_status VARCHAR(20);
    
    DECLARE cur CURSOR FOR 
        SELECT a.appointment_id, CONCAT(d.first_name, ' ', d.last_name), 
               a.appointment_date, a.purpose, a.status
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.doctor_id
        WHERE a.patient_id = p_patient_id;
    
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    
    CREATE TEMPORARY TABLE IF NOT EXISTS temp_results (
        appointment_id INT,
        doctor_name VARCHAR(100),
        appointment_date DATETIME,
        purpose TEXT,
        status VARCHAR(20)
    );
    
    OPEN cur;
    
    read_loop: LOOP
        FETCH cur INTO a_id, d_name, a_date, a_purpose, a_status;
        IF done THEN
            LEAVE read_loop;
        END IF;
        INSERT INTO temp_results VALUES (a_id, d_name, a_date, a_purpose, a_status);
    END LOOP;
    
    CLOSE cur;
    
    SELECT * FROM temp_results;
    DROP TEMPORARY TABLE temp_results;
END //

DELIMITER ;

-- Create a function to calculate patient age
DELIMITER //
CREATE FUNCTION calculate_age(dob DATE) 
RETURNS INT
DETERMINISTIC
BEGIN
    RETURN TIMESTAMPDIFF(YEAR, dob, CURDATE());
END //
DELIMITER ;

-- Create a trigger for audit logging
CREATE TABLE IF NOT EXISTS patient_audit (
    audit_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    action_type VARCHAR(10) NOT NULL,
    action_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    details TEXT
);

DELIMITER //
CREATE TRIGGER after_patient_insert
AFTER INSERT ON patients
FOR EACH ROW
BEGIN
    INSERT INTO patient_audit (patient_id, action_type, details)
    VALUES (NEW.patient_id, 'INSERT', 
            CONCAT('New patient registered: ', NEW.first_name, ' ', NEW.last_name));
END //

CREATE TRIGGER after_patient_update
AFTER UPDATE ON patients
FOR EACH ROW
BEGIN
    INSERT INTO patient_audit (patient_id, action_type, details)
    VALUES (NEW.patient_id, 'UPDATE', 
            CONCAT('Patient details updated for: ', NEW.first_name, ' ', NEW.last_name));
END //

CREATE TRIGGER after_patient_delete
AFTER DELETE ON patients
FOR EACH ROW
BEGIN
    INSERT INTO patient_audit (patient_id, action_type, details)
    VALUES (OLD.patient_id, 'DELETE', 
            CONCAT('Patient deleted: ', OLD.first_name, ' ', OLD.last_name));
END //
DELIMITER ;