import json

import flet as ft
from flet_phonebook import Phonebook
from flet_stt import FletStt

from contacts import find

GREEN = "#0B6B3A"


async def main(page: ft.Page):
    page.title = "Mum's Contacts"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#FFFFFF"
    page.padding = 20

    stt = FletStt()  # a service: do not add it to the page
    phonebook = Phonebook()
    launcher = ft.UrlLauncher()

    listening = False

    status = ft.Text(size=28, color="#000000", text_align=ft.TextAlign.CENTER)
    results = ft.Column(spacing=16, scroll=ft.ScrollMode.AUTO, expand=True,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def card(person):
        def call_button(number):
            async def call(e):
                await launcher.launch_url("tel:" + number.replace(" ", ""))

            return ft.Button(
                content=ft.Text(f"Call {number}", size=24),
                icon=ft.Icons.CALL, height=72,
                bgcolor=GREEN, color="#FFFFFF", on_click=call)

        return ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Text(person["name"], size=40, weight=ft.FontWeight.BOLD,
                        color="#000000"),
                *[call_button(n) for n in person["phones"]],
                ft.Divider(),
            ])

    async def listen(e=None):
        nonlocal listening
        if listening:
            return
        listening = True
        results.controls.clear()
        status.value = "Getting contacts"
        page.update()
        try:
            data = await phonebook.get_contacts()  # fresh every time
            if data is None:
                status.value = "Allow contacts in phone Settings, then try again."
                return
            contacts = json.loads(data)
            status.value = "Say the name"
            mic.bgcolor = "#B3261E"
            page.update()
            said = await stt.recognize_once(timeout=15)
            matches = find(said, contacts)
            results.controls = [card(p) for p in matches]
            status.value = (f"You said: {said}" if matches
                            else f"No one called {said}. Try again.")
        except Exception as error:
            print("Error:", repr(error))
            status.value = "Something went wrong. Press Speak and try again."
        finally:
            listening = False
            mic.bgcolor = GREEN
            page.update()

    mic = ft.Button(
        content=ft.Text("Speak", size=34), icon=ft.Icons.MIC, height=130,
        bgcolor=GREEN, color="#FFFFFF", on_click=listen)

    page.add(ft.SafeArea(expand=True, content=ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            status,
            results,
            mic,
        ])))

    await listen()  # start listening as soon as the app opens


ft.run(main)
