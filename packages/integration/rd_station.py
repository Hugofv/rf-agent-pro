from supabase import Client, create_client

from packages.config import settings


class RDStationClient:
    def __init__(self):
        self.supabase: Client = create_client(supabase_url=settings.supabase_url, supabase_key=settings.supabase_key)

