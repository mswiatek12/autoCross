# 📊 AutoCross Engine - Schema Bazy Danych

## Diagram ER

```
┌─────────────────────────────┐
│         PARTS               │
├─────────────────────────────┤
│ id (PK)                     │
│ part_number (UNIQUE)        │
│ name                        │
│ category                    │
│ manufacturer                │
│ price                       │
│ stock_quantity              │
│ compatible_models (JSON)    │
│ created_at                  │
└─────────────────────────────┘
         │
         │ (1:N)
         │ original_part_id
         ▼
┌─────────────────────────────────────────┐
│  SUBSTITUTE_RELATIONSHIPS               │
├─────────────────────────────────────────┤
│ id (PK)                                 │
│ original_part_id (FK → PARTS)           │
│ substitute_part_id (FK → PARTS)         │
│ compatibility_score                     │
│ notes                                   │
│ created_at                              │
└─────────────────────────────────────────┘

┌─────────────────────────────┐
│       VEHICLES              │
├─────────────────────────────┤
│ id (PK)                     │
│ vin (UNIQUE, 17 chars)      │
│ make                        │
│ model                       │
│ year                        │
│ engine_type                 │
│ registered_at               │
└─────────────────────────────┘
```

## Tabele

### PARTS - Części Samochodowe

| Kolumna | Typ | Ograniczenia | Opis |
|---------|-----|-------------|------|
| id | INTEGER | PK, AUTO_INCREMENT | Unikalny identyfikator |
| part_number | VARCHAR(50) | UNIQUE, NOT NULL, INDEX | Numer części (np. "P001") |
| name | VARCHAR(255) | NOT NULL | Nazwa części (np. "Filtr oleju") |
| category | VARCHAR(100) | NOT NULL, INDEX | Kategoria (np. "silnik") |
| manufacturer | VARCHAR(255) | NOT NULL | Producent (np. "BOSCH") |
| price | FLOAT | NOT NULL | Cena w PLN |
| stock_quantity | INTEGER | DEFAULT 0 | Dostęp na magazynie |
| compatible_models | TEXT | DEFAULT "" | JSON lista kompatybilnych modeli |
| created_at | DATETIME | DEFAULT now() | Data utworzenia rekordu |

**Indeksy:**
- PRIMARY KEY (id)
- UNIQUE (part_number)
- INDEX (category)
- INDEX (part_number) - dla szybkiego wyszukiwania

**Przykładowe dane:**
```sql
INSERT INTO parts (part_number, name, category, manufacturer, price, stock_quantity, compatible_models)
VALUES (
  'P001',
  'Filtr oleju',
  'silnik',
  'BOSCH',
  45.99,
  100,
  '["BMW 320i (2020)", "BMW 330i (2020)"]'
);
```

### VEHICLES - Pojazdy

| Kolumna | Typ | Ograniczenia | Opis |
|---------|-----|-------------|------|
| id | INTEGER | PK, AUTO_INCREMENT | Unikalny identyfikator |
| vin | VARCHAR(17) | UNIQUE, NOT NULL, INDEX | Vehicle ID Number (17 znaków) |
| make | VARCHAR(100) | NOT NULL | Marka pojazdu (np. "BMW") |
| model | VARCHAR(100) | NOT NULL | Model (np. "320i") |
| year | INTEGER | NOT NULL | Rok produkcji |
| engine_type | VARCHAR(50) | NOT NULL | Typ silnika (benzyna, diesel, hybrid) |
| registered_at | DATETIME | DEFAULT now() | Data rejestracji |

**Indeksy:**
- PRIMARY KEY (id)
- UNIQUE (vin)
- INDEX (vin) - dla szybkiego wyszukiwania

**Przykładowe dane:**
```sql
INSERT INTO vehicles (vin, make, model, year, engine_type)
VALUES (
  'WBABC1234567890XY',
  'BMW',
  '320i',
  2020,
  'benzyna'
);
```

### SUBSTITUTE_RELATIONSHIPS - Relacje Zamiany

| Kolumna | Typ | Ograniczenia | Opis |
|---------|-----|-------------|------|
| id | INTEGER | PK, AUTO_INCREMENT | Unikalny identyfikator |
| original_part_id | INTEGER | NOT NULL, INDEX, FK → PARTS | Oryginalna część |
| substitute_part_id | INTEGER | NOT NULL, FK → PARTS | Część zamienna |
| compatibility_score | INTEGER | DEFAULT 0 | Wynik kompatybilności (0-100) |
| notes | TEXT | NULL | Dodatkowe uwagi |
| created_at | DATETIME | DEFAULT now() | Data utworzenia relacji |

**Indeksy:**
- PRIMARY KEY (id)
- FOREIGN KEY (original_part_id)
- FOREIGN KEY (substitute_part_id)
- INDEX (original_part_id) - dla szybkiego wyszukiwania zamienników

**Constraints:**
- `original_part_id` != `substitute_part_id` (część nie może być zamiennikiem dla siebie)

**Przykładowe dane:**
```sql
INSERT INTO substitute_relationships (original_part_id, substitute_part_id, compatibility_score, notes)
VALUES (
  (SELECT id FROM parts WHERE part_number = 'P001'),
  (SELECT id FROM parts WHERE part_number = 'P002'),
  90,
  'Doskonała zamiana, tańsza alternatywa'
);
```

## SQL Queries - Przykłady

### Znajdź wszystkie zamienniki dla części

```sql
SELECT
    p1.part_number AS original,
    p2.part_number AS substitute,
    p2.name,
    p2.price,
    sr.compatibility_score
FROM substitute_relationships sr
JOIN parts p1 ON sr.original_part_id = p1.id
JOIN parts p2 ON sr.substitute_part_id = p2.id
WHERE p1.part_number = 'P001'
ORDER BY sr.compatibility_score DESC;
```

### Części dostępne w danej kategorii

```sql
SELECT
    part_number,
    name,
    manufacturer,
    price,
    stock_quantity
FROM parts
WHERE category = 'silnik'
    AND stock_quantity > 0
ORDER BY price ASC;
```

### Statystyka - ile zamienników ma każda część

```sql
SELECT
    p.part_number,
    p.name,
    COUNT(sr.id) AS substitute_count,
    AVG(sr.compatibility_score) AS avg_compatibility
FROM parts p
LEFT JOIN substitute_relationships sr ON p.id = sr.original_part_id
GROUP BY p.id
ORDER BY substitute_count DESC;
```

### Części bez dostępnych zamienników

```sql
SELECT
    p.part_number,
    p.name,
    p.stock_quantity
FROM parts p
WHERE p.id NOT IN (
    SELECT DISTINCT original_part_id
    FROM substitute_relationships
)
ORDER BY p.name;
```

## Migracje (Alembic)

### Inicjalizacja Alembic

```bash
alembic init alembic
```

### Tworzenie Migracji

```bash
# Automatyczna migracja z modeli
alembic revision --autogenerate -m "Initial schema"

# Ręczna migracja
alembic revision -m "Add new column"
```

### Uruchamianie Migracji

```bash
# Upgrade do najnowszej wersji
alembic upgrade head

# Downgrade o jedną wersję
alembic downgrade -1

# Upgrade do konkretnej wersji
alembic upgrade 12345abcde
```

## Backupy i Maintenance

### Backup SQLite

```bash
# Proste skopiowanie pliku
cp autocross.db autocross.db.backup

# Lub z komendą SQL
sqlite3 autocross.db ".backup autocross.db.backup"
```

### Vacuum (optymalizacja)

```bash
sqlite3 autocross.db "VACUUM;"
```

### Analiza Wydajności

```sql
-- Najpopularniejsze zapytania
EXPLAIN QUERY PLAN
SELECT * FROM parts WHERE category = 'silnik';
```

## PostgreSQL - Produkcja

Aby przejść na PostgreSQL w produkcji:

1. Zmień `DATABASE_URL`:
```python
# infrastructure/database/session.py
DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/autocross"
```

2. Zainstaluj driver:
```bash
pip install asyncpg
```

3. Tabele będą tworzone automatycznie (SQLAlchemy)

## Notatki Dotyczące Wydajności

### Indeksy Krytyczne
- `parts.part_number` - szybkie wyszukiwanie części
- `parts.category` - szybkie filtrowanie po kategorii
- `substitute_relationships.original_part_id` - szybkie wyszukiwanie zamienników
- `vehicles.vin` - szybkie wyszukiwanie pojazdu

### N+1 Queries
Unikaj w Use Cases:
```python
# ❌ N+1 Problem
for part in parts:
    substitutes = await repo.get_substitutes(part.id)  # Zapytanie w pętli!

# ✅ Dobrze
substitutes = await repo.get_all_substitutes_bulk(part_ids)  # Jedno zapytanie
```

## Archival & Soft Delete

Opcjonalnie - dla przyszłych wersji:

```python
# Dodaj do models.py
deleted_at = Column(DateTime, nullable=True)

# Soft delete query
WHERE deleted_at IS NULL
```

