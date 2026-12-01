-- Patients and staff are tokens. Names never reach the database.
create table loads (
  id          bigserial primary key,
  started_at  timestamptz not null default now(),
  finished_at timestamptz,
  newest_at   timestamptz
);

create table feed_status (
  load_id   bigint not null references loads on delete cascade,
  feed      text not null,
  rows      int not null,
  rejected  int not null,
  newest_at timestamptz,
  primary key (load_id, feed)
);

create table drugs (
  load_id       bigint not null references loads on delete cascade,
  ndc           text not null,
  name          text not null,
  is_controlled boolean not null,
  primary key (load_id, ndc)
);

create table staff (
  load_id     bigint not null references loads on delete cascade,
  staff_token text not null,
  primary key (load_id, staff_token)
);

create table patients (
  load_id       bigint not null references loads on delete cascade,
  patient_token text not null,
  ssn_token     text,
  person_token  text not null,
  swapped_token text not null,
  birth_date_is_possible boolean not null,
  ssn_is_valid  boolean,
  primary key (load_id, patient_token)
);

create table encounters (
  load_id       bigint not null references loads on delete cascade,
  source_token  text not null,
  patient_token text not null,
  unit          text not null,
  admitted_at   timestamptz not null,
  discharged_at timestamptz,
  primary key (load_id, source_token)
);
create index on encounters (load_id, patient_token);

create table orders (
  load_id       bigint not null references loads on delete cascade,
  source_token  text not null,
  patient_token text not null,
  ndc           text not null,
  dose_mg       numeric not null,
  starts_at     timestamptz not null,
  ends_at       timestamptz,
  status        text not null,
  intent        text not null,
  is_in_force   boolean not null,
  primary key (load_id, source_token)
);
create index on orders (load_id, patient_token, ndc);

create table administrations (
  load_id       bigint not null references loads on delete cascade,
  source_token  text not null,
  patient_token text not null,
  staff_token   text not null,
  ndc           text not null,
  amount_mg     numeric,
  at            timestamptz not null,
  status        text not null,
  is_given      boolean not null,
  primary key (load_id, source_token)
);
create index on administrations (load_id, patient_token, ndc, at);

create table cabinet_events (
  load_id       bigint not null references loads on delete cascade,
  source_token  text not null,
  patient_token text not null,
  staff_token   text not null,
  unit          text not null,
  ndc           text not null,
  action        text not null check (action in ('remove', 'return', 'waste', 'cancel')),
  amount_mg     numeric not null,
  at            timestamptz not null,
  witness_token text,
  primary key (load_id, source_token)
);
create index on cabinet_events (load_id, patient_token, ndc, at);
