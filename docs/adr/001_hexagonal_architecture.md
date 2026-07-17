# Architektura Heksagonalna - AutoCross Engine

## ADR-001: Decyzja użycia Architektury Heksagonalnej

### Status
**ZAAKCEPTOWANA**

### Kontekst
Projekt AutoCross Engine wymaga czystej separacji między logiką biznesową a infrastrukturą techniczną. Wymagane było:
- Łatwe testowanie logiki biznesowej bez bazy danych
- Niezależność od frameworku web (FastAPI)
- Możliwość zamiany implementacji bazy danych lub zewnętrznych API
- Ścisłe przestrzeganie zasady SOLID

### Decyzja
Wybraliśmy **Architekturę Heksagonalną** (Ports and Adapters), inspirowaną Uncle Bobem i Alistairem Cockburnem.

### Uzasadnienie

#### 1. Testowanie (Test Independence)
- Logika domenowa (domain/) nie zależy od żadnej infrastruktury
- Testy jednostkowe domeny działają bez bazy danych
- Fake implementacje portów pozwalają testować Use Cases w izolacji

#### 2. Niezależność Frameworku
- FastAPI jest wymienny - można zastąpić innym frameworkiem
- API nie zmienia logiki biznesowej
- Zmiana frameworka = zmiana adaptera (web/)

#### 3. Elastyczność Bazy Danych
- SQLAlchemy jest wymienne
- Możemy przejść na PostgreSQL, MongoDB itp. bez zmian domeny
- Repozytorium (PartRepositoryProtocol) jest interfejsem

#### 4. Domain-Driven Design
- Każda warstwa ma jasno zdefiniowaną odpowiedzialność
- Zmiany w biznesie = zmiany w domain/
- Infrastruktura nie uderza w biznes

### Struktura Warstwowa

```
┌─────────────────────────────────────┐
│         API (FastAPI)               │  ← Adapter (wejściowy)
│     infrastructure/web/             │
├─────────────────────────────────────┤
│   Application Layer (Use Cases)     │  ← Orkiestracja
│   core/application/                 │
├─────────────────────────────────────┤
│  Domain (Entities, Services)        │  ← Logika biznesowa
│  core/domain/                       │  (BEZ zależności!)
├─────────────────────────────────────┤
│ Infrastruktura (DB, API External)   │  ← Adaptery (wyjściowe)
│ infrastructure/                     │
└─────────────────────────────────────┘
```

### Porty (Interfaces)

Porty definiują umowy między domeną a infrastrukturą:

```python
# PORT - to co domena wymaga
class PartRepositoryProtocol(Protocol):
    async def get_by_number(self, part_number: str) -> Part: ...
    async def get_substitutes(self, part_number: str) -> list[Part]: ...
```

```python
# ADAPTER - implementacja dla bazy
class SQLAlchemyPartRepository:
    async def get_by_number(self, part_number: str) -> Part:
        # konkretna logika SQLAlchemy
```

### Reguła Zależności (Dependency Rule)

⚠️ **WAŻNE**: Kierunek zawsze do wewnątrz!

```
API → Application → Domain ← Infrastructure
```

**NIEDOZWOLONE:**
- `domain/` nie może importować z `infrastructure/`
- `domain/` nie może znać o FastAPI
- `domain/` nie może znać o SQLAlchemy

**DOZWOLONE:**
- `infrastructure/` może importować z `domain/`
- `application/` może importować z `domain/`
- `web/` (API) może importować z `application/`

### Korzyści

✅ **Testowanie bez bazy**: Fake Repository zamiast bazy SQL
✅ **Niezależność Tech**: Zmiana frameworka = zmiana adaptera
✅ **Czytelność**: Każdy plik ma jasną rolę
✅ **Skalowanie**: Łatwo dodawać nowe Use Cases
✅ **Bezpieczeństwo**: Domain nigdy nie zależy od tech

### Konsekwencje

⚠️ **Więcej plików**: Struktura jest bardziej zagnieżdżona
⚠️ **Mappingowanie**: Model DB → Entity Domain (mapowanie w adapteri)
⚠️ **Krzywa uczenia**: Wymaga zrozumienia koncepcji

### Alternatywy Rozważane

1. **MVC** - Zbyt proste, domena byłaby zmieszana z kontrolerami
2. **Layered Architecture** - Brakuje separacji portów/adapterów
3. **Microservices** - Overkill dla tej skali projektu

### Referencje

- Alistair Cockburn: https://alistair.cockburn.us/hexagonal-architecture/
- Robert C. Martin (Uncle Bob): Clean Architecture
- Eric Evans: Domain-Driven Design

### Kiedy zmieniać?

Jeśli projekt zmieni się na:
- Proste CRUD bez logiki biznesowej → rozważyć MVC
- System rozpределony z wieloma mikroserwisami → Microservices

