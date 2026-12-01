# Rules

Each rule is [one SQL query](../src/pharmacy_feeds/rules/queries.py). The report shows [what often explains it](../src/pharmacy_feeds/rules/meanings.py).

| Rule | Flags when |
|---|---|
| `unaccounted` | more was removed than given, returned and wasted within 4 hours |
| `given_not_taken` | the chart has a dose with no removal |
| `after_discharge` | the patient was not staying, with 30 minutes of grace |
| `no_order` | no order covers the time, with 60 minutes for urgent ones |
| `waste_not_witnessed` | no witness, or their own witness |

## Choices that avoid false alarms

- **Late feeds.** A window that is still open when the slowest feed ends is not judged.
- **Clocks that differ.** The cabinet may be ahead of the chart, so a window reaches back 30 minutes, unless an earlier removal is in the way.
- **Two removals.** Each has its own window, so one dose cannot cover both.
- **The same record twice.** A repeated row is kept once and reported as bad data, so it cannot make a drug look missing.
- **Missing stays.** With no stay for someone at all, `after_discharge` says nothing about them.
- **Doses that were not given.** A chart entry counts as given only if its [FHIR status](fhir.md#what-counts) says so.
- **Orders that allow nothing.** A cancelled, draft or proposed order is not an order to give.

## Bad data

Each check is [one SQL query](../src/pharmacy_feeds/quality/queries.py), except for the first two, which happen while [loading](../src/pharmacy_feeds/pipeline/loader.py).

| Check | Finds |
|---|---|
| `rejected_row` | a row that cannot be read, such as "five" for an amount |
| `repeated_record` | an ID that arrived again, and whether its values differ |
| `invalid_ssn`, `shared_ssn` | a number that is never issued, or one number for two people |
| `same_name_and_birth_date` | the same person under two patient IDs |
| `swapped_names` | first and last name the wrong way around |
| `impossible_birth_date`, `impossible_stay` | missing, in the future or over 120 years ago; discharged before admission |
| `unknown_drug`, `unknown_patient`, `unknown_staff` | a record that points to nothing |
| `not_positive` | an amount of zero or less |

## Where the rules come from

- The balance of taken, given, returned and wasted, and keeping removals that have no chart entry: [a published study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9353695/) of comparing these systems.
- The others are reasonable inferences that a pharmacist would need to confirm.
- Why it matters: hospitals must [keep records of controlled drugs and report losses](https://www.law.cornell.edu/cfr/text/42/482.25). The rules do not say to compare systems this way.
