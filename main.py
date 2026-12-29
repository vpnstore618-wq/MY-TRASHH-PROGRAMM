import os
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.utils import get_color_from_hex

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView

from Core.Core.Scanner import DiskScanner
from Services.AndroidStorage import AndroidStorage
from Services.SAFScanner import SAFScanner


BG = "#10141D"
CARD = "#1B2332"
BLUE = "#2878F0"
WHITE = "#FFFFFF"
MUTED = "#9AA8BC"


class DiskAnalyzer(App):

    def build(self):
        Window.clearcolor = get_color_from_hex(BG)

        self.scanner = None
        self.storage = AndroidStorage()
        self.scanning = False
        self.selected_uri = None

        root = BoxLayout(
            orientation="vertical",
            padding=12,
            spacing=10
        )

        title = Label(
            text="[b]DISKANALYZER PRO[/b]",
            markup=True,
            font_size="25sp",
            size_hint_y=None,
            height=55
        )
        root.add_widget(title)

        subtitle = Label(
            text="Профессиональный анализ хранилища",
            color=get_color_from_hex(MUTED),
            size_hint_y=None,
            height=28
        )
        root.add_widget(subtitle)

        self.path = TextInput(
            text="Папка не выбрана",
            hint_text="Выберите папку",
            multiline=False,
            readonly=True,
            size_hint_y=None,
            height=48
        )
        root.add_widget(self.path)

        self.choose_button = Button(
            text="ВЫБРАТЬ ПАПКУ",
            background_color=get_color_from_hex(BLUE),
            size_hint_y=None,
            height=50
        )

        self.choose_button.bind(
            on_press=self.choose_folder
        )

        root.add_widget(self.choose_button)

        self.start_button = Button(
            text="НАЧАТЬ СКАНИРОВАНИЕ",
            background_color=get_color_from_hex(BLUE),
            size_hint_y=None,
            height=55
        )

        self.start_button.bind(
            on_press=self.start_scan
        )

        root.add_widget(self.start_button)

        self.stop_button = Button(
            text="ОСТАНОВИТЬ",
            disabled=True,
            size_hint_y=None,
            height=45
        )

        self.stop_button.bind(
            on_press=self.stop_scan
        )

        root.add_widget(self.stop_button)

        self.progress = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=15
        )

        root.add_widget(self.progress)

        self.status = Label(
            text="Готов к анализу",
            color=get_color_from_hex(MUTED),
            size_hint_y=None,
            height=35
        )

        root.add_widget(self.status)

        cards = GridLayout(
            cols=2,
            spacing=8,
            size_hint_y=None,
            height=125
        )

        self.values = {}

        for name in (
            "Файлы",
            "Папки",
            "Объём",
            "Ошибки"
        ):

            card = BoxLayout(
                orientation="vertical",
                padding=8,
                spacing=4
            )

            card.add_widget(Label(
                text=name,
                color=get_color_from_hex(MUTED)
            ))

            value = Label(
                text="0",
                font_size="20sp",
                markup=True
            )

            card.add_widget(value)
            cards.add_widget(card)

            self.values[name] = value

        root.add_widget(cards)

        scroll = ScrollView()

        self.results = Label(
            text="Результаты появятся после сканирования",
            color=get_color_from_hex(WHITE),
            halign="left",
            valign="top",
            size_hint_y=None,
            size_hint_x=1
        )

        self.results.bind(
            width=lambda instance, width:
            setattr(instance, "text_size", (width, None))
        )

        self.results.bind(
            texture_size=lambda instance, size:
            setattr(instance, "height", size[1])
        )

        scroll.add_widget(self.results)
        root.add_widget(scroll)

        return root

    def choose_folder(self, instance):

        if self.scanning:
            return

        self.status.text = "Ожидание выбора папки..."

        self.storage.choose_folder(
            self.folder_selected
        )

    def folder_selected(self, uri):

        self.selected_uri = uri

        self.path.text = "Папка Android выбрана"

        self.status.text = "Папка готова к сканированию"

        self.results.text = (
            "Папка выбрана успешно.\n"
            "Нажмите «НАЧАТЬ СКАНИРОВАНИЕ»."
        )

    def start_scan(self, instance):

        if self.scanning:
            return

        if not self.selected_uri:
            self.status.text = "Сначала выберите папку"
            return

        self.scanner = SAFScanner()
        self.scanning = True

        self.start_button.disabled = True
        self.choose_button.disabled = True
        self.stop_button.disabled = False

        self.progress.value = 0

        self.status.text = "Сканирование запущено..."

        threading.Thread(
            target=self.scan_worker,
            daemon=True
        ).start()

    def scan_worker(self):

        try:

            result = self.scanner.scan(
                self.selected_uri,
                on_progress=self.progress_update
            )

            Clock.schedule_once(
                lambda dt: self.show_results(result)
            )

        except Exception as error:

            message = str(error)

            Clock.schedule_once(
                lambda dt: self.show_error(message)
            )

    def progress_update(self, files, folders, size):

        Clock.schedule_once(
            lambda dt: self.update_statistics(
                files,
                folders,
                size
            )
        )

    def update_statistics(self, files, folders, size):

        self.values["Файлы"].text = str(files)

        self.values["Папки"].text = str(folders)

        self.values["Объём"].text = self.format_size(size)

        self.status.text = (
            f"Сканирование... Файлов: {files}"
        )

    def show_results(self, result):

        self.scanning = False

        self.start_button.disabled = False
        self.choose_button.disabled = False
        self.stop_button.disabled = True

        self.progress.value = 100

        self.update_statistics(
            result["files"],
            result["folders"],
            result["total_size"]
        )

        self.values["Ошибки"].text = str(
            result["errors"]
        )

        self.status.text = (
            "Сканирование остановлено"
            if result["stopped"]
            else "Анализ завершён"
        )

        text = "[b]КРУПНЕЙШИЕ ФАЙЛЫ[/b]\n\n"

        for item in result["largest_files"][:20]:

            text += (
                f"{item['name']}\n"
                f"{self.format_size(item['size'])}\n\n"
            )

        text += "\n[b]КРУПНЕЙШИЕ ПАПКИ[/b]\n\n"

        for item in result["largest_folders"][:20]:

            text += (
                f"{item['name']}\n"
                f"{self.format_size(item['size'])}\n\n"
            )

        text += "\n[b]КАТЕГОРИИ ФАЙЛОВ[/b]\n\n"

        for category, size in sorted(
            result["categories"].items(),
            key=lambda item: item[1],
            reverse=True
        ):

            text += (
                f"{category}: "
                f"{self.format_size(size)}\n"
            )

        self.results.text = text

    def show_error(self, message):

        self.scanning = False

        self.start_button.disabled = False
        self.choose_button.disabled = False
        self.stop_button.disabled = True

        self.status.text = "Ошибка сканирования"

        self.results.text = message

    def stop_scan(self, instance):

        if self.scanner:
            self.scanner.stop()

        self.status.text = "Остановка сканирования..."

    @staticmethod
    def format_size(size):

        for unit in ("Б", "КБ", "МБ", "ГБ", "ТБ"):

            if size < 1024:
                return f"{size:.2f} {unit}"

            size /= 1024

        return f"{size:.2f} ПБ"


if __name__ == "__main__":
    DiskAnalyzer().run()
