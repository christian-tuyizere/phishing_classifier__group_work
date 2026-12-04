import os
import requests
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.utils import escape_markup

Window.size = (400, 700)

# Points directly to your running local Flask API server backend
API_BASE_URL = "http://127.0.0.1:5001"

class PhishingApp(App):
    def build(self):
        self.title = "AI Phishing Email Detector"
        layout = BoxLayout(orientation='vertical', padding=15, spacing=10)
        
        # 1. UI Heading
        layout.add_widget(Label(text="Paste Suspicious Email Body Below:", size_hint_y=None, height=30))
        
        # 2. Text Box Input Window
        self.email_input = TextInput(multiline=True, hint_text="Type or paste email text here...", size_hint_y=0.4)
        layout.add_widget(self.email_input)
        
        # 3. Action Buttons
        btn_layout = BoxLayout(size_hint_y=None, height=50, spacing=10)
        scan_btn = Button(text="Scan Text", background_color=(0.1, 0.6, 0.8, 1))
        scan_btn.bind(on_press=self.scan_email)
        
        hist_btn = Button(text="View Scan History", background_color=(0.2, 0.2, 0.2, 1))
        hist_btn.bind(on_press=self.view_history)
        
        btn_layout.add_widget(scan_btn)
        btn_layout.add_widget(hist_btn)
        layout.add_widget(btn_layout)
        
        # 4. Status Output Screen area
        self.result_label = Label(text="System Status: Ready to scan", markup=True, size_hint_y=0.2)
        layout.add_widget(self.result_label)
        
        return layout

    def scan_email(self, instance):
        text = self.email_input.text.strip()
        if not text:
            self.result_label.text = "Error: Input text box cannot be empty."
            return
            
        self.result_label.text = "Analyzing payload over network link..."
        
        try:
            # Sending data to your Flask API server
            response = requests.post(f"{API_BASE_URL}/predict", json={"text": text}, timeout=5)
            if response.status_code == 200:
                res_data = response.json()
                pred = res_data["prediction"]
                conf = res_data["confidence"]
                
                # Highlight in Red if phishing, green if normal
                color = "ff3333" if pred == "Phishing" else "33ff33"
                self.result_label.text = f"Result: [color={color}]{pred.upper()}[/color] ({conf} Confidence)"
            else:
                self.result_label.text = f"Server Error Code: {response.status_code}"
        except Exception:
            self.result_label.text = "Connection Failed: Is your Flask Server running?"

    def view_history(self, instance):
        try:
            response = requests.get(f"{API_BASE_URL}/history", timeout=5)
            if response.status_code == 200:
                logs = response.json()
                if not logs:
                    self.result_label.text = "No scanning logs found in database."
                    return
                
                history_text = "=== PAST LOG RUNS ===\n"
                for entry in logs[:5]: # Show latest 5 scans
                    history_text += f"[{entry['prediction']}] {escape_markup(entry['text'][:30])}... ({entry['confidence']})\n"
                self.result_label.text = history_text
        except Exception:
            self.result_label.text = "History Error: Cannot connect to server database."

if __name__ == "__main__":
    PhishingApp().run()
