from __future__ import annotations

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Grade, Group, Student, Subject, Teacher


def select_1(session: Session):
    """Знайти 5 студентів із найбільшим середнім балом з усіх предметів."""
    stmt = (
        select(
            Student.id,
            Student.full_name,
            func.round(func.avg(Grade.value), 2).label("avg_grade"),
        )
        .join(Grade, Grade.student_id == Student.id)
        .group_by(Student.id)
        .order_by(desc(func.avg(Grade.value)))
        .limit(5)
    )
    return session.execute(stmt).mappings().all()


def select_2(session: Session, subject_id: int):
    """Знайти студента з найвищим середнім балом з певного предмета."""
    stmt = (
        select(
            Student.id,
            Student.full_name,
            func.round(func.avg(Grade.value), 2).label("avg_grade"),
        )
        .join(Grade, Grade.student_id == Student.id)
        .where(Grade.subject_id == subject_id)
        .group_by(Student.id)
        .order_by(desc(func.avg(Grade.value)))
        .limit(1)
    )
    return session.execute(stmt).mappings().first()


def select_3(session: Session, subject_id: int):
    """Знайти середній бал у групах з певного предмета."""
    stmt = (
        select(
            Group.id,
            Group.name,
            func.round(func.avg(Grade.value), 2).label("avg_grade"),
        )
        .join(Student, Student.group_id == Group.id)
        .join(Grade, Grade.student_id == Student.id)
        .where(Grade.subject_id == subject_id)
        .group_by(Group.id)
        .order_by(Group.name)
    )
    return session.execute(stmt).mappings().all()


def select_4(session: Session):
    """Знайти середній бал на потоці (по всій таблиці оцінок)."""
    stmt = select(func.round(func.avg(Grade.value), 2).label("avg_grade"))
    return session.execute(stmt).scalar_one()


def select_5(session: Session, teacher_id: int):
    """Знайти які курси (предмети) читає певний викладач."""
    stmt = select(Subject.id, Subject.name).where(Subject.teacher_id == teacher_id).order_by(Subject.name)
    return session.execute(stmt).mappings().all()


def select_6(session: Session, group_id: int):
    """Знайти список студентів у певній групі."""
    stmt = (
        select(Student.id, Student.full_name)
        .where(Student.group_id == group_id)
        .order_by(Student.full_name)
    )
    return session.execute(stmt).mappings().all()


def select_7(session: Session, group_id: int, subject_id: int):
    """Знайти оцінки студентів у певній групі з певного предмета."""
    stmt = (
        select(
            Student.id.label("student_id"),
            Student.full_name,
            Grade.value,
            Grade.created_at,
        )
        .join(Grade, Grade.student_id == Student.id)
        .where(Student.group_id == group_id, Grade.subject_id == subject_id)
        .order_by(Student.full_name, Grade.created_at)
    )
    return session.execute(stmt).mappings().all()


def select_8(session: Session, teacher_id: int):
    """Знайти середній бал, який ставить певний викладач зі своїх предметів."""
    stmt = (
        select(func.round(func.avg(Grade.value), 2).label("avg_grade"))
        .join(Subject, Subject.id == Grade.subject_id)
        .where(Subject.teacher_id == teacher_id)
    )
    return session.execute(stmt).scalar_one()


def select_9(session: Session, student_id: int):
    """Знайти список курсів (предметів), які відвідує певний студент (є оцінки)."""
    stmt = (
        select(Subject.id, Subject.name)
        .join(Grade, Grade.subject_id == Subject.id)
        .where(Grade.student_id == student_id)
        .distinct()
        .order_by(Subject.name)
    )
    return session.execute(stmt).mappings().all()


def select_10(session: Session, student_id: int, teacher_id: int):
    """Список курсів, які певному студенту читає певний викладач."""
    stmt = (
        select(Subject.id, Subject.name)
        .where(Subject.teacher_id == teacher_id)
        .join(Grade, Grade.subject_id == Subject.id)
        .where(Grade.student_id == student_id)
        .distinct()
        .order_by(Subject.name)
    )
    return session.execute(stmt).mappings().all()


def select_11(session: Session, teacher_id: int, student_id: int):
    """Середній бал, який певний викладач ставить певному студентові."""
    stmt = (
        select(func.round(func.avg(Grade.value), 2).label("avg_grade"))
        .join(Subject, Subject.id == Grade.subject_id)
        .where(Subject.teacher_id == teacher_id, Grade.student_id == student_id)
    )
    return session.execute(stmt).scalar_one()


def select_12(session: Session, group_id: int, subject_id: int):
    """Оцінки студентів у групі з предмета на останньому занятті (за останньою датою)."""
    last_dt_subq = (
        select(func.max(Grade.created_at))
        .join(Student, Student.id == Grade.student_id)
        .where(Student.group_id == group_id, Grade.subject_id == subject_id)
        .scalar_subquery()
    )

    stmt = (
        select(
            Student.id.label("student_id"),
            Student.full_name,
            Grade.value,
            Grade.created_at,
        )
        .join(Grade, Grade.student_id == Student.id)
        .where(
            Student.group_id == group_id,
            Grade.subject_id == subject_id,
            Grade.created_at == last_dt_subq,
        )
        .order_by(Student.full_name)
    )
    return session.execute(stmt).mappings().all()


def _pick_any_ids(session: Session) -> tuple[int, int, int]:
    student_id = session.scalar(select(Student.id).order_by(func.random()).limit(1))
    group_id = session.scalar(select(Group.id).order_by(func.random()).limit(1))
    subject_id = session.scalar(select(Subject.id).order_by(func.random()).limit(1))
    if not (student_id and group_id and subject_id):
        raise RuntimeError("База порожня. Спочатку запустіть міграції та `seed.py`.")
    return int(student_id), int(group_id), int(subject_id)


def _pick_any_teacher_id(session: Session) -> int:
    teacher_id = session.scalar(select(Teacher.id).order_by(func.random()).limit(1))
    if not teacher_id:
        raise RuntimeError("Викладачів не знайдено. Спочатку запустіть `seed.py`.")
    return int(teacher_id)


if __name__ == "__main__":
    with SessionLocal() as session:
        student_id, group_id, subject_id = _pick_any_ids(session)
        teacher_id = _pick_any_teacher_id(session)

        print("1)", select_1(session))
        print("2)", select_2(session, subject_id=subject_id))
        print("3)", select_3(session, subject_id=subject_id))
        print("4)", select_4(session))
        print("5)", select_5(session, teacher_id=teacher_id))
        print("6)", select_6(session, group_id=group_id))
        print("7)", select_7(session, group_id=group_id, subject_id=subject_id)[:10], "...")  # приклад
        print("8)", select_8(session, teacher_id=teacher_id))
        print("9)", select_9(session, student_id=student_id))
        print("10)", select_10(session, student_id=student_id, teacher_id=teacher_id))
        print("11)", select_11(session, teacher_id=teacher_id, student_id=student_id))
        print("12)", select_12(session, group_id=group_id, subject_id=subject_id))

