"""The rules, one query each.

A flag means that records do not add up. It never means that someone
took something: late feeds and forgotten entries look the same.
"""

from pharmacy_feeds.enums import Rule

# How long after a removal a dose may be given, wasted or returned.
WINDOW = "4 hours"
# Tolerance for clocks that differ and for what is written down late.
GRACE = "30 minutes"
# An urgent dose may be removed before its order is entered.
OVERRIDE = "60 minutes"

# Each removal starts a window that ends with the next removal of the
# same drug by the same person for the same patient. The cabinet's clock
# may be ahead of the chart's, so a window also reaches back a little,
# unless an earlier window is in the way.
WINDOWS = f"""
    with controlled as (
        select e.* from cabinet_events e
        join drugs d on d.load_id = e.load_id and d.ndc = e.ndc and d.is_controlled
        where e.load_id = %(load)s
    ), ordered as (
        select c.*, lag(c.at) over same as previous_at, lead(c.at) over same as next_at
        from controlled c where c.action = 'remove'
        window same as (partition by c.patient_token, c.staff_token, c.ndc
                        order by c.at, c.source_token)
    ), windows as (
        select o.*, least(o.at + interval '{WINDOW}', o.next_at) as ends_at,
               case when o.previous_at + interval '{WINDOW}' > o.at - interval '{GRACE}'
                    then o.at else o.at - interval '{GRACE}' end as starts_at
        from ordered o
    )
"""
INSERT = """
    insert into flags (load_id, key, rule, staff_token, patient_token, unit, ndc, at, detail)
"""

UNACCOUNTED = f"""
    {WINDOWS}, totals as (
        select w.source_token, w.staff_token, w.patient_token, w.unit, w.ndc, w.at, w.ends_at,
               w.amount_mg as removed,
               (select coalesce(sum(a.amount_mg), 0) from administrations a
                where a.load_id = %(load)s and a.is_given
                  and a.patient_token = w.patient_token
                  and a.ndc = w.ndc and a.staff_token = w.staff_token
                  and a.at >= w.starts_at and a.at < w.ends_at) as given,
               (select coalesce(sum(c.amount_mg), 0) from cabinet_events c
                where c.load_id = %(load)s and c.action in ('return', 'waste')
                  and c.patient_token = w.patient_token
                  and c.ndc = w.ndc and c.staff_token = w.staff_token
                  and c.at >= w.starts_at and c.at < w.ends_at) as put_back
        from windows w
        where w.ends_at <= (select newest_at from loads where id = %(load)s)
    )
    {INSERT}
    select %(load)s, 'unaccounted:' || source_token, 'unaccounted', staff_token, patient_token,
           unit, ndc, at,
           'removed ' || trim_scale(removed) || ' mg, given ' || trim_scale(given)
           || ' mg, returned or wasted ' || trim_scale(put_back) || ' mg'
    from totals where removed > given + put_back
"""

GIVEN_NOT_TAKEN = f"""
    {WINDOWS}
    {INSERT}
    select %(load)s, 'given_not_taken:' || a.source_token, 'given_not_taken', a.staff_token,
           a.patient_token, null, a.ndc, a.at,
           'given ' || trim_scale(a.amount_mg) || ' mg without a removal'
    from administrations a
    join drugs d on d.load_id = a.load_id and d.ndc = a.ndc and d.is_controlled
    where a.load_id = %(load)s and a.is_given
      and a.at + interval '{GRACE}' <= (select newest_at from loads where id = %(load)s)
      and not exists (
        select 1 from windows w
        where w.patient_token = a.patient_token and w.ndc = a.ndc
          and a.at >= w.at - interval '{GRACE}' and a.at < w.at + interval '{WINDOW}')
"""

AFTER_DISCHARGE = f"""
    {WINDOWS}
    {INSERT}
    select %(load)s, 'after_discharge:' || w.source_token, 'after_discharge', w.staff_token,
           w.patient_token, w.unit, w.ndc, w.at, 'removed when the patient was not staying'
    from windows w
    where exists (select 1 from encounters e
                  where e.load_id = %(load)s and e.patient_token = w.patient_token)
      and not exists (
        select 1 from encounters e
        where e.load_id = %(load)s and e.patient_token = w.patient_token
          and w.at >= e.admitted_at - interval '{GRACE}'
          and w.at <= coalesce(e.discharged_at, 'infinity') + interval '{GRACE}')
"""

NO_ORDER = f"""
    {WINDOWS}
    {INSERT}
    select %(load)s, 'no_order:' || w.source_token, 'no_order', w.staff_token, w.patient_token,
           w.unit, w.ndc, w.at, 'removed without an order'
    from windows w
    where w.at + interval '{OVERRIDE}' <= (select newest_at from loads where id = %(load)s)
      and not exists (
        select 1 from orders o
        where o.load_id = %(load)s and o.is_in_force
          and o.patient_token = w.patient_token and o.ndc = w.ndc
          and w.at >= o.starts_at - interval '{OVERRIDE}'
          and w.at <= coalesce(o.ends_at, 'infinity'))
"""

WASTE_NOT_WITNESSED = f"""
    {WINDOWS}
    {INSERT}
    select %(load)s, 'waste_not_witnessed:' || c.source_token, 'waste_not_witnessed',
           c.staff_token, c.patient_token, c.unit, c.ndc, c.at,
           case when c.witness_token is null then 'wasted without a witness'
                else 'witnessed by the same person' end
    from controlled c
    where c.action = 'waste'
      and (c.witness_token is null or c.witness_token = c.staff_token)
"""

RULES = {
    Rule.UNACCOUNTED: UNACCOUNTED,
    Rule.GIVEN_NOT_TAKEN: GIVEN_NOT_TAKEN,
    Rule.AFTER_DISCHARGE: AFTER_DISCHARGE,
    Rule.NO_ORDER: NO_ORDER,
    Rule.WASTE_NOT_WITNESSED: WASTE_NOT_WITNESSED,
}
