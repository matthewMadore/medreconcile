# MedReconcile

**Finds medication that goes missing in a hospital.** It is a Python and PostgreSQL pipeline that compares drug-cabinet records with patient charts and flags what does not add up. It also makes a copy of the data with PII and PHI identifiers replaced.

Sample project. Every person, hospital and record is invented.

![The report for the sample: five records that do not add up, and 22 cases of bad data](docs/images/report.png)

## Purpose

The cabinet knows who took a drug out. The chart knows what the patient was given. They are different systems, so a mismatch is easy to miss. For a controlled drug, the rule is simple:

**taken = given + returned + wasted**

When it does not hold, either someone typed something wrong or a drug went missing. A flag means **look at this**. It never means that someone took something.

## Start it

You need [Docker](https://docs.docker.com/get-started/get-docker/) running, and Git. The commands are for macOS or Linux (on Windows, use WSL).

```
git clone https://github.com/matthewMadore/medreconcile.git
cd medreconcile
./setup.sh                                     # makes local secrets in .env

docker compose run --rm --build app sample     # 1. write invented hospital files to data/feeds
docker compose run --rm app load               # 2. load them and find problems
docker compose run --rm app report             # 3. print the report above
docker compose run --rm app anonymize          # 4. write the anonymized copy to data/safe
```

Run the tests, then stop everything and delete its database:

```
docker compose run --rm --build tests
docker compose down -v
```

## The anonymizer

![One invented patient before and after: the ID, name, SSN, birth date, email, phone and ZIP code are replaced, and the address is removed](docs/images/anonymize.png)

Both pictures are rendered from the real output on the sample.

## How it works

```mermaid
flowchart LR
    CSV["CSV files<br/>cabinet, stays, drugs, staff"] --> TOKEN[IDs become tokens]
    FHIR["FHIR files<br/>patients, orders, doses"] --> TOKEN
    TOKEN --> DB[(PostgreSQL)]
    DB --> SQL["SQL rules and<br/>bad-data checks"]
    SQL --> REPORT[Report]
    CSV --> ANON[Anonymizer]
    FHIR --> ANON
    ANON --> SAFE["Copy without<br/>PII and PHI identifiers"]
```

The [design document](docs/design.md) has the class, sequence and table diagrams, the decisions, and [one dose followed through every layer](docs/design.md#vertical-slice).

| Folder in `src/pharmacy_feeds` | What |
|---|---|
| `feeds`, `fhir` | reading each file, setting bad rows aside |
| `pipeline` | one run, saved all together or not at all |
| [`rules`](docs/rules.md), `quality` | the SQL that finds problems and bad data |
| [`anonymize`, `catalog`](docs/privacy.md) | what each field reveals, and its replacement |
| `sample` | the invented hospital |

Patients, orders and doses are FHIR® R4 (4.0.1), the version named in the [federal health IT rules](https://www.law.cornell.edu/cfr/text/45/170.215). The tests read [official HL7® examples](tests/unit/feeds/data/hl7/SOURCE.md), unchanged. See [what is and is not supported](docs/fhir.md).

## Results

The sample plants one example of each of the 5 rules among 40 normal patients. All 5 are found and nothing else is flagged. The rules were written to find these problems, so this shows that they work, not how well they would do at a real hospital.

## Tests

296 tests mirror the source folders. Each rule's tests hold the [full feeds and the flags expected](tests/integration/rules/data). Ruff and mypy (strict) are clean, and coverage is 99%. To check the tests themselves, 14 mistakes were put into the code on purpose, and every one made a test fail.

## Limits

- The people and doses are invented, and so are the CSV layouts. Real feeds are messier.
- Only part of FHIR is read, and no US Core profile is checked.
- The thresholds, such as four hours to give a dose, are guesses that a pharmacist would set.
- Drips, patches and patient-controlled pumps are not modeled.
- Feeds are whole files, loaded by hand. There is no schedule, and no live connection to a hospital.
- The anonymized copy is not certified HIPAA de-identification. See [why](docs/privacy.md#what-this-is-not).

## Background

One [published study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9353695/) that combined these systems found 22 known cases a median of 74 days sooner. It used machine learning. This project uses plain SQL rules.
