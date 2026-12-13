import os
os.environ['KIVY_NO_ARGS'] = '1'

import threading
import requests
import certifi

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label

API_URL = "https://pollinations.ai"


class ChatApp(App):
    def build(self):
        self.title = 'Мой ИИ-Бот'
        layout = BoxLayout(orientation='vertical', padding=15, spacing=10)

        self.scroll = ScrollView(size_hint=(1, 0.85))
        self.chat_history = Label(
            size_hint_y=None,
            text="Добро пожаловать!\nНапишите сообщение ниже.\n\n",
            halign='left',
            valign='top',
            font_size='16sp'
        )
        # Автоматический перенос строк по ширине экрана
        self.scroll.bind(width=self._update_text_width)
        self.chat_history.bind(texture_size=self.chat_history.setter('size'))
        
        self.scroll.add_widget(self.chat_history)
        layout.add_widget(self.scroll)

        input_layout = BoxLayout(size_hint=(1, 0.12), spacing=10)
        self.user_input = TextInput(
            hint_text='Введите сообщение...',
            multiline=False,
            font_size='16sp'
        )
        # Отправка по нажатию Enter на клавиатуре
        self.user_input.bind(on_text_validate=self.send_message)
        
        send_btn = Button(text='Отправить', size_hint=(0.3, 1), font_size='16sp')
        send_btn.bind(on_press=self.send_message)
        
        input_layout.add_widget(self.user_input)
        input_layout.add_widget(send_btn)
        layout.add_widget(input_layout)

        return layout

    def _update_text_width(self, instance, value):
        self.chat_history.text_size = (value - 20, None)

    def send_message(self, instance):
        user_text = self.user_input.text.strip()
        if not user_text:
            return

        self.chat_history.text += f"Вы: {user_text}\n"
        self.user_input.text = ''
        self.chat_history.text += "ИИ думает...\n"
        self.scroll.scroll_y = 0

        thread = threading.Thread(
            target=self.get_ai_response,
            args=(user_text,),
            daemon=True
        )
        thread.start()

    def get_ai_response(self, user_text):
        try:
            payload = {
                "model": "openai-fast",
                "messages": [{"role": "user", "content": user_text}]
            }
            response = requests.post(
                API_URL,
                json=payload,
                timeout=30,
                verify=certifi.where()
            )
            response.raise_for_status()
            data = response.json()
            answer = data["choices"][0]["message"]["content"]
            self.update_chat(f"ИИ: {answer}\n\n")
        except Exception as e:
            self.update_chat(f"Ошибка сети или сервера: {e}\n\n")

    def update_chat(self, text):
        def update(dt):
            # Убираем надпись "ИИ думает..." перед выводом ответа
            if self.chat_history.text.endswith("ИИ думает...\n"):
                self.chat_history.text = self.chat_history.text[:-len("ИИ думает...\n")]
            self.chat_history.text += text
            self.scroll.scroll_y = 0

        Clock.schedule_once(update, 0)


if __name__ == '__main__':
    ChatApp().run()
