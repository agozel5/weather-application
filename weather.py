import sys
import requests
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel,
    QPushButton, QComboBox, QLineEdit, QHBoxLayout,
    QFrame, QSizePolicy
)
from PyQt6.QtGui import QPixmap, QFont, QCursor
from PyQt6.QtCore import Qt, QTimer


# Kullanıcının bulunduğu şehir bilgisini IP adresinden almaya çalışır
def get_location_city():
    try:
        response = requests.get("https://ipinfo.io/json")
        data = response.json()
        return data.get("city", "")
    except:
        return ""


# OpenWeatherMap API kullanarak girilen şehir için hava durumu verilerini alır
def get_weather(city_name, api_key):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={api_key}&units=metric&lang=tr"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        return {
            "city": data.get("name", city_name),
            "description": data["weather"][0]["description"],
            "temp": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "wind": data["wind"]["speed"],
            "icon": data["weather"][0]["icon"]
        }
    else:
        return None


# Ana uygulama sınıfı
class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hava Durumu Uygulaması")
        self.setMinimumSize(480, 450)
        self.api_key = "fb21b74b9379e9008c8d31cd02471677"  # OpenWeatherMap API anahtarı

        # Popüler şehirler listesi
        self.popular_cities = [
            "Paris", "London", "New York", "Tokyo",
            "Istanbul", "Berlin", "Moscow", "Rome", "Dubai", "Bangkok"
        ]

        self.setup_ui()           # Arayüzü oluştur
        self.apply_dark_theme()   # Karanlık tema uygula

    # Arayüz bileşenlerini oluşturur
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)  # marges un peu plus grandes
        main_layout.setSpacing(20)  # espacement plus grand

        # Titre
        self.title = QLabel("Bir şehir seçin veya manuel girin:")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setFont(QFont("Arial", 18, QFont.Weight.Bold))  # un peu plus grand
        main_layout.addWidget(self.title)

        # Layout pour la sélection de ville
        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)

        self.combo_box = QComboBox()
        self.combo_box.addItem("Popüler Şehirler")
        self.combo_box.addItems(self.popular_cities)
        self.combo_box.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.combo_box.setFixedWidth(200)
        self.combo_box.currentIndexChanged.connect(self.on_combo_change)
        input_layout.addWidget(self.combo_box)

        self.manual_input = QLineEdit()
        self.manual_input.setPlaceholderText("Veya şehir adını buraya yazın...")
        self.manual_input.textChanged.connect(self.on_manual_text_changed)
        input_layout.addWidget(self.manual_input)

        main_layout.addLayout(input_layout)

        # Boutons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        self.search_button = QPushButton("Hava Durumunu Göster")
        self.search_button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.search_button.clicked.connect(self.show_weather)
        self.search_button.setEnabled(False)
        button_layout.addWidget(self.search_button)

        self.location_button = QPushButton("Konumumu Kullan")
        self.location_button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.location_button.clicked.connect(self.use_location)
        button_layout.addWidget(self.location_button)
        main_layout.addLayout(button_layout)

        # Ligne séparatrice
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("color: #444444;")
        main_layout.addWidget(line)

        # Icône météo directement (plus de cadre)
        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.icon_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # Résultat texte
        self.result_label = QLabel("")
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label.setWordWrap(True)
        self.result_label.setFont(QFont("Arial", 13))
        self.result_label.setStyleSheet(
            "background-color: rgba(255, 255, 255, 0.1);"
            "border-radius: 8px;"
            "padding: 15px;"
        )
        main_layout.addWidget(self.result_label)

        self.setLayout(main_layout)
        self.setMinimumSize(520, 500)  # un peu plus grand que avant

    # ComboBox'ta seçim değişince çağrılır
    def on_combo_change(self, index):
        if index > 0:
            self.manual_input.clear()
            self.search_button.setEnabled(True)
        else:
            if not self.manual_input.text().strip():
                self.search_button.setEnabled(False)

    # Manuel giriş değiştiğinde çağrılır
    def on_manual_text_changed(self, text):
        if text.strip():
            self.combo_box.setCurrentIndex(0)
            self.search_button.setEnabled(True)
        else:
            if self.combo_box.currentIndex() == 0:
                self.search_button.setEnabled(False)

    # Hava durumu verilerini gösterir
    def show_weather(self, city=None):
        self.result_label.setText("Yükleniyor...")
        QApplication.processEvents()  # Arayüzü güncelle

        # Şehir ismini al
        city = city or self.manual_input.text().strip() or \
            (self.combo_box.currentText() if self.combo_box.currentIndex() > 0 else None)

        if not city:
            self.icon_label.clear()
            self.result_label.setText("Lütfen bir şehir seçin veya girin.")
            return

        data = get_weather(city, self.api_key)

        if data:
            # Hava durumu simgesini al ve göster
            icon_url = f"http://openweathermap.org/img/wn/{data['icon']}@4x.png"
            pixmap = QPixmap()
            pixmap.loadFromData(requests.get(icon_url).content)
            self.icon_label.setPixmap(pixmap)

            # Hava durumu bilgilerini metin olarak göster
            self.result_label.setText(
                f"<b>{data['city']}</b> için hava durumu: {data['description'].capitalize()}<br><br>"
                f"🌡️ <b>Sıcaklık:</b> {data['temp']}°C (Hissedilen: {data['feels_like']}°C)<br>"
                f"💧 <b>Nem:</b> {data['humidity']}%<br>"
                f"🌬️ <b>Rüzgar:</b> {data['wind']} km/h<br>"
                f"🔽 <b>Basınç:</b> {data['pressure']} hPa"
            )
        else:
            self.icon_label.clear()
            self.result_label.setText("❌ Hava durumu alınamadı. Şehri kontrol edin.")

    # Kullanıcının konumunu kullanarak hava durumu göster
    def use_location(self):
        city = get_location_city()
        if city:
            self.manual_input.clear()
            self.combo_box.setCurrentIndex(0)
            self.show_weather(city)
        else:
            self.icon_label.clear()
            self.result_label.setText("Konum alınamadı. Lütfen manuel giriş yapın.")

    # Uygulamaya koyu tema uygular
    def apply_dark_theme(self):
        dark_style = """
        QWidget {
            background-color: #121212;
            color: #ffffff;
            font-family: Arial;
        }
        QLineEdit, QComboBox {
            background-color: #1e1e1e;
            border: 1px solid #444444;
            border-radius: 6px;
            padding: 8px;
            font-size: 14px;
            color: #ddd;
        }
        QPushButton {
            background-color: #333333;
            border: none;
            border-radius: 8px;
            padding: 10px;
            font-size: 15px;
            font-weight: bold;
            color: #eee;
            transition: background-color 0.3s;
        }
        QPushButton:hover:enabled {
            background-color: #555555;
        }
        QPushButton:disabled {
            background-color: #222222;
            color: #666666;
            cursor: default;
        }
        QLabel {
            padding: 6px;
        }
        """
        self.setStyleSheet(dark_style)  # Yukarıdaki stil kurallarını uyguluyoruz


# Uygulama başlangıç noktası
if __name__ == "__main__":
    app = QApplication(sys.argv)  # Qt uygulamasını başlat
    window = WeatherApp()         # Pencereyi oluştur
    window.show()                 # Pencereyi göster
    sys.exit(app.exec())          # Uygulama kapanana kadar döngüde kal

