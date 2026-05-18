## HW3: Postgres + SQLAlchemy + Alembic + Faker

### Швидкий старт

1. Запустіть Postgres у Docker (локально):

```bash
docker run --name hw3-postgres -p 5432:5432 -e POSTGRES_PASSWORD=mysecretpassword -d postgres
```

2. Створіть БД (опційно; можна використати дефолтну `postgres`) і задайте рядок підключення:

```bash
export DATABASE_URL="postgresql+psycopg://postgres:mysecretpassword@localhost:5432/postgres"
```

3. Встановіть залежності та застосуйте міграції:

```bash
poetry install
poetry run alembic upgrade head
```

4. Заповніть БД випадковими даними:

```bash
poetry run python seed.py
```

5. Запустіть демо-запити (10 вибірок):

```bash
poetry run python my_select.py
```

### Файли

- `app/db.py`: engine + фабрика сесій
- `app/models.py`: моделі SQLAlchemy
- `alembic/`: міграції
- `seed.py`: генерація випадкових даних (Faker)
- `my_select.py`: `select_1` ... `select_10`
