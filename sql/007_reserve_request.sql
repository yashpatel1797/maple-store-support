create function public.reserve_request(
    p_bucket text,
    p_window_start timestamptz,
    p_limit integer
)
returns boolean
language plpgsql
security invoker
set search_path = ''
as $$
begin
    if p_limit is null or p_limit < 1 then
        return false;
    end if;

    insert into public.request_counters as counter (
        bucket, window_start, request_count
    )
    values (p_bucket, p_window_start, 1)
    on conflict (bucket, window_start)
    do update
        set request_count = counter.request_count + 1
        where counter.request_count < p_limit;

    return found;
end;
$$;