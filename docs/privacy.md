# Privacy

## Personal data

- **Every field is classified** in the [catalog](../src/pharmacy_feeds/catalog). When making a safe copy, a field nobody classified stops the run, so a new column cannot slip through.
- **The database holds tokens**, not names, numbers or emails. A token is a hash with a secret key: the same person always gets the same token, and it cannot be reversed.
- **Logs** hold counts and kinds of errors, never values or error text.
- **The commands** that see personal data have no internet access.

## The anonymized copy

| Field | Replacement |
|---|---|
| IDs | letters and digits of the same length, the same everywhere, so files still join |
| References | the same replacement as the ID, keeping only a known type such as `Patient/` |
| Names | invented names |
| Social Security numbers | numbers starting with 9, which are never issued |
| Email | a token, keeping only very common domains |
| Phone | a number reserved for fiction |
| ZIP code | first three digits, or none where few people live |
| Birth date | moved by up to 180 days, differently for each person |
| Event times | all moved by the same amount, so records still line up |
| Free text, such as a written address | removed |

Each record is checked against its original. If an ID, number, email or phone survives, the file is not written.

### What this is not

This is pseudonymization, not certified HIPAA de-identification: dates are moved rather than removed, ages over 89 are kept, and whoever has the key can test a guess. Treat the copy as sensitive.
