/*
================================================================================
AI-BASED HEALTHCARE ASSISTANCE AND DISEASE PREDICTION SYSTEM
MySQL Database Schema (MySQL 8.0 Compatible)
================================================================================

This script creates the complete database structure for the healthcare system.
It includes tables for users, patient profiles, health records, prediction history,
disease information, medicine information, precautions, wellness guidance, and hospitals.

All tables use the InnoDB engine for transaction support and foreign key constraints.
Passwords are stored as bcrypt hashes (never plaintext).
================================================================================
*/

-- Create database if it does not already exist
CREATE DATABASE IF NOT EXISTS healthcare_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE healthcare_db;

-- ============================================================================
-- TABLE 1: users
-- Stores user account credentials and authentication details
-- ============================================================================
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE 2: patient_profiles
-- Stores extended patient profile and emergency contact information
-- ============================================================================
CREATE TABLE IF NOT EXISTS patient_profiles (
    profile_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    date_of_birth DATE,
    gender ENUM('Male', 'Female', 'Other', 'Prefer not to say'),
    blood_group ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-', 'Unknown'),
    height_cm DECIMAL(5,2),
    weight_kg DECIMAL(5,2),
    emergency_contact_name VARCHAR(100),
    emergency_contact_phone VARCHAR(20),
    address TEXT,
    city VARCHAR(50),
    pin_code VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE 3: health_records
-- Stores user-submitted health details, symptoms, and lifestyle indicators
-- ============================================================================
CREATE TABLE IF NOT EXISTS health_records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    age INT NOT NULL,
    gender VARCHAR(20) NOT NULL,
    symptoms TEXT NOT NULL,  -- Comma-separated list of symptoms
    duration VARCHAR(50) NOT NULL,
    severity ENUM('Mild', 'Moderate', 'Severe', 'Very Severe') NOT NULL,
    medical_history TEXT,
    current_medications TEXT,
    smoking VARCHAR(50),
    alcohol VARCHAR(50),
    exercise VARCHAR(50),
    diet VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_created (user_id, created_at),
    FULLTEXT INDEX idx_symptoms (symptoms)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE 4: prediction_history
-- Stores disease prediction logs and risk metrics per user
-- ============================================================================
CREATE TABLE IF NOT EXISTS prediction_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    predicted_disease VARCHAR(200),
    confidence DECIMAL(5,2) DEFAULT 0.00,
    symptoms TEXT,  -- Comma-separated list of symptoms used for prediction
    risk_info TEXT,
    information TEXT,
    model_version VARCHAR(50) DEFAULT 'not_connected',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_created (user_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE 5: disease_information
-- Stores educational disease reference library
-- ============================================================================
CREATE TABLE IF NOT EXISTS disease_information (
    disease_id INT AUTO_INCREMENT PRIMARY KEY,
    disease_name VARCHAR(200) NOT NULL,
    description TEXT,
    common_symptoms TEXT,
    risk_factors TEXT,
    when_to_see_doctor TEXT,
    severity_level ENUM('Low', 'Medium', 'High') DEFAULT 'Medium',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_disease_name (disease_name),
    FULLTEXT INDEX idx_disease_ft (disease_name, description)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE 6: medicine_information
-- Stores general educational medicine information (no prescriptions)
-- ============================================================================
CREATE TABLE IF NOT EXISTS medicine_information (
    medicine_id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_name VARCHAR(200) NOT NULL,
    generic_name VARCHAR(200),
    purpose TEXT NOT NULL,
    general_info TEXT,
    warnings TEXT,
    dosage_form VARCHAR(50),  -- e.g., tablet, capsule, syrup, injection
    common_side_effects TEXT,
    contraindications TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_medicine_name (medicine_name),
    FULLTEXT INDEX idx_medicine_ft (medicine_name, purpose)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE 7: health_precautions
-- Stores preventive healthcare recommendations and guidelines
-- ============================================================================
CREATE TABLE IF NOT EXISTS health_precautions (
    precaution_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    category ENUM('General', 'Infectious Diseases', 'Chronic Diseases', 'Mental Health', 'Lifestyle') NOT NULL,
    description TEXT NOT NULL,
    details TEXT,
    target_audience VARCHAR(100),  -- e.g., 'Adults', 'Children', 'Elderly', 'Pregnant Women'
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE 8: wellness_guidance
-- Stores lifestyle, fitness, diet, and sleep suggestions
-- ============================================================================
CREATE TABLE IF NOT EXISTS wellness_guidance (
    wellness_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    category ENUM('Exercise', 'Diet', 'Sleep', 'Stress Management', 'General') NOT NULL,
    description TEXT NOT NULL,
    tips TEXT,
    difficulty_level ENUM('Beginner', 'Intermediate', 'Advanced') DEFAULT 'Beginner',
    target_audience VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE 9: hospitals
-- Stores hospital directory records for location and specialty lookup
-- ============================================================================
CREATE TABLE IF NOT EXISTS hospitals (
    hospital_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    address TEXT NOT NULL,
    area VARCHAR(100),  -- Neighborhood/area
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100),
    pin_code VARCHAR(10),
    contact VARCHAR(20),
    email VARCHAR(150),
    website VARCHAR(255),
    specialties TEXT,  -- Comma-separated list of specialties
    emergency_services BOOLEAN DEFAULT FALSE,
    rating DECIMAL(2,1) DEFAULT 0.0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_city (city),
    INDEX idx_area (area),
    INDEX idx_pin_code (pin_code),
    INDEX idx_specialties (specialties(191)),
    FULLTEXT INDEX idx_specialties_ft (specialties)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- EDUCATIONAL SEED DATA INSERTIONS (IDEMPOTENT)
-- ============================================================================

-- 1. Sample disease educational information
INSERT IGNORE INTO disease_information (disease_id, disease_name, description, common_symptoms, risk_factors, when_to_see_doctor, severity_level) VALUES
(1, 'Common Cold', 'A viral infection of the upper respiratory tract', 'Runny nose, sneezing, sore throat, cough, mild fever', 'Close contact with infected person, weakened immune system', 'If symptoms persist more than 10 days, high fever, difficulty breathing', 'Low'),
(2, 'Influenza (Flu)', 'A contagious respiratory illness caused by influenza viruses', 'Fever, cough, sore throat, body aches, fatigue, headache', 'Age (young children, elderly), chronic conditions, pregnancy', 'If high fever, difficulty breathing, chest pain, confusion', 'Medium'),
(3, 'Diabetes Type 2', 'A chronic condition affecting how the body processes blood sugar', 'Increased thirst, frequent urination, fatigue, blurred vision', 'Obesity, family history, age > 45, physical inactivity', 'If blood sugar very high, ketones in urine, vision changes', 'High'),
(4, 'Hypertension (High Blood Pressure)', 'Condition where blood pressure against artery walls is too high', 'Often no symptoms; sometimes headaches, shortness of breath', 'Age, family history, obesity, high salt diet, stress', 'If severe headache, chest pain, vision problems, difficulty breathing', 'High'),
(5, 'Migraine', 'A neurological condition causing severe headaches', 'Throbbing headache, nausea, sensitivity to light/sound', 'Family history, hormonal changes, stress, certain foods', 'If sudden severe headache, vision changes, weakness, confusion', 'Medium');

-- 2. Sample medicine educational information
INSERT IGNORE INTO medicine_information (medicine_id, medicine_name, generic_name, purpose, general_info, warnings, dosage_form, common_side_effects, contraindications) VALUES
(1, 'Paracetamol', 'Acetaminophen', 'Pain reliever and fever reducer', 'Used for mild to moderate pain and fever', 'Do not exceed recommended dose. Liver damage risk with overdose.', 'Tablet, Syrup', 'Rare: rash, nausea', 'Severe liver disease, alcohol abuse'),
(2, 'Ibuprofen', 'Ibuprofen', 'NSAID - pain, inflammation, fever', 'Reduces hormones that cause inflammation and pain', 'Take with food. May cause stomach bleeding. Avoid with certain conditions.', 'Tablet, Capsule', 'Stomach upset, heartburn', 'Stomach ulcers, kidney disease, pregnancy'),
(3, 'Metformin', 'Metformin', 'Type 2 diabetes management', 'Helps control blood sugar levels', 'Monitor kidney function. Risk of lactic acidosis in certain conditions.', 'Tablet', 'Nausea, diarrhea, stomach upset', 'Severe kidney disease, metabolic acidosis'),
(4, 'Amlodipine', 'Amlodipine', 'High blood pressure (hypertension)', 'Calcium channel blocker that relaxes blood vessels', 'May cause swelling in ankles. Do not stop suddenly.', 'Tablet', 'Swelling, dizziness, flushing', 'Severe aortic stenosis, cardiogenic shock'),
(5, 'Omeprazole', 'Omeprazole', 'Acid reflux, GERD, stomach ulcers', 'Reduces stomach acid production', 'Long-term use may affect magnesium and B12 levels', 'Capsule', 'Headache, nausea, diarrhea', 'Allergy to PPIs, certain liver conditions');

-- 3. Sample health precautions
INSERT IGNORE INTO health_precautions (precaution_id, title, category, description, details, target_audience) VALUES
(1, 'Hand Hygiene', 'General', 'Wash hands frequently with soap and water', 'Wash for at least 20 seconds. Use alcohol-based sanitizer when soap unavailable.', 'Everyone'),
(2, 'Vaccination Schedule', 'Infectious Diseases', 'Keep vaccinations up to date', 'Follow recommended immunization schedule. Annual flu shot recommended.', 'Everyone'),
(3, 'Blood Pressure Monitoring', 'Chronic Diseases', 'Regular blood pressure checks', 'Check BP at least annually. More frequently if family history or high readings.', 'Adults 40+, High-risk individuals'),
(4, 'Mental Health Awareness', 'Mental Health', 'Pay attention to mental well-being', 'Seek professional help for persistent sadness, anxiety, or mood changes.', 'Everyone'),
(5, 'Regular Exercise', 'Lifestyle', 'Aim for 150 minutes moderate exercise weekly', 'Include cardio and strength training. Start slowly if new to exercise.', 'Adults'),
(6, 'Healthy Diet', 'Lifestyle', 'Eat balanced diet with fruits, vegetables, whole grains', 'Limit processed foods, added sugars, excess salt. Stay hydrated.', 'Everyone');

-- 4. Sample wellness guidance
INSERT IGNORE INTO wellness_guidance (wellness_id, title, category, description, tips, difficulty_level, target_audience) VALUES
(1, 'Walking for Health', 'Exercise', 'Simple walking routine for cardiovascular health', 'Start with 10 minutes daily. Gradually increase to 30 minutes. Wear comfortable shoes.', 'Beginner', 'Everyone'),
(2, 'Strength Training Basics', 'Exercise', 'Bodyweight exercises for muscle strength', 'Squats, push-ups, planks. 2-3 sets of 10-15 reps. Rest days between sessions.', 'Beginner', 'Adults'),
(3, 'Mediterranean Diet', 'Diet', 'Heart-healthy eating pattern', 'Focus on olive oil, fish, nuts, vegetables, whole grains. Limit red meat.', 'Beginner', 'Adults'),
(4, 'Sleep Hygiene', 'Sleep', 'Improve sleep quality and duration', 'Consistent bedtime. Dark, cool room. No screens 1 hour before bed. Limit caffeine.', 'Beginner', 'Everyone'),
(5, 'Deep Breathing for Stress', 'Stress Management', 'Simple breathing technique to reduce stress', 'Inhale 4 counts, hold 4, exhale 4. Repeat 5-10 times. Practice daily.', 'Beginner', 'Everyone');

-- 5. Sample hospital records
-- NOTE: The following hospital records are fictional sample demonstration data for development and structure testing only.
-- Real-world hospital records should be sourced from verified local medical registries.
INSERT IGNORE INTO hospitals (hospital_id, name, address, area, city, state, pin_code, contact, email, website, specialties, emergency_services, rating) VALUES
(1, 'City General Hospital', '123 Main Street', 'Downtown', 'New York', 'NY', '10001', '+1-212-555-0100', 'info@citygeneral.com', 'www.citygeneral.com', 'Cardiology, Neurology, Orthopedics, Emergency Medicine', TRUE, 4.5),
(2, 'Metro Health Center', '456 Oak Avenue', 'Midtown', 'New York', 'NY', '10002', '+1-212-555-0200', 'info@metrohealth.com', 'www.metrohealth.com', 'Pediatrics, Obstetrics, Internal Medicine', FALSE, 4.2),
(3, 'Sunrise Medical Center', '789 Pine Road', 'Uptown', 'Los Angeles', 'CA', '90001', '+1-323-555-0300', 'info@sunrisemedical.com', 'www.sunrisemedical.com', 'Oncology, Cardiology, Surgery, Radiology', TRUE, 4.7),
(4, 'Valley Health Hospital', '321 Elm Boulevard', 'Valley', 'Los Angeles', 'CA', '90002', '+1-323-555-0400', 'info@valleyhealth.com', 'www.valleyhealth.com', 'Emergency Medicine, Trauma, Orthopedics', TRUE, 4.3),
(5, 'Central Community Hospital', '555 Center Street', 'Central', 'Chicago', 'IL', '60601', '+1-312-555-0500', 'info@centralcommunity.com', 'www.centralcommunity.com', 'Family Medicine, Pediatrics, Geriatrics', FALSE, 4.0);

-- ============================================================================
-- END OF SCHEMA
-- ============================================================================
