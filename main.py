from __future__ import annotations

import argparse
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Grade, Group, Student, Subject, Teacher


def _parse_dt(value: str) -> datetime:
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _print_rows(rows: list[Any]) -> None:
    for row in rows:
        print(row)


def create_entity(args: argparse.Namespace) -> None:
    with SessionLocal() as session:
        if args.model == "Teacher":
            obj = Teacher(full_name=args.name)
        elif args.model == "Group":
            obj = Group(name=args.name)
        elif args.model == "Student":
            obj = Student(full_name=args.name, group_id=args.group_id)
        elif args.model == "Subject":
            obj = Subject(name=args.name, teacher_id=args.teacher_id)
        elif args.model == "Grade":
            obj = Grade(
                student_id=args.student_id,
                subject_id=args.subject_id,
                value=args.value,
                created_at=_parse_dt(args.created_at) if args.created_at else None,
            )
        else:
            raise SystemExit("Невідома модель")

        session.add(obj)
        session.commit()
        session.refresh(obj)
        print(obj)


def list_entities(args: argparse.Namespace) -> None:
    with SessionLocal() as session:
        if args.model == "Teacher":
            rows = session.scalars(select(Teacher).order_by(Teacher.id)).all()
        elif args.model == "Group":
            rows = session.scalars(select(Group).order_by(Group.id)).all()
        elif args.model == "Student":
            rows = session.scalars(select(Student).order_by(Student.id)).all()
        elif args.model == "Subject":
            rows = session.scalars(select(Subject).order_by(Subject.id)).all()
        elif args.model == "Grade":
            rows = session.scalars(select(Grade).order_by(Grade.id)).all()
        else:
            raise SystemExit("Невідома модель")

        _print_rows(list(rows))


def update_entity(args: argparse.Namespace) -> None:
    with SessionLocal() as session:
        model_map = {
            "Teacher": Teacher,
            "Group": Group,
            "Student": Student,
            "Subject": Subject,
            "Grade": Grade,
        }
        model_cls = model_map[args.model]
        obj = session.get(model_cls, args.id)
        if not obj:
            raise SystemExit(f"Запис не знайдено: {args.model} id={args.id}")

        if args.model in {"Teacher", "Group", "Student", "Subject"} and args.name is not None:
            if args.model == "Group":
                obj.name = args.name
            elif args.model == "Subject":
                obj.name = args.name
            else:
                obj.full_name = args.name

        if args.model == "Student" and args.group_id is not None:
            obj.group_id = args.group_id

        if args.model == "Subject" and args.teacher_id is not None:
            obj.teacher_id = args.teacher_id

        if args.model == "Grade":
            if args.student_id is not None:
                obj.student_id = args.student_id
            if args.subject_id is not None:
                obj.subject_id = args.subject_id
            if args.value is not None:
                obj.value = args.value
            if args.created_at is not None:
                obj.created_at = _parse_dt(args.created_at)

        session.commit()
        session.refresh(obj)
        print(obj)


def remove_entity(args: argparse.Namespace) -> None:
    with SessionLocal() as session:
        model_map = {
            "Teacher": Teacher,
            "Group": Group,
            "Student": Student,
            "Subject": Subject,
            "Grade": Grade,
        }
        model_cls = model_map[args.model]
        obj = session.get(model_cls, args.id)
        if not obj:
            raise SystemExit(f"Запис не знайдено: {args.model} id={args.id}")
        session.delete(obj)
        session.commit()
        print(f"Видалено: {args.model} id={args.id}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CLI для CRUD операцій з БД (SQLAlchemy).")
    parser.add_argument(
        "-a",
        "--action",
        required=True,
        choices=["create", "list", "update", "remove"],
        help="CRUD дія",
    )
    parser.add_argument(
        "-m",
        "--model",
        required=True,
        choices=["Teacher", "Group", "Student", "Subject", "Grade"],
        help="Модель, над якою виконується дія",
    )

    parser.add_argument("--id", type=int, help="ID запису (для update/remove)")
    parser.add_argument("-n", "--name", type=str, help="Ім'я/назва (для create/update)")

    parser.add_argument("--group-id", type=int, dest="group_id", help="group_id (Student)")
    parser.add_argument("--teacher-id", type=int, dest="teacher_id", help="teacher_id (Subject)")

    parser.add_argument("--student-id", type=int, dest="student_id", help="student_id (Grade)")
    parser.add_argument("--subject-id", type=int, dest="subject_id", help="subject_id (Grade)")
    parser.add_argument("--value", type=int, help="Оцінка 1..100 (Grade)")
    parser.add_argument(
        "--created-at",
        type=str,
        dest="created_at",
        help="Дата/час ISO (Grade), напр. 2026-05-17T20:00:00+00:00",
    )

    return parser


def validate_args(args: argparse.Namespace) -> None:
    if args.action in {"update", "remove"} and not args.id:
        raise SystemExit("Для update/remove потрібно вказати --id")

    if args.action == "create":
        if args.model in {"Teacher", "Group", "Student", "Subject"} and not args.name:
            raise SystemExit("Для create потрібно вказати -n/--name")
        if args.model == "Student" and not args.group_id:
            raise SystemExit("Для створення Student потрібно вказати --group-id")
        if args.model == "Subject" and not args.teacher_id:
            raise SystemExit("Для створення Subject потрібно вказати --teacher-id")
        if args.model == "Grade":
            if args.student_id is None or args.subject_id is None or args.value is None:
                raise SystemExit("Для створення Grade потрібно: --student-id --subject-id --value")

    if args.action == "update" and args.model == "Grade" and args.value is not None:
        if not (1 <= args.value <= 100):
            raise SystemExit("--value має бути в діапазоні 1..100")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    validate_args(args)

    if args.action == "create":
        create_entity(args)
    elif args.action == "list":
        list_entities(args)
    elif args.action == "update":
        update_entity(args)
    elif args.action == "remove":
        remove_entity(args)
    else:
        raise SystemExit("Невідома дія")


if __name__ == "__main__":
    main()
    