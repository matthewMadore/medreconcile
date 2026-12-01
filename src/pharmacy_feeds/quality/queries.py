"""Checks for bad data, one query each.

Combined keys are compared as tokens: a token of first name, last name
and birth date stands for all three.
"""

from pharmacy_feeds.enums import IssueKind

INSERT = "insert into issues (load_id, kind, feed, record_token, detail)"

INVALID_SSN = f"""
    {INSERT}
    select load_id, 'invalid_ssn', 'patients', patient_token, 'not a number that is issued'
    from patients where load_id = %(load)s and ssn_is_valid = false
"""

SHARED_SSN = f"""
    {INSERT}
    select load_id, 'shared_ssn', 'patients', patient_token, 'shared with a different person'
    from (
        select p.*, min(person_token) over same <> max(person_token) over same as differs
        from patients p where load_id = %(load)s and ssn_token is not null
        window same as (partition by ssn_token)
    ) as shared where differs
"""

SAME_NAME_AND_BIRTH_DATE = f"""
    {INSERT}
    select load_id, 'same_name_and_birth_date', 'patients', patient_token,
           times || ' records with this name and birth date'
    from (
        select p.*, count(*) over (partition by person_token) as times
        from patients p where load_id = %(load)s
    ) as counted where times > 1
"""

SWAPPED_NAMES = f"""
    {INSERT}
    select a.load_id, 'swapped_names', 'patients', a.patient_token,
           'another record has the names the other way around'
    from patients a
    join patients b on b.load_id = a.load_id and b.swapped_token = a.person_token
                   and b.patient_token <> a.patient_token
    where a.load_id = %(load)s and a.person_token <> a.swapped_token
"""

IMPOSSIBLE_BIRTH_DATE = f"""
    {INSERT}
    select load_id, 'impossible_birth_date', 'patients', patient_token,
           'missing, in the future or too long ago'
    from patients where load_id = %(load)s and not birth_date_is_possible
"""

IMPOSSIBLE_STAY = f"""
    {INSERT}
    select load_id, 'impossible_stay', 'encounters', source_token, 'discharged before admission'
    from encounters where load_id = %(load)s and discharged_at < admitted_at
"""

USES = """
    select load_id, 'orders' as feed, source_token, patient_token, null as staff_token, ndc,
           dose_mg as amount
    from orders where load_id = %(load)s
    union all
    select load_id, 'administrations', source_token, patient_token, staff_token, ndc,
           case when is_given then amount_mg end
    from administrations where load_id = %(load)s
    union all
    select load_id, 'cabinet_events', source_token, patient_token, staff_token, ndc, amount_mg
    from cabinet_events where load_id = %(load)s and action <> 'cancel'
"""

UNKNOWN_DRUG = f"""
    {INSERT}
    select u.load_id, 'unknown_drug', u.feed, u.source_token, 'the drug is not in the list'
    from ({USES}) as u
    where not exists (select 1 from drugs d where d.load_id = u.load_id and d.ndc = u.ndc)
"""

UNKNOWN_PATIENT = f"""
    {INSERT}
    select u.load_id, 'unknown_patient', u.feed, u.source_token, 'there is no such patient'
    from ({USES}) as u
    where not exists (select 1 from patients p
                      where p.load_id = u.load_id and p.patient_token = u.patient_token)
"""

UNKNOWN_STAFF = f"""
    {INSERT}
    select u.load_id, 'unknown_staff', u.feed, u.source_token, 'there is no such staff member'
    from ({USES}) as u
    where u.staff_token is not null and not exists (
        select 1 from staff s where s.load_id = u.load_id and s.staff_token = u.staff_token)
"""

NOT_POSITIVE = f"""
    {INSERT}
    select u.load_id, 'not_positive', u.feed, u.source_token, 'the amount is not above zero'
    from ({USES}) as u where u.amount <= 0
"""

CHECKS = {
    IssueKind.INVALID_SSN: INVALID_SSN,
    IssueKind.SHARED_SSN: SHARED_SSN,
    IssueKind.SAME_NAME_AND_BIRTH_DATE: SAME_NAME_AND_BIRTH_DATE,
    IssueKind.SWAPPED_NAMES: SWAPPED_NAMES,
    IssueKind.IMPOSSIBLE_BIRTH_DATE: IMPOSSIBLE_BIRTH_DATE,
    IssueKind.IMPOSSIBLE_STAY: IMPOSSIBLE_STAY,
    IssueKind.UNKNOWN_DRUG: UNKNOWN_DRUG,
    IssueKind.UNKNOWN_PATIENT: UNKNOWN_PATIENT,
    IssueKind.UNKNOWN_STAFF: UNKNOWN_STAFF,
    IssueKind.NOT_POSITIVE: NOT_POSITIVE,
}
