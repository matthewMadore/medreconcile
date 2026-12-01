create table flags (
  id            bigserial primary key,
  load_id       bigint not null references loads on delete cascade,
  key           text not null,
  rule          text not null,
  staff_token   text,
  patient_token text,
  unit          text,
  ndc           text,
  at            timestamptz,
  detail        text not null,
  unique (load_id, key)
);

create table issues (
  id           bigserial primary key,
  load_id      bigint not null references loads on delete cascade,
  kind         text not null,
  feed         text not null,
  record_token text not null,
  detail       text not null
);
create index on issues (load_id, kind);
