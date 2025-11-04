from faker import Faker
import psycopg2
import random
from datetime import datetime
import json

# Initialize Faker for UK data
fake = Faker('en_GB')

# Connect to PostgreSQL
conn = psycopg2.connect(
    dbname="schoolsDB",  # Correct database name from your pgAdmin screenshot
    user="postgres",     # Default username, confirmed by pgAdmin connection
    password="postgresql1199",  # Replace with your actual PostgreSQL password
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

# Insert Schools
schools = [
    (1, 'Sunrise Primary', '123 High Street, London, SW1A 1AA', '+44 20 1234 5678', 'info@sunriseprimary.org'),
    (2, 'Moonlight Primary', '45 Park Road, Manchester, M1 1BB', '+44 161 234 5678', 'info@moonlightprimary.org'),
    (3, 'Starlight Primary', '78 Grove Lane, Birmingham, B1 1CC', '+44 121 345 6789', 'info@starlightprimary.org')
]
cursor.executemany(
    "INSERT INTO Schools (school_id, school_name, address, phone_number, email) VALUES (%s, %s, %s, %s, %s)",
    schools
)

# Insert Teachers
teachers = []
teacher_id = 1
year_groups = ['Nursery', 'Reception', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5', 'Year 6']
for school_id in [1, 2, 3]:
    # Ensure at least one teacher per year group per school
    for year in year_groups:
        role = random.choice(['Teacher', 'Teaching Assistant'])
        full_name = fake.name()
        school_email = f"{full_name.replace(' ', '.').lower()}@school{school_id}.org"
        teachers.append((
            teacher_id, school_id, full_name, role, year, school_email,
            fake.email(), fake.phone_number(), fake.address().replace('\n', ', '),
            fake.date_this_decade().strftime('%Y-%m-%d'), 'Active'
        ))
        # Insert into Users table for registration
        cursor.execute(
            "INSERT INTO Users (email, password_hash, role, school_id) VALUES (%s, %s, %s, %s)",
            (school_email, 'hashed_password_placeholder', 'Teacher', school_id)
        )
        teacher_id += 1
    # Add additional random teachers (up to 10 per school)
    remaining_teachers = 10 - len(year_groups)  # 6 year groups, so 4 more
    for _ in range(remaining_teachers):
        role = random.choice(['Teacher', 'Teaching Assistant'])
        full_name = fake.name()
        school_email = f"{full_name.replace(' ', '.').lower()}@school{school_id}.org"
        teachers.append((
            teacher_id, school_id, full_name, role, random.choice(year_groups), school_email,
            fake.email(), fake.phone_number(), fake.address().replace('\n', ', '),
            fake.date_this_decade().strftime('%Y-%m-%d'), 'Active'
        ))
        cursor.execute(
            "INSERT INTO Users (email, password_hash, role, school_id) VALUES (%s, %s, %s, %s)",
            (school_email, 'hashed_password_placeholder', 'Teacher', school_id)
        )
        teacher_id += 1
cursor.executemany(
    "INSERT INTO Teachers (teacher_id, school_id, full_name, role, year_group, school_email, personal_email, phone_number, address, hire_date, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
    teachers
)

# Insert Classes
classes = []
class_id = 1
for school_id in [1, 2, 3]:
    for year in year_groups:
        # Select any teacher from the same school_id
        available_teachers = [t[0] for t in teachers if t[1] == school_id]
        if not available_teachers:
            raise ValueError(f"No teachers found for school_id {school_id}")
        teacher_id = random.choice(available_teachers)
        classes.append((class_id, school_id, year, f"{year} A", teacher_id, f"Room {class_id}", 20))
        class_id += 1
cursor.executemany(
    "INSERT INTO Classes (class_id, school_id, year_group, class_name, teacher_id, room_number, capacity) VALUES (%s, %s, %s, %s, %s, %s, %s)",
    classes
)

# Insert Parents and Students
parents = []
students = []
parent_id = 1
student_id = 1
for class_ in classes:
    class_id, school_id, year_group = class_[0], class_[1], class_[2]
    for _ in range(20):  # 20 students per class
        # Parent 1
        parent_name = fake.name()
        parent_email = f"{fake.user_name()}.{parent_id}@example.com"  # Unique email with parent_id
        parent_phone = fake.phone_number()
        parent_address = fake.address().replace('\n', ', ')
        parents.append((
            parent_id, parent_name, parent_email, parent_phone, parent_address,
            'Father', fake.phone_number(), fake.job()
        ))
        # Insert into Users table for registration
        cursor.execute(
            "INSERT INTO Users (email, password_hash, role, school_id) VALUES (%s, %s, %s, %s)",
            (parent_email, 'hashed_password_placeholder', 'Parent', school_id)
        )
        # Student
        student_name = f"{fake.first_name()} {parent_name.split()[-1]}"
        dob = fake.date_of_birth(minimum_age=3, maximum_age=11).strftime('%Y-%m-%d')
        learning_history = {} if year_group in ['Nursery', 'Reception'] else {
            'Year 1': {'reading_level': 'Average', 'grades': {'Math': 'B', 'English': 'B'}, 'teacher_comments': 'Good progress'}
        }
        attendance_record = {'2025': '95%'}
        students.append((
            student_id, school_id, student_name, year_group, parent_id, parent_name,
            parent_email, parent_phone, json.dumps(learning_history), dob, class_id, json.dumps(attendance_record)
        ))
        parent_id += 1
        student_id += 1
        # Parent 2 (70% chance)
        if random.random() < 0.7:
            parent_name2 = fake.name()
            parent_email2 = f"{fake.user_name()}.{parent_id}@example.com"  # Unique email with parent_id
            parents.append((
                parent_id, parent_name2, parent_email2, fake.phone_number(), parent_address,
                'Mother', fake.phone_number(), fake.job()
            ))
            cursor.execute(
                "INSERT INTO Users (email, password_hash, role, school_id) VALUES (%s, %s, %s, %s)",
                (parent_email2, 'hashed_password_placeholder', 'Parent', school_id)
            )
            parent_id += 1
cursor.executemany(
    "INSERT INTO Parents (parent_id, full_name, email, phone_number, address, relationship_to_child, emergency_contact, occupation) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
    parents
)
cursor.executemany(
    "INSERT INTO Students (student_id, school_id, full_name, year_group, parent_id, parent_name, parent_email, parent_phone, learning_history, date_of_birth, class_id, attendance_record) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
    students
)

# Insert Sample Student History
student_history = []
history_id = 1
for student in students:
    if student[3] not in ['Nursery', 'Reception']:  # Add history for Year 1+
        student_history.append((
            history_id, student[0], 'Year 1', 'Average',
            json.dumps({'Math': 'B', 'English': 'B'}), 'Good progress'  # Convert grades to JSON string
        ))
        history_id += 1
cursor.executemany(
    "INSERT INTO Student_History (history_id, student_id, year_group, reading_level, grades, teacher_comments) VALUES (%s, %s, %s, %s, %s, %s)",
    student_history
)
# Commit and close
conn.commit()
cursor.close()
conn.close()
print("Database populated successfully!")