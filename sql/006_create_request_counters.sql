create table public.request_counters (
    bucket text not null,
    window_start timestamptz not null,
    request_count integer not null default 0,
    primary key (bucket, window_start),
    check(request_count >= 0)
);

alter table public.request_counters enable row level security;

grant select, insert, update
on table public.request_counters
to service_role;