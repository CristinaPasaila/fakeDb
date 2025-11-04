-- Create Schools Table
CREATE TABLE Schools (
    school_id SERIAL PRIMARY KEY,
    school_name VARCHAR(100) NOT NULL,
    address VARCHAR(255) NOT NULL,
    phone_number VARCHAR(20),
    email VARCHAR(100) UNIQUE NOT NULL
);

-- Create Teachers Table
CREATE TABLE Teachers (
    teacher_id SERIAL PRIMARY KEY,
    school_id INTEGER REFERENCES Schools(school_id),
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(50) CHECK (role IN ('Teacher', 'Teaching Assistant')),
    year_group VARCHAR(50) CHECK (year_group IN ('Nursery', 'Reception', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5', 'Year 6')),
    school_email VARCHAR(100) UNIQUE NOT NULL,
    personal_email VARCHAR(100) UNIQUE NOT NULL,
    phone_number VARCHAR(20),
    address VARCHAR(255),
    hire_date DATE,
    status VARCHAR(20) DEFAULT 'Active'
);

-- Create Classes Table
CREATE TABLE Classes (
    class_id SERIAL PRIMARY KEY,
    school_id INTEGER REFERENCES Schools(school_id),
    year_group VARCHAR(50) CHECK (year_group IN ('Nursery', 'Reception', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5', 'Year 6')),
    class_name VARCHAR(50) NOT NULL,
    teacher_id INTEGER REFERENCES Teachers(teacher_id),
    room_number VARCHAR(30),
    capacity INTEGER DEFAULT 30
);

-- Create Parents Table
CREATE TABLE Parents (
    parent_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone_number VARCHAR(20),
    address VARCHAR(255),
    relationship_to_child VARCHAR(50) CHECK (relationship_to_child IN ('Mother', 'Father', 'Guardian')),
    emergency_contact VARCHAR(20),
    occupation VARCHAR(100)
);

-- Create Students Table
CREATE TABLE Students (
    student_id SERIAL PRIMARY KEY,
    school_id INTEGER REFERENCES Schools(school_id),
    full_name VARCHAR(100) NOT NULL,
    year_group VARCHAR(50) CHECK (year_group IN ('Nursery', 'Reception', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5', 'Year 6')),
    parent_id INTEGER REFERENCES Parents(parent_id),
    parent_name VARCHAR(100),
    parent_email VARCHAR(100),
    parent_phone VARCHAR(20),
    learning_history JSONB,
    date_of_birth DATE,
    class_id INTEGER REFERENCES Classes(class_id),
    attendance_record JSONB
);

-- Create Student_History Table for detailed learning history
CREATE TABLE Student_History (
    history_id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES Students(student_id),
    year_group VARCHAR(50),
    reading_level VARCHAR(50),
    grades JSONB,
    teacher_comments TEXT
);

-- Create Users Table for registration
CREATE TABLE Users (
    user_id SERIAL PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) CHECK (role IN ('Teacher', 'Parent', 'Admin')),
    school_id INTEGER REFERENCES Schools(school_id)
);