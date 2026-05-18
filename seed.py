from __future__ import annotations

import os
import random
from datetime import datetime, timedelta, timezone

from faker import Faker
from sqlalchemy import delete, func, select, text

from app.db import SessionLocal
from app.models import Grade, Group, Student, Subject, Teacher


def _random_dt_within_days(days_back: int = 180) -> datetime:
    now = datetime.now(timezone.utc)
    delta_days = random.randint(0, days_back)
    delta_seconds = random.randint(0, 24 * 60 * 60 - 1)
    return now - timedelta(days=delta_days, seconds=delta_seconds)


def seed() -> None:
    fake = Faker("uk_UA")
    random.seed()

    students_n = int(os.getenv("SEED_STUDENTS", "40"))
    groups_n = int(os.getenv("SEED_GROUPS", "3"))
    teachers_n = int(os.getenv("SEED_TEACHERS", "4"))
    subjects_n = int(os.getenv("SEED_SUBJECTS", "7"))
    max_grades_per_student = int(os.getenv("SEED_MAX_GRADES_PER_STUDENT", "20"))

    with SessionLocal() as session:
        # Скидання даних.
        # Для Postgres краще TRUNCATE ... RESTART IDENTITY, щоб після seed ID знову починалися з 1
        # (і можна було тестувати команди з teacher_id=1, student_id=1 тощо).
        if session.bind and session.bind.dialect.name == "postgresql":
            session.execute(
                text(
                    "TRUNCATE TABLE grades, subjects, students, teachers, groups "
                    "RESTART IDENTITY CASCADE"
                )
            )
            session.commit()
        else:
            # Фолбек для інших БД (без скидання sequence/identity).
            session.execute(delete(Grade))
            session.execute(delete(Subject))
            session.execute(delete(Student))
            session.execute(delete(Teacher))
            session.execute(delete(Group))
            session.commit()

        groups = [Group(name=f"GR-{i+1}") for i in range(groups_n)]
        session.add_all(groups)

        teachers = [Teacher(full_name=fake.name()) for _ in range(teachers_n)]
        session.add_all(teachers)
        session.flush()

        # Предмети з прив'язкою до викладача.
        subject_names = set()
        subjects: list[Subject] = []
        while len(subjects) < subjects_n:
            name = fake.job().split(",")[0].strip()
            if name in subject_names:
                continue
            subject_names.add(name)
            subjects.append(Subject(name=name, teacher_id=random.choice(teachers).id))
        session.add_all(subjects)
        session.flush()

        students = [
            Student(full_name=fake.name(), group_id=random.choice(groups).id)
            for _ in range(students_n)
        ]
        session.add_all(students)
        session.flush()

        # Оцінки.
        grades: list[Grade] = []
        for st in students:
            grades_count = random.randint(max_grades_per_student // 2, max_grades_per_student)
            for _ in range(grades_count):
                subj = random.choice(subjects)
                grades.append(
                    Grade(
                        student_id=st.id,
                        subject_id=subj.id,
                        value=random.randint(1, 100),
                        created_at=_random_dt_within_days(365),
                    )
                )
        session.add_all(grades)
        session.commit()

        # Короткий звіт.
        st_count = session.scalar(select(func.count(Student.id)))
        print(
            f"Seed завершено. Студентів: {len(students)}, предметів: {len(subjects)}, оцінок: {len(grades)}"
        )
        print(f"Перевірка БД: студентів у БД = {st_count}")


if __name__ == "__main__":
    seed()

