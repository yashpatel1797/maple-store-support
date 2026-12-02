-- Enable support for storing and comparing embeddings.
create extension if not exists vector
with schema extensions;