import os
os.environ['KIVY_NO_ARGS'] = '1'
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from openai import OpenAI
import threading

API_KEY = "sk-dummy-key"
client = OpenAI(api_key=API_KEY, base_url="https://text.pollinations.ai/openai")

class ChatApp(App):
    def build(self):
        self.title = 'Мой ИИ-Бот'
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        self.scroll = ScrollView(size_hint=(1, 0.8))
        self.chat_history = Label(size_hint_y=None, text="Добро пожаловать!\nНапишите сообщение ниже.\n\n", halign='left', valign='top', text_size=(self.width, None))
        self.chat_history.bind(texture_size=self.chat_history.setter('size'))
        self.scroll.add_widget(self.chat_history)
        layout.add_widget(self.scroll)
        
        input_layout = BoxLayout(size_hint=(1, 0.1), spacing=10)
        self.user_input = TextInput(hint_text='Введите сообщение...', multiline=False)
        send_btn = Button(text='Отправить', size_hint=(0.3, 1))
        send_btn.bind(on_press=self.send_message)
        input_layout.add_widget(self.user_input)
        input_layout.add_widget(send_btn)
        layout.add_widget(input_layout)
        
        return layout

    def send_message(self, instance):
        user_text = self.user_input.text.strip()
        if not user_text: return
        
        self.chat_history.text += f"Вы: {user_text}\n"
        self.user_input.text = ''
        self.chat_history.text += "ИИ думает...\n"
        threading.Thread(target=self.get_ai_response, args=(user_text,)).start()

    def get_ai_response(self, user_text):
        try:
            response = client.chat.completions.create(
                model="openai-fast",
                messages=[{"role": "user", "content": user_text}]
            )
            answer = response.choices[0].message.content
            self.update_chat(f"ИИ: {answer}\n\n")
        except Exception as e:
            self.update_chat(f"Ошибка: {e}\n\n")

    def update_chat(self, text):
        def update(dt):
            self.chat_history.text += text
            self.scroll.scroll_y = 0
        from kivy.clock import Clock
        Clock.schedule_once(update, 0)

if __name__ == '__main__':
    ChatApp().run()
