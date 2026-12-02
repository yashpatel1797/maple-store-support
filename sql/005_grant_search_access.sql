revoke execute
on function public.match_policy_chunks(extensions.vector, integer)
from public, anon, authenticated;

grant execute
on function public.match_policy_chunks(extensions.vector, integer)
to service_role;