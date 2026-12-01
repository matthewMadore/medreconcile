# Design

## Goal

Compare what left the drug cabinet with what the chart says the patient was given, and show where they differ. Keep names and numbers out of the database.

Not a goal: deciding that someone took something, or replacing a pharmacist.

## Flow

```mermaid
flowchart LR
    CSV["CSV files<br/>cabinet, stays, drugs, staff"] --> READ[Read each row]
    FHIR["FHIR files<br/>patients, orders, doses"] --> READ
    READ -->|cannot be read| REJECT[Set aside and report]
    READ -->|good| TOKEN[Replace IDs with tokens]
    TOKEN --> DB[(PostgreSQL)]
    DB --> RULES["5 rules<br/>one SQL query each"]
    DB --> CHECKS["Bad-data checks<br/>SQL"]
    RULES --> REPORT[Report]
    CHECKS --> REPORT
    REJECT --> REPORT
    CSV --> ANON[Anonymizer]
    FHIR --> ANON
    ANON --> SAFE["Copy without<br/>PII and PHI identifiers"]
```

The anonymizer is separate. It reads the files and never uses the database.

## Classes

```mermaid
classDiagram
    class Feed {
        <<abstract>>
        +name
        +file_name
        +read(folder)
        +read_rows(path)*
        +parse(row)*
    }
    class CsvFeed {
        +read_rows(path)
    }
    class JsonFeed {
        +read_rows(path)
    }
    class Loader {
        +load(folder, load_id)
    }
    class Tokenizer {
        +patient(id)
        +staff(id)
        +record(feed, id)
        +ssn(ssn)
        +person(patient)
    }
    class KeyedHash {
        +token(purpose, value, length)
        +number(purpose, value, limit)
    }
    class Anonymizer {
        +replace(kind, value, person)
    }
    class LoadRepository {
        +start()
        +finish(load_id)
        +find_latest()
        +find_flags(load_id)
        +find_issues(load_id)
        +find_feed_status(load_id)
    }
    Feed <|-- CsvFeed
    Feed <|-- JsonFeed
    CsvFeed <|-- CabinetFeed
    CsvFeed <|-- DrugsFeed
    CsvFeed <|-- EncountersFeed
    CsvFeed <|-- StaffFeed
    JsonFeed <|-- PatientsFeed
    JsonFeed <|-- OrdersFeed
    JsonFeed <|-- AdministrationsFeed
    Loader --> Feed : reads
    Loader --> Tokenizer : uses
    Tokenizer --> KeyedHash : uses
    Anonymizer --> KeyedHash : uses
```

## One load

```mermaid
sequenceDiagram
    actor Person
    participant CLI as cli.py
    participant Run as run_pipeline
    participant Repo as LoadRepository
    participant Loader
    participant Feed
    participant DB as PostgreSQL
    Person->>CLI: pharmacy-feeds load
    CLI->>Run: folder, key, today
    Note over Run,DB: one transaction
    Run->>Repo: start()
    Repo->>DB: insert load
    Run->>Loader: load(folder, load_id)
    loop each of 7 files
        Loader->>Feed: read(folder)
        Feed-->>Loader: records and rejects
        Loader->>DB: copy rows as tokens
    end
    Run->>DB: apply_rules, 5 queries
    Run->>DB: apply_checks
    Run->>Repo: finish(load_id)
    Note over Run,DB: commit, or undo everything
    Run-->>CLI: load_id
```

## Tables

Every table except `loads` has a foreign key to `loads`. The lines below between other tables are joins on tokens, not foreign keys, because a record that points to nothing must still be loaded and reported.

```mermaid
erDiagram
    loads ||--o{ feed_status : has
    loads ||--o{ flags : has
    loads ||--o{ issues : has
    patients ||..o{ encounters : patient_token
    patients ||..o{ orders : patient_token
    patients ||..o{ administrations : patient_token
    patients ||..o{ cabinet_events : patient_token
    staff ||..o{ administrations : staff_token
    staff ||..o{ cabinet_events : staff_token
    drugs ||..o{ orders : ndc
    drugs ||..o{ administrations : ndc
    drugs ||..o{ cabinet_events : ndc
    loads {
        bigint id PK
        timestamptz finished_at
        timestamptz newest_at
    }
    patients {
        text patient_token PK
        text ssn_token
        text person_token
    }
    staff {
        text staff_token PK
    }
    drugs {
        text ndc PK
        text name
        boolean is_controlled
    }
    encounters {
        text source_token PK
        text patient_token
        timestamptz admitted_at
        timestamptz discharged_at
    }
    orders {
        text source_token PK
        text patient_token
        text ndc
        numeric dose_mg
        boolean is_in_force
    }
    administrations {
        text source_token PK
        text patient_token
        text staff_token
        text ndc
        numeric amount_mg
        boolean is_given
    }
    cabinet_events {
        text source_token PK
        text patient_token
        text staff_token
        text ndc
        text action
        numeric amount_mg
        text witness_token
    }
    flags {
        bigint id PK
        text rule
        text detail
    }
    issues {
        bigint id PK
        text kind
        text detail
    }
    feed_status {
        text feed PK
        int rows
        int rejected
    }
```

The primary keys of the loaded tables also include `load_id`.

## Vertical slice

One dose from the sample, through every layer. The person is invented.

**1. The cabinet says 10 mg was taken** (`cabinet.csv`)

```
C0000000046,P0000000041,S0000000001,4 West,00000-0001-01,remove,10,2026-11-28T09:00:00+00:00,
```

**2. The chart says 5 mg was given** (`administrations.ndjson`, shortened)

```json
{"resourceType": "MedicationAdministration", "id": "A0000000041", "status": "completed",
 "subject": {"reference": "Patient/P0000000041"},
 "performer": [{"actor": {"reference": "Practitioner/S0000000001"}}],
 "effectiveDateTime": "2026-11-28T09:20:00+00:00",
 "dosage": {"dose": {"value": 5, "unit": "mg"}}}
```

**3. Each becomes a record.** [CabinetFeed](../src/pharmacy_feeds/feeds/cabinet_feed.py) makes a `CabinetEvent` and [AdministrationsFeed](../src/pharmacy_feeds/feeds/administrations_feed.py) makes an `Administration`.

**4. The IDs become tokens.** [Tokenizer](../src/pharmacy_feeds/pipeline/tokenizer.py) gives both records the same patient token, so they still join. Tokens depend on the secret key, so yours will differ.

| Table | patient_token | staff_token | amount_mg | at |
|---|---|---|---|---|
| `cabinet_events` | PA2YNXXAORV42ORBU | SUUZZ7V57HIIGPSP4 | 10 | 09:00 |
| `administrations` | PA2YNXXAORV42ORBU | SUUZZ7V57HIIGPSP4 | 5 | 09:20 |

**5. A rule compares them.** [`UNACCOUNTED`](../src/pharmacy_feeds/rules/queries.py) adds up what was given, returned and wasted within 4 hours: 10 > 5 + 0.

**6. The report shows it.**

```
unaccounted: removed 10 mg, given 5 mg, returned or wasted 0 mg
```

## Decisions

| Decision | Why | Cost |
|---|---|---|
| One class per file format (`CsvFeed`, `JsonFeed`) and one per feed | a new file needs one small class | more files |
| Rules in SQL | the database joins and adds up, and each rule is one query | needs PostgreSQL to test |
| A keyed hash for IDs | the same person always gets the same token | whoever has the key can test a guess |
| One transaction for a load | a failed load leaves nothing half done | a large load is one long transaction |
| Bad rows are set aside | one bad row does not stop the rest | a rejected dose can make a drug look missing, so rejects are reported |
| No web pages | the pipeline is the point | the report is text |
