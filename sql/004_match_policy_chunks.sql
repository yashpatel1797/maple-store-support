create function public.match_policy_chunks(
    query_embedding extensions.vector(1536),
    match_count integer default 3
)

returns table (
    chunk_id text,
    title text,
    content text,
    similarity double precision
)

language sql
stable
security invoker
set search_path = ''
as $$
    select
        p.chunk_id,
        p.title,
        p.content,
        1 - (p.embedding operator(extensions.<=>) query_embedding)
    from public.policy_chunks as p
    order by p.embedding operator(extensions.<=>) query_embedding
    limit match_count;
$$;