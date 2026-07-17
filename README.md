# 🚗 AutoCross Engine

**System wyszukiwania zamienników części samochodowych** zbudowany na **Architekturze Heksagonalnej** (Ports and Adapters).

## 📋 Spis Treści

- [Cechy](#cechy)
- [Architektura](#architektura)
- [Instalacja](#instalacja)
- [Uruchomienie](#uruchomienie)
- [Testy](#testy)
- [API Endpoints](#api-endpoints)
- [Struktura Projektu](#struktura-projektu)
- [Technologie](#technologie)

## ✨ Cechy

✅ **Architektura Heksagonalna** - czysta separacja domeny od infrastruktury
✅ **Testy bez bazy danych** - FakeRepository dla szybkich testów jednostkowych
✅ **API REST** z FastAPI i dokumentacją Swagger
✅ **SQLAlchemy 2.0** - asynchroniczny dostęp do bazy danych
✅ **Ścisłe typowanie** - type hints wszędzie, przygotowana integracja z MyPy
✅ **Domain-Driven Design** - logika biznesowa niezależna od technologii

## 🏗️ Architektura

```
┌──────────────────────────────────────────────────────────┐
│                    API (FastAPI)                         │
│            infrastructure/web/routers/                   │
├──────────────────────────────────────────────────────────┤
│          Application Layer (Use Cases)                   │
│         core/application/use_cases.py                    │
├──────────────────────────────────────────────────────────┤
│      Domain Layer (Entities, Services, Ports)            │
│        core/domain/ (BEZ zależności!)                    │
├──────────────────────────────────────────────────────────┤
│   Infrastructure (SQLAlchemy, HTTP, Adaptery)           │
│      infrastructure/database/                           │
│      infrastructure/external/                           │
└──────────────────────────────────────────────────────────┘
```

### Reguła Zależności
- ✅ API → Application → Domain
- ✅ Infrastructure → Domain (implementuje porty)
- ❌ Domain NIE importuje Infrastructure
- ❌ Domain NIE zależy od FastAPI/SQLAlchemy

## 📦 Instalacja

### Wymagania
- Python 3.11+
- pip lub poetry

### Setup

```bash
# 1. Sklonuj repozytorium
git clone https://github.com/swistek/autocross-engine.git
cd autocross-engine

# 2. Utwórz virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# lub
venv\Scripts\activate  # Windows

# 3. Zainstaluj zależności
pip install -r requirements.txt
# lub
poetry install

# 4. Skopiuj .env.example na .env (opcjonalne)
cp .env.example .env
```

## 🚀 Uruchomienie

### Development

```bash
# Uruchom serwer (z hot-relodem)
python autocross_engine/main.py

# Serwer będzie dostępny na:
# - API: http://localhost:8000/api
# - Docs (Swagger): http://localhost:8000/api/docs
# - ReDoc: http://localhost:8000/api/redoc
# - Health Check: http://localhost:8000/health
```

### Alternatywa - Bezpośrednio uvicorn

```bash
uvicorn autocross_engine.infrastructure.web.api:app --reload --host 0.0.0.0 --port 8000
```

## 🧪 Testy

### Testy jednostkowe (Domain)

```bash
# Uruchom wszystkie testy
pytest

# Testy z coverage
pytest --cov=autocross_engine

# Tylko testy domeny
pytest autocross_engine/tests/test_domain/

# Verbose output
pytest -v
```

### Testy integracyjne (API)

```bash
# Testy API
pytest autocross_engine/tests/test_api/

# Z wyświetlaniem print'ów
pytest -s autocross_engine/tests/test_api/
```

### Sprawdzenie typów

```bash
# MyPy type checking
mypy autocross_engine --strict
```

## 🔌 API Endpoints

### Health Check
```
GET /health
```
Zwraca status serwera.

**Response (200):**
```json
{
  "status": "healthy",
  "version": "0.1.0"
}
```

### Pobierz szczegóły części
```
GET /api/v1/parts/{part_number}
```

**Parameters:**
- `part_number` (path): Numer części

**Response (200):**
```json
{
  "part_number": "P001",
  "name": "Filtr oleju",
  "category": "silnik",
  "manufacturer": "BOSCH",
  "price": 45.99,
  "stock_quantity": 100,
  "is_available": true
}
```

### Szukaj zamienników
```
GET /api/v1/parts/{part_number}/substitutes?vin={vin}&sort_by=compatibility
```

**Parameters:**
- `part_number` (path): Numer oryginalnej części
- `vin` (query): VIN pojazdu
- `sort_by` (query, optional): "compatibility" | "price" | "value"

**Response (200):**
```json
{
  "original_part_number": "P001",
  "vehicle_vin": "WBABC1234567890XY",
  "substitutes": [
    {
      "substitute_part_number": "P002",
      "substitute_name": "Filtr oleju (generyczny)",
      "substitute_price": 35.50,
      "compatibility_score": 90,
      "is_available": true
    }
  ],
  "count": 1
}
```

### Szukaj części po kategorii
```
GET /api/v1/parts/category/{category}
```

**Parameters:**
- `category` (path): Kategoria części

**Response (200):**
```json
{
  "category": "silnik",
  "parts": [
    {
      "part_number": "P001",
      "name": "Filtr oleju",
      "manufacturer": "BOSCH",
      "price": 45.99,
      "stock_quantity": 100
    }
  ],
  "count": 1
}
```

## 📁 Struktura Projektu

```
autocross_engine/
├── core/
│   ├── domain/
│   │   ├── entities.py        # Encje biznesowe (Part, Vehicle, SubstitutePart)
│   │   ├── exceptions.py      # Wyjątki domenowe
│   │   ├── ports.py           # Interfejsy (PartRepositoryProtocol, etc)
│   │   ├── services.py        # Logika biznesowa (CompatibilityEngine)
│   │   └── __init__.py
│   └── application/
│       ├── use_cases.py       # Use Cases (FindSubstitutesUseCase, etc)
│       └── __init__.py
│
├── infrastructure/
│   ├── database/
│   │   ├── session.py         # Konfiguracja SQLAlchemy
│   │   ├── models.py          # Modele ORM (PartModel, VehicleModel)
│   │   ├── repositories.py    # SQLAlchemyPartRepository
│   │   └── __init__.py
│   ├── external/
│   │   ├── vin_decoder.py     # Adapter dla dekodera VIN
│   │   └── __init__.py
│   └── web/
│       ├── api.py             # Konfiguracja FastAPI
│       ├── dependencies.py    # Dependency Injection
│       ├── routers/
│       │   ├── parts_router.py # Endpoints
│       │   └── __init__.py
│       └── __init__.py
│
├── tests/
│   ├── conftest.py            # Fixtures (FakePartRepository)
│   ├── test_domain/
│   │   ├── test_domain.py     # Testy domeny
│   │   └── __init__.py
│   └── test_api/
│       ├── test_api.py        # Testy API
│       └── __init__.py
│
├── docs/
│   └── adr/
│       └── 001_hexagonal_architecture.md  # ADR - Decyzje architektoniczne
│
├── main.py                    # Punkt wejścia aplikacji
├── requirements.txt           # Zależności
├── pyproject.toml             # Poetry config
├── pytest.ini                 # Konfiguracja pytest
├── .env.example               # Zmienne środowiskowe (example)
└── README.md                  # Ten plik
```

## 🛠️ Technologie

| Warstwa | Technologia | Wersja |
|---------|------------|--------|
| API | FastAPI | 0.104+ |
| Server | Uvicorn | 0.24+ |
| ORM | SQLAlchemy | 2.0+ |
| Async DB | aiosqlite / asyncpg | 0.19+ / 0.29+ |
| Validation | Pydantic | 2.5+ |
| HTTP | httpx | 0.25+ |
| Testing | pytest, pytest-asyncio | 7.4+, 0.21+ |
| Type Checking | MyPy | 1.7+ |

## 📚 Najważniejsze Koncepty

### Port (Interface)
```python
class PartRepositoryProtocol(Protocol):
    async def get_by_number(self, part_number: str) -> Part: ...
```
**Definicja umowy** - co domena wymaga od infrastruktury.

### Adapter (Implementation)
```python
class SQLAlchemyPartRepository:
    async def get_by_number(self, part_number: str) -> Part:
        # konkretna logika SQLAlchemy
```
**Implementacja umowy** - specyficzna technologia.

### Encja Domenowa
```python
@dataclass
class Part:
    part_number: str
    name: str
    # ... business logic methods
```
**Czysty Python** - zawiera logikę biznesową, nie importuje tech.

### Use Case
```python
class FindSubstitutesUseCase:
    async def execute(self, part_number: str, vehicle: Vehicle) -> list[SubstitutePart]:
        # orkiestruje: repository → engine → sorting
```
**Orkiestracja** - łączy komponenty do wykonania konkretnego scenariusza.

## 🔄 Przepływ Żądania

```
1. HTTP Request (GET /api/v1/parts/P001/substitutes?vin=...)
   ↓
2. FastAPI Router (parts_router.py)
   ↓
3. Use Case (FindSubstitutesUseCase)
   ↓
4. Repository (SQLAlchemyPartRepository)
   ↓
5. Database (SQLAlchemy)
   ↓
6. Domain Services (CompatibilityEngine)
   ↓
7. Response JSON
```