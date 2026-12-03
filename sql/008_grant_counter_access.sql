revoke execute
on function public.reserve_request(text, timestamptz, integer)
from public, anon, authenticated;

grant execute
on function public.reserve_request(text, timestamptz, integer)
to service_role;