# FHIR

The source is [FHIR® R4](https://hl7.org/fhir/R4/) (4.0.1), published by HL7 under [CC0](https://hl7.org/fhir/R4/license.html). HL7® and FHIR® are registered trademarks of Health Level Seven International, and their use here does not mean endorsement. This project is not affiliated with HL7.

## What is read

| Resource | Elements |
|---|---|
| [Patient](https://hl7.org/fhir/R4/patient.html) | `id`, `name` (the official one first), `birthDate`, `identifier` ([US SSN](http://hl7.org/fhir/sid/us-ssn)) |
| [MedicationRequest](https://hl7.org/fhir/R4/medicationrequest.html) | `id`, `status`, `intent`, `doNotPerform`, `medication[x]`, `subject`, `authoredOn`, `dosageInstruction` ([dosage](https://hl7.org/fhir/R4/dosage.html), [timing](https://hl7.org/fhir/R4/datatypes.html#Timing)) |
| [MedicationAdministration](https://hl7.org/fhir/R4/medicationadministration.html) | `id`, `status`, `medication[x]`, `subject`, `effective[x]`, `performer`, `dosage.dose` |

## What counts

The statuses are defined by HL7. Which of them count here is our choice.

| | Counts | Does not count |
|---|---|---|
| [Dose](https://hl7.org/fhir/R4/valueset-medication-admin-status.html) | completed, in-progress, on-hold, stopped | not-done, entered-in-error, unknown |
| [Order](https://hl7.org/fhir/R4/valueset-medicationrequest-status.html) | active, on-hold, completed, stopped | cancelled, draft, entered-in-error, unknown |
| [Intent](https://hl7.org/fhir/R4/valueset-medicationrequest-intent.html) | order, original-order, reflex-order, filler-order, instance-order | proposal, plan, option |

A stopped order allowed the doses before it was stopped, but the resource does not say when that was. Until its period ends, it is treated as in force.

## Not supported

A resource that cannot be read safely is set aside and reported, never guessed.

- Drugs need an [NDC](https://hl7.org/fhir/R4/ndc.html), because that is what the cabinet uses. RxNorm and SNOMED codes are refused.
- Amounts need a [UCUM](https://hl7.org/fhir/R4/ucum.html) unit of `mg`, `g` or `ug`. Tablets and milliliters are refused, because the strength is not known.
- An order needs exactly one dosage instruction, and a time with an offset.
- A dose needs a `Practitioner` who gave it.
- A drug in another file (`Medication/123`) is not looked up. One inside the resource is.
- How often a dose may be given is not read. Only the period of the order is.
- [US Core](https://hl7.org/fhir/us/core/) profiles, extensions and live FHIR servers.

The invented sample was checked once against HL7's [JSON schema](https://hl7.org/fhir/R4/fhir.schema.json.zip), and all 141 resources were valid. This is a check of their shape, not a certification.

Of the 10 official medication examples in the tests, 3 can be read and 7 are refused for these reasons.

The anonymizer is stricter: it stops at any element the [catalog](../src/pharmacy_feeds/catalog) does not list.
