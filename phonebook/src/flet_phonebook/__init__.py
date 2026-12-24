import flet as ft


@ft.control("flet_phonebook")
class Phonebook(ft.Service):
    async def get_contacts(self):
        """JSON list of the phone's contacts, or None if access was refused."""
        return await self._invoke_method("get_contacts", timeout=120)
