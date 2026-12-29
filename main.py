from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivy.clock import Clock
import os
import threading

class DiskAnalyzer(App):

    def build(self):
        Window.clearcolor = get_color_from_hex("#10141D")

        root = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=12
        )

        title = Label(
            text="[b]DiskAnalyzer Pro[/b]",
            markup=True,
            font_size="26sp",
            size_hint_y=None,
            height=60
        )

        root.add_widget(title)

        self.path = TextInput(
            text="/storage/emulated/0",
            hint_text="Путь к папке",
            size_hint_y=None,
            height=50,
            multiline=False
        )

        root.add_widget(self.path)

        button = Button(
            text="НАЧАТЬ СКАНИРОВАНИЕ",
            size_hint_y=None,
            height=55,
            background_color=get_color_from_hex("#2878F0")
        )

        button.bind(on_press=self.start_scan)
        root.add_widget(button)

        self.progress = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=15
        )

        root.add_widget(self.progress)

        self.status = Label(
            text="Готов к работе",
            size_hint_y=None,
            height=40
        )

        root.add_widget(self.status)

        self.results = Label(
            text="Здесь появятся результаты анализа",
            valign="top",
            halign="left"
        )

        root.add_widget(self.results)

        return root

    def start_scan(self, instance):
        threading.Thread(
            target=self.scan,
            daemon=True
        ).start()

    def scan(self):
        path = self.path.text

        if not os.path.isdir(path):
            Clock.schedule_once(
                lambda dt: setattr(
                    self.status,
                    "text",
                    "Папка недоступна"
                )
            )
            return

        total = 0
        files = 0
        folders = 0

        for current, dirs, filenames in os.walk(path):
            folders += len(dirs)

            for filename in filenames:
                try:
                    full = os.path.join(current, filename)
                    total += os.path.getsize(full)
                    files += 1
                except (OSError, PermissionError):
                    continue

        size = self.format_size(total)

        Clock.schedule_once(
            lambda dt: setattr(
                self.status,
                "text",
                "Сканирование завершено"
            )
        )

        Clock.schedule_once(
            lambda dt: setattr(
                self.results,
                "text",
                f"Файлов: {files}\n"
                f"Папок: {folders}\n"
                f"Общий размер: {size}"
            )
        )

    @staticmethod
    def format_size(size):
        for unit in ["Б", "КБ", "МБ", "ГБ", "ТБ"]:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024

        return f"{size:.2f} ПБ"


if __name__ == "__main__":
    DiskAnalyzer().run()
