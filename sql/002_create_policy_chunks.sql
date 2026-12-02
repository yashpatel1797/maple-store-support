create table public.policy_chunks (
    chunk_id text primary key,
    title text not null,
    content text not null,
    embedding extensions.vector(1536) not null
);

alter table public.policy_chunks enable row level security;