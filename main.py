import mysql.connector
import re

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="iptfinalexam",  
        database="resume_builder"
    )

def validate_age(age):
    return age.isdigit() and 18 <= int(age) <= 70

def validate_phone(phone):
    return re.match(r"^\(\d{3}\)\s\d{3}-\d{4}$", phone)

def validate_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def collect_resume_data():
    print("\n=== Add New Resume ===")
    full_name = input("Full Name: ").strip()
    while not full_name:
        full_name = input("Full Name (required): ").strip()

    age = input("Age (18–70): ").strip()
    while not validate_age(age):
        age = input("Invalid. Enter valid Age (18–70): ").strip()

    address = input("Address: ").strip()
    while not address:
        address = input("Address (required): ").strip()

    phone = input("Phone ((XXXX) XXX-XXXX): ").strip()
    while not validate_phone(phone):
        phone = input("Invalid format. Enter again ((XXXX) XXX-XXXX): ").strip()

    email = input("Email: ").strip()
    while not validate_email(email):
        email = input("Invalid email. Try again: ").strip()

    job_title = input("Job Title: ").strip()
    while not job_title:
        job_title = input("Job Title (required): ").strip()

    print("Enter Professional Summary (press Enter twice to finish):")
    lines = []
    while True:
        line = input()
        if not line:
            break
        lines.append(line)
    summary = "\n".join(lines)

    experiences, educations, skills = [], [], []

    
    while True:
        print("\nAdd Experience Entry:")
        job = input("Job Title: ").strip()
        company = input("Company: ").strip()
        years = input("Years (e.g., 2019–2023): ").strip()
        experiences.append((job, company, years))
        cont = input("Add another experience? (y/n): ").strip().lower()
        if cont != 'y':
            break

    while True:
        print("\nAdd Education Entry:")
        degree = input("Degree: ").strip()
        institution = input("Institution: ").strip()
        year = input("Year: ").strip()
        educations.append((degree, institution, year))
        cont = input("Add another education? (y/n): ").strip().lower()
        if cont != 'y':
            break

    skills_input = input("\nEnter Skills (comma-separated): ").strip()
    skills = [s.strip() for s in skills_input.split(",") if s.strip()]

    return {
        "full_name": full_name,
        "age": int(age),
        "address": address,
        "phone": phone,
        "email": email,
        "job_title": job_title,
        "summary": summary,
        "experiences": experiences,
        "educations": educations,
        "skills": skills
    }

def save_resume(resume):
    try:
        db = connect_db()
        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO resumes (full_name, age, address, phone, email, job_title, summary)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (resume["full_name"], resume["age"], resume["address"], resume["phone"],
              resume["email"], resume["job_title"], resume["summary"]))
        
        resume_id = cursor.lastrowid

        for job, company, years in resume["experiences"]:
            cursor.execute("""
                INSERT INTO experience (resume_id, job_title, company, years)
                VALUES (%s, %s, %s, %s)
            """, (resume_id, job, company, years))

        for degree, institution, year in resume["educations"]:
            cursor.execute("""
                INSERT INTO education (resume_id, degree, institution, year)
                VALUES (%s, %s, %s, %s)
            """, (resume_id, degree, institution, year))

        for skill in resume["skills"]:
            cursor.execute("INSERT INTO skills (resume_id, skill) VALUES (%s, %s)", (resume_id, skill))

        db.commit()
        print("\n✅ Resume saved successfully!")

    except mysql.connector.Error as err:
        print(f"Database Error: {err}")

    finally:
        cursor.close()
        db.close()

