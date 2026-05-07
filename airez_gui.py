# airez_gui.py
import sys
import re
import random
from datetime import datetime, timedelta
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget, QTableWidgetItem, QFrame,
    QStackedWidget, QHeaderView, QLineEdit, QComboBox, QSpinBox,
    QMessageBox, QGridLayout, QCheckBox, QGraphicsDropShadowEffect,
    QTabWidget, QCalendarWidget, QTimeEdit, QGraphicsOpacityEffect,
    QProgressBar
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QPoint, QEasingCurve, QDate
from PyQt5.QtGui import QFont, QColor, QCursor

# Arka plan mantığını barındıran dosyadan sistemi içeri aktarıyoruz
from airez_sistemi import AirezSistem

# ==========================================
# PREMIUM TEMA MOTORU
# Uygulamanın renk paletlerini burada tutuyoruz.
# ==========================================
THEMES = {
    "DARK": {
        "bg": "#121212", "card": "#1E1E1E", "border": "#333333",
        "text": "#E0E0E0", "text_dim": "#888888", "accent": "#00D2FF", 
        "danger": "#E74C3C", "gold": "#F2C94C", "btn_hover": "#2A2A2A",
        "accent_grad": "#0057FF"
    },
    "LIGHT": {
        "bg": "#F4F7F6", "card": "#FFFFFF", "border": "#DCE1E3",
        "text": "#2C3E50", "text_dim": "#7F8C8D", "accent": "#0056b3", 
        "danger": "#E74C3C", "gold": "#D4AF37", "btn_hover": "#E9ECEF",
        "accent_grad": "#003A8C"
    },
    "LUXURY GOLD": {
        "bg": "#0F0F0F", "card": "#1A1A1A", "border": "#2C2512",
        "text": "#F5E6BE", "text_dim": "#8A6D3B", "accent": "#D4AF37", 
        "danger": "#C0392B", "gold": "#FFD700", "btn_hover": "#261F0D",
        "accent_grad": "#8A6D3B"
    },
    "NEON PURPLE": {
        "bg": "#0B051D", "card": "#150C30", "border": "#2D1B5E",
        "text": "#E0BFFF", "text_dim": "#7A0BC0", "accent": "#BC13FE", 
        "danger": "#FF007F", "gold": "#F2C94C", "btn_hover": "#1F1147",
        "accent_grad": "#7A0BC0"
    }
}

# Temaya göre QSS (CSS benzeri) stil kodlarını döndüren fonksiyon
def get_style(C):
    return f"""
        QMainWindow, QWidget {{ background-color: {C['bg']}; font-family: 'Segoe UI', 'Roboto', sans-serif; }}
        QLabel {{ color: {C['text']}; background: transparent; }}
        
        QLineEdit, QSpinBox, QComboBox, QTimeEdit {{
            background-color: {C['bg']}; color: {C['text']}; 
            border: 2px solid {C['border']}; border-radius: 8px; padding: 10px 15px; font-size: 14px;
        }}
        QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QTimeEdit:focus {{ border: 2px solid {C['accent']}; }}
        
        QComboBox QAbstractItemView {{
            background-color: {C['card']}; color: {C['text']}; selection-background-color: {C['accent']}; selection-color: {C['bg']};
        }}
        
        QTableWidget {{
            background-color: {C['card']}; color: {C['text']}; border: none; border-radius: 10px;
            gridline-color: {C['border']}; selection-background-color: {C['border']}; font-size: 14px;
        }}
        QHeaderView::section {{ background-color: {C['border']}; color: {C['text']}; font-weight: bold; padding: 15px; border:none; }}
        
        QTabWidget::pane {{ border: 1px solid {C['border']}; border-radius: 8px; }}
        QTabBar::tab {{ background: {C['card']}; color: {C['text']}; padding: 12px 25px; border: 1px solid {C['border']}; font-size:14px; border-top-left-radius: 8px; border-top-right-radius: 8px; }}
        QTabBar::tab:selected {{ background: {C['accent']}; color: #121212; font-weight: bold; border:none; }}
        
        QProgressBar {{ border: 2px solid {C['border']}; border-radius: 8px; text-align: center; color: white; font-weight: bold; background: {C['bg']}; }}
        QProgressBar::chunk {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {C['accent_grad']}, stop:1 {C['accent']}); border-radius: 5px; }}

        QPushButton {{
            background-color: {C['card']}; color: {C['text']}; border: 1px solid {C['border']}; border-radius: 8px; padding: 10px 20px; font-weight: bold; font-size: 14px;
        }}
        QPushButton:hover {{ background-color: {C['btn_hover']}; border: 1px solid {C['accent']}; color: #FFFFFF; }}
        QPushButton:pressed {{ background-color: {C['accent']}; color: #121212; }}

        QPushButton#VurguluButon {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {C['accent_grad']}, stop:1 {C['accent']});
            color: #FFFFFF; border: none; border-radius: 8px; padding: 12px 24px; font-weight: 900; letter-spacing: 1px; font-size: 15px;
        }}
        QPushButton#VurguluButon:hover {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {C['accent']}, stop:1 {C['accent_grad']}); }}
        QPushButton#VurguluButon:pressed {{ background: {C['accent_grad']}; }}

        QPushButton#TehlikeButon {{ background-color: {C['danger']}; color: white; border: none; }}
        QPushButton#TehlikeButon:hover {{ background-color: #FF6B6B; }}
        QPushButton#TehlikeButon:pressed {{ background-color: #8B0000; }}
        
        QPushButton#AltinButon {{ background-color: {C['gold']}; color: #121212; border: none; }}
        QPushButton#AltinButon:hover {{ background-color: #FFD700; }}
        QPushButton#AltinButon:pressed {{ background-color: {C['accent']}; }}
    """

# Widget'lara yumuşak gölge ekleyen yardımcı fonksiyon
def soft_shadow(widget, blur=20, op=80, color=QColor(0, 210, 255)):
    fx = QGraphicsDropShadowEffect(widget)
    fx.setBlurRadius(blur)
    fx.setColor(QColor(color.red(), color.green(), color.blue(), op))
    fx.setOffset(0, 4)
    widget.setGraphicsEffect(fx)
    return fx

# Dashboard'da görünen istatistik kartları
class StatCard(QFrame):
    def __init__(self, baslik, deger, ikon, app):
        super().__init__()
        self.app = app
        self.setFixedSize(220, 110)
        self.setStyleSheet(f"background: {app.C['card']}; border-radius: 12px; border: 1px solid {app.C['border']};")
        self.golge = soft_shadow(self, blur=15, op=50, color=QColor(0, 0, 0))
        
        lay = QVBoxLayout(self)
        self.lbl_baslik = QLabel(baslik)
        self.lbl_baslik.setStyleSheet(f"color: {app.C['text_dim']}; font-size: 12px; font-weight: bold; border:none;")
        
        alt_lay = QHBoxLayout()
        self.lbl_deger = QLabel(deger)
        self.lbl_deger.setStyleSheet(f"color: {app.C['text']}; font-size: 26px; font-weight: 900; border:none;")
        self.lbl_ikon = QLabel(ikon)
        self.lbl_ikon.setStyleSheet(f"font-size: 28px; border:none;")
        
        alt_lay.addWidget(self.lbl_deger); alt_lay.addStretch(); alt_lay.addWidget(self.lbl_ikon)
        lay.addWidget(self.lbl_baslik); lay.addLayout(alt_lay)

    def guncelle(self, yeni_deger):
        self.lbl_deger.setText(yeni_deger)
        
    def tema_guncelle(self):
        self.setStyleSheet(f"background: {self.app.C['card']}; border-radius: 12px; border: 1px solid {self.app.C['border']};")
        self.lbl_baslik.setStyleSheet(f"color: {self.app.C['text_dim']}; font-size: 12px; font-weight: bold; border:none;")
        self.lbl_deger.setStyleSheet(f"color: {self.app.C['text']}; font-size: 26px; font-weight: 900; border:none;")

# Animasyonlu ve gölgeli özel buton sınıfı
class AnimasyonluButon(QPushButton):
    def __init__(self, metin, eylem_turu="standart"):
        super().__init__(metin)
        self.setCursor(Qt.PointingHandCursor)
        
        # Buton tipine göre ID atayarak QSS stillerini uyguluyoruz
        if eylem_turu == "vurgulu": self.setObjectName("VurguluButon")
        elif eylem_turu == "tehlike": self.setObjectName("TehlikeButon")
        elif eylem_turu == "altin": self.setObjectName("AltinButon")

        g_renk = QColor(0, 210, 255) if eylem_turu == "vurgulu" else QColor(0,0,0)
        self.golge = soft_shadow(self, blur=15, op=100, color=g_renk)

    # Butona basıldığında fiziksel çökme efekti
    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self.golge.setOffset(0, 0)
        self.golge.setBlurRadius(5)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        self.golge.setOffset(0, 4)
        self.golge.setBlurRadius(15)

# Ana Hub menüsündeki devasa menü butonları
class HubButon(QFrame):
    def __init__(self, ikon, txt, alt_txt, islem, app):
        super().__init__()
        self.islem = islem
        self.app = app
        self.setFixedHeight(130) 
        self.setCursor(Qt.PointingHandCursor)
        
        lay = QVBoxLayout(self)
        lay.setContentsMargins(25, 20, 25, 20)
        
        self.l1 = QLabel(f"<span style='font-size:32px;'>{ikon}</span>")
        self.l2 = QLabel(txt)
        self.l3 = QLabel(alt_txt)
        
        # Yazıların mouse eventlerini engelliyoruz ki Frame tıklansın
        for l in [self.l1, self.l2, self.l3]:
            l.setAttribute(Qt.WA_TransparentForMouseEvents)
            lay.addWidget(l)
            
        self.guncelle_stil(False)
        self.golge = soft_shadow(self, blur=20, op=60, color=QColor(0,0,0))
        
    def guncelle_stil(self, hover=False, pressed=False):
        C = self.app.C
        if pressed:
            self.setStyleSheet(f"QFrame {{ background: {C['accent']}; border: 2px solid {C['text']}; border-radius: 12px; }}")
        elif hover:
            self.setStyleSheet(f"QFrame {{ background: {C['btn_hover']}; border: 2px solid {C['accent']}; border-radius: 12px; }}")
        else:
            self.setStyleSheet(f"QFrame {{ background: {C['card']}; border: 2px solid {C['border']}; border-radius: 12px; }}")
            
        renk = C['bg'] if pressed else C['text']
        self.l2.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {renk}; border: none; background: transparent;")
        self.l3.setStyleSheet(f"color: {C['text_dim']}; font-size: 13px; border: none; background: transparent;")

    def enterEvent(self, e):
        self.guncelle_stil(hover=True)
        super().enterEvent(e)
        
    def leaveEvent(self, e):
        self.guncelle_stil(hover=False)
        super().leaveEvent(e)
        
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.guncelle_stil(pressed=True)
            self.golge.setOffset(0,0)
            self.islem()
            
    def mouseReleaseEvent(self, e):
        self.guncelle_stil(hover=True)
        self.golge.setOffset(0,4)

# ==========================================
# ANA UYGULAMA SINIFI
# Tüm ekran yönetimi ve etkileşim burada döner.
# ==========================================
class AirezApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # Backend sistemini ayağa kaldırıyoruz
        self.sistem = AirezSistem()
        self.current_theme = "DARK"
        self.C = THEMES[self.current_theme]
        
        self.setWindowTitle("Airez Global Enterprise - Premium Edition")
        self.resize(1350, 850)
        self.setStyleSheet(get_style(self.C))
        
        # Ekranlar arası geçiş için StackedWidget kullanıyoruz
        self.ana_stack = QStackedWidget()
        self.setCentralWidget(self.ana_stack)
        
        # Giriş Ekranı kurulumu
        self.s_login = QWidget()
        self.kur_login()
        self.ana_stack.addWidget(self.s_login)
        
        # Ana Uygulama Paneli kurulumu
        self.s_app = QWidget()
        self.kur_app()
        self.ana_stack.addWidget(self.s_app)

    # ---------------- LOGIN EKRANI ----------------
    # Kullanıcı yetki kontrolü ve görsel efektlerin olduğu ekran.
    def kur_login(self):
        lay = QVBoxLayout(self.s_login)
        lay.setAlignment(Qt.AlignCenter)
        
        kutu = QFrame()
        kutu.setFixedSize(450, 480)
        kutu.setStyleSheet(f"background-color: {self.C['card']}; border-radius: 20px; border: 1px solid {self.C['border']};")
        soft_shadow(kutu, blur=40, op=150, color=QColor(0, 210, 255)) 
        
        flay = QVBoxLayout(kutu)
        flay.setContentsMargins(40,40,40,40)
        
        logo = QLabel("AIREZ OS")
        logo.setStyleSheet(f"color: {self.C['accent']}; font-size: 38px; font-weight: 900; letter-spacing: 5px; text-align: center;")
        logo.setAlignment(Qt.AlignCenter)
        
        alt_logo = QLabel("Global Enterprise Portal")
        alt_logo.setStyleSheet(f"color: {self.C['text_dim']}; font-size: 14px; text-align: center;")
        alt_logo.setAlignment(Qt.AlignCenter)
        
        self.in_kullanici = QLineEdit()
        self.in_kullanici.setPlaceholderText("Yetkili ID (admin / calisan)")
        
        self.in_sifre = QLineEdit()
        self.in_sifre.setPlaceholderText("Şifre (1234 / 0000)")
        self.in_sifre.setEchoMode(QLineEdit.Password)
        
        self.prog_bar = QProgressBar()
        self.prog_bar.setRange(0, 100)
        self.prog_bar.setValue(0)
        self.prog_bar.setTextVisible(False)
        self.prog_bar.setFixedHeight(20)
        self.prog_bar.hide()
        
        self.btn_giris = AnimasyonluButon("SİSTEME GİRİŞ YAP", "vurgulu")
        self.btn_giris.clicked.connect(self.giris_animasyon_baslat)
        
        flay.addWidget(logo)
        flay.addWidget(alt_logo)
        flay.addSpacing(40)
        flay.addWidget(self.in_kullanici)
        flay.addWidget(self.in_sifre)
        flay.addSpacing(20)
        flay.addWidget(self.prog_bar)
        flay.addWidget(self.btn_giris)
        
        lay.addWidget(kutu)

    # Giriş yaparken bar dolma animasyonu başlatır
    def giris_animasyon_baslat(self):
        self.btn_giris.hide()
        self.prog_bar.show()
        self.prog_deger = 0
        self.prog_timer = QTimer()
        self.prog_timer.timeout.connect(self._ilerle)
        self.prog_timer.start(15) 

    def _ilerle(self):
        self.prog_deger += 2
        self.prog_bar.setValue(self.prog_deger)
        if self.prog_deger >= 100:
            self.prog_timer.stop()
            self._giris_kontrol()

    # Kullanıcı adı ve şifreyi backend'e sorar
    def _giris_kontrol(self):
        k = self.in_kullanici.text()
        s = self.in_sifre.text()
        
        if self.sistem.yetki_kontrol(k, s):
            self.lbl_yetki.setText(f"Yetki: {self.sistem.aktif_kullanici}")
            self.in_sifre.clear()
            self.prog_bar.hide()
            self.btn_giris.show()
            
            # Çalışan yetkisi varsa Finans ekranını gizliyoruz
            if self.sistem.aktif_kullanici == "Çalışan":
                self.btn_finans.hide()
            else:
                self.btn_finans.show()
                
            self.ana_stack.setCurrentWidget(self.s_app)
            self.sayfa_degis(0) 
        else:
            self.prog_bar.hide()
            self.btn_giris.show()
            QMessageBox.critical(self, "Erişim Reddedildi", "Hatalı kullanıcı adı veya şifre!")

    # ---------------- ANA UYGULAMA (APP) ----------------
    # Giriş yapıldıktan sonraki ana çerçeve.
    def kur_app(self):
        lay = QVBoxLayout(self.s_app)
        lay.setContentsMargins(0,0,0,0)
        lay.setSpacing(0)
        
        # Üst bar (TopBar)
        top = QFrame()
        top.setFixedHeight(80)
        top.setStyleSheet(f"background: {self.C['card']}; border-bottom: 1px solid {self.C['border']};")
        soft_shadow(top, blur=15, op=50, color=QColor(0,0,0))
        
        t_lay = QHBoxLayout(top)
        t_lay.setContentsMargins(30,0,30,0)
        
        logo = QLabel("AIREZ OS")
        logo.setStyleSheet(f"color: {self.C['accent']}; font-size: 28px; font-weight: 900; letter-spacing: 2px;")
        
        self.lbl_yetki = QLabel("Yetki: ")
        self.lbl_yetki.setStyleSheet(f"color: {self.C['gold']}; font-weight: bold; font-size: 13px; background: transparent; padding: 6px 15px; border-radius:15px; border: 1px solid {self.C['gold']};")
        
        t_lay.addWidget(logo)
        t_lay.addSpacing(20)
        t_lay.addWidget(self.lbl_yetki)
        t_lay.addStretch()
        
        self.lbl_saat = QLabel()
        self.lbl_saat.setStyleSheet("font-size: 16px; font-weight: bold;")
        t_lay.addWidget(self.lbl_saat)
        
        t_lay.addSpacing(20)
        
        # Tema Seçici
        self.tema_kutu = QComboBox()
        self.tema_kutu.addItems(THEMES.keys())
        self.tema_kutu.currentTextChanged.connect(self.tema_degis)
        t_lay.addWidget(self.tema_kutu)
        
        lay.addWidget(top)
        
        # Alt taraftaki dinamik sayfalar
        self.sayfalar = QStackedWidget()
        self.hub_butonlar = []
        self.stat_kartlari = []
        
        self.s_hub = QWidget(); self.kur_hub(); self.sayfalar.addWidget(self.s_hub)
        self.s_mus = QWidget(); self.kur_musteri(); self.sayfalar.addWidget(self.s_mus)
        self.s_paket = QWidget(); self.kur_paket_rota(); self.sayfalar.addWidget(self.s_paket)
        self.s_finans = QWidget(); self.kur_finans(); self.sayfalar.addWidget(self.s_finans)
        
        lay.addWidget(self.sayfalar)
        
        # Saat Güncelleyici
        self.timer = QTimer(self)
        self.timer.timeout.connect(lambda: self.lbl_saat.setText(datetime.now().strftime("%d %b %Y | %H:%M:%S")))
        self.timer.start(1000)

    # ---------------- EKRAN 0: HUB (ANA MENÜ) ----------------
    def kur_hub(self):
        dis_lay = QVBoxLayout(self.s_hub)
        dis_lay.setContentsMargins(40, 20, 40, 20)
        
        # Stat Kartları
        stat_lay = QHBoxLayout()
        self.card_vip = StatCard("VIP MÜŞTERİLER", "0", "👑", self)
        self.card_aktif = StatCard("AKTİF PAKETLER", "0", "🧳", self)
        self.card_musteri = StatCard("TOPLAM MÜŞTERİ", "0", "👥", self)
        
        self.stat_kartlari.extend([self.card_vip, self.card_aktif, self.card_musteri])
        
        stat_lay.addWidget(self.card_vip)
        stat_lay.addWidget(self.card_aktif)
        stat_lay.addWidget(self.card_musteri)
        stat_lay.addStretch() 
        
        dis_lay.addLayout(stat_lay)
        dis_lay.addSpacing(20)
        
        # Menü Butonları Grid Düzeni
        merkez_widget = QWidget()
        lay = QGridLayout(merkez_widget)
        lay.setSpacing(30)
        
        self.btn_mus = HubButon("👥", "Müşteri Yönetimi", "VIP tanımları ve arama", lambda: self.sayfa_degis(1), self)
        self.btn_paket = HubButon("🧳", "Rota & Planlama", "Paket oluştur ve takvime işle", lambda: self.sayfa_degis(2), self)
        self.btn_finans = HubButon("💰", "Finans & Rapor", "Ciro analizleri", lambda: self.sayfa_degis(3), self)
        
        self.hub_butonlar.extend([self.btn_mus, self.btn_paket, self.btn_finans])
        
        self.k_ciro = QFrame()
        self.k_ciro.setFixedSize(350, 150)
        self.k_ciro.setStyleSheet(f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.C['border']}, stop:1 {self.C['card']}); border-radius: 15px; border: 1px solid {self.C['border']};")
        soft_shadow(self.k_ciro, blur=20, op=60, color=QColor(0,0,0))
        
        cl = QVBoxLayout(self.k_ciro)
        cl.setContentsMargins(25, 20, 25, 20)
        self.lbl_ciro_baslik = QLabel("Airez Global Toplam Ciro")
        self.lbl_ciro_baslik.setStyleSheet(f"color:{self.C['accent']}; font-weight:bold; font-size:16px;")
        cl.addWidget(self.lbl_ciro_baslik)
        self.lbl_c = QLabel("₺0.00")
        self.lbl_c.setStyleSheet(f"font-size: 38px; font-weight: 900; color: {self.C['text']};")
        cl.addWidget(self.lbl_c)
        
        lay.addWidget(self.btn_mus, 0, 0)
        lay.addWidget(self.btn_paket, 0, 1)
        lay.addWidget(self.btn_finans, 1, 0)
        lay.addWidget(self.k_ciro, 1, 1)
        
        dis_lay.addWidget(merkez_widget)
        dis_lay.addStretch()

    # Dashboard rakamlarını günceller
    def hub_ozet_guncelle(self):
        self.lbl_c.setText(f"₺{self.sistem.ciro_hesapla():,.2f}")
        vips = len([m for m in self.sistem.musteriler.values() if m.get_bilgi()['vip']])
        self.card_vip.guncelle(str(vips))
        self.card_aktif.guncelle(str(len(self.sistem.aktif_paketler)))
        self.card_musteri.guncelle(str(len(self.sistem.musteriler)))

    # ---------------- MÜŞTERİ YÖNETİMİ ----------------
    def kur_musteri(self):
        lay = QVBoxLayout(self.s_mus)
        lay.setContentsMargins(40,40,40,40)
        
        btn_geri = AnimasyonluButon("🔙 Ana Merkeze Dön", "standart")
        btn_geri.setFixedWidth(200)
        btn_geri.clicked.connect(lambda: self.sayfa_degis(0))
        lay.addWidget(btn_geri)
        lay.addSpacing(10)
        
        # Arama ve Filtreleme çubuğu
        fb = QHBoxLayout()
        self.ara_txt = QLineEdit()
        self.ara_txt.setPlaceholderText("🔍 İsimle Canlı Ara...")
        self.ara_txt.textChanged.connect(self.m_listele)
        
        self.filtre_vip = QCheckBox("👑 Sadece VIP Müşteriler")
        self.filtre_vip.setStyleSheet(f"color: {self.C['gold']}; font-weight: bold; font-size: 14px;")
        self.filtre_vip.stateChanged.connect(self.m_listele)
        
        self.sirala = QComboBox()
        self.sirala.addItems(["İsme Göre (A-Z)", "Sadakat Puanına Göre (Azalan)"])
        self.sirala.currentIndexChanged.connect(self.m_listele)
        
        fb.addWidget(self.ara_txt); fb.addWidget(self.filtre_vip); fb.addWidget(self.sirala)
        lay.addLayout(fb)
        lay.addSpacing(20)
        
        # Müşteri Ekleme Formu
        form_frame = QFrame()
        form_frame.setStyleSheet(f"background-color: {self.C['card']}; border-radius: 12px; border: 1px solid {self.C['border']};")
        soft_shadow(form_frame, blur=20, op=50, color=QColor(0,0,0))
        fl = QHBoxLayout(form_frame)
        fl.setContentsMargins(20, 20, 20, 20)
        
        self.m_tc = QLineEdit(); self.m_tc.setPlaceholderText("TC (11 Hane)")
        self.m_ad = QLineEdit(); self.m_ad.setPlaceholderText("Ad Soyad")
        self.m_tel = QLineEdit(); self.m_tel.setPlaceholderText("Tel (05XX)")
        self.m_vip = QCheckBox("VIP Ekle")
        self.m_vip.setStyleSheet(f"color: {self.C['gold']}; font-weight: bold; font-size: 14px;")
        
        be = AnimasyonluButon("➕ Ekle", "vurgulu")
        be.clicked.connect(self.m_ekle)
        
        bs = AnimasyonluButon("🗑️ Sil", "tehlike")
        bs.clicked.connect(self.m_sil)
        
        for w in [self.m_tc, self.m_ad, self.m_tel, self.m_vip, be, bs]: fl.addWidget(w)
        lay.addWidget(form_frame)
        lay.addSpacing(20)
        
        # Müşteri Tablosu
        self.mtb = QTableWidget(0, 5)
        self.mtb.setHorizontalHeaderLabels(["TC Kimlik", "Ad Soyad", "Telefon Numarası", "Statü", "Sadakat Puanı"])
        self.mtb.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        soft_shadow(self.mtb, blur=15, op=50, color=QColor(0,0,0))
        lay.addWidget(self.mtb)

    def m_ekle(self):
        tc = self.m_tc.text(); ad = self.m_ad.text(); tel = self.m_tel.text()
        # RegEx ile veri doğrulaması yapıyoruz
        if not re.match(r"^[1-9][0-9]{10}$", tc):
            return QMessageBox.critical(self, "Hata", "TC Kimlik 11 haneli rakamlardan oluşmalı ve 0 ile başlayamaz!")
        if not re.match(r"^[A-Za-zÇĞİÖŞÜçğıöşü\s]{3,50}$", ad):
            return QMessageBox.critical(self, "Hata", "İsim sadece harflerden oluşmalı!")
        if not re.match(r"^05[0-9]{9}$", tel):
            return QMessageBox.critical(self, "Hata", "Telefon numarası 05XX formatında olmalıdır!")
        
        if self.sistem.musteri_ekle(tc, ad, tel, self.m_vip.isChecked()):
            self.m_listele()
            self.p_tc_guncelle() 
            self.m_tc.clear(); self.m_ad.clear(); self.m_tel.clear(); self.m_vip.setChecked(False)
        else:
            QMessageBox.warning(self, "Kayıt Hatası", "Bu TC sistemde zaten kayıtlı!")

    def m_sil(self):
        tc = self.m_tc.text()
        if not tc: return QMessageBox.warning(self, "Hata", "Silinecek TC'yi girin!")
        if self.sistem.musteri_sil(tc): 
            self.m_listele()
            self.p_tc_guncelle() 
            self.m_tc.clear()
        else: 
            QMessageBox.warning(self, "Hata", "Müşteri bulunamadı!")

    # Tabloyu filtreler ve sıralar
    def m_listele(self):
        ara = self.ara_txt.text().lower()
        vip_mi = self.filtre_vip.isChecked()
        sira = self.sirala.currentIndex()
        
        liste = list(self.sistem.musteriler.values())
        if vip_mi: liste = [m for m in liste if m.get_bilgi()['vip']]
        if ara: liste = [m for m in liste if ara in m.get_bilgi()['ad'].lower()]
        
        if sira == 0: liste.sort(key=lambda x: x.get_bilgi()['ad'])
        else: liste.sort(key=lambda x: x.get_bilgi()['puan'], reverse=True)
        
        self.mtb.setRowCount(0)
        for m in liste:
            b = m.get_bilgi()
            r = self.mtb.rowCount(); self.mtb.insertRow(r)
            self.mtb.setItem(r, 0, QTableWidgetItem(b['tc']))
            self.mtb.setItem(r, 1, QTableWidgetItem(b['ad']))
            self.mtb.setItem(r, 2, QTableWidgetItem(b['telefon']))
            
            statu = QTableWidgetItem("👑 VIP" if b['vip'] else "Standart")
            if b['vip']: statu.setForeground(QColor(self.C['gold']))
            self.mtb.setItem(r, 3, statu)
            self.mtb.setItem(r, 4, QTableWidgetItem(str(b['puan'])))

    # ---------------- ROTA & PAKET PLANLAMA ----------------
    def kur_paket_rota(self):
        lay = QVBoxLayout(self.s_paket)
        lay.setContentsMargins(40,40,40,40)
        
        btn_geri = AnimasyonluButon("🔙 Ana Merkeze Dön", "standart")
        btn_geri.setFixedWidth(200)
        btn_geri.clicked.connect(lambda: self.sayfa_degis(0))
        lay.addWidget(btn_geri)
        lay.addSpacing(10)
        
        # İki adımlı işlem için Sekmeler (Tablar)
        self.tabs = QTabWidget()
        soft_shadow(self.tabs, blur=15, op=50, color=QColor(0,0,0))
        self.tabs.currentChanged.connect(self.sekme_degisti)
        
        t1 = QWidget(); self.kur_paket_yarat(t1); self.tabs.addTab(t1, "🚀 1. Adım: Paket Derleme")
        t2 = QWidget(); self.kur_rota_takvim(t2); self.tabs.addTab(t2, "📅 2. Adım: Rota ve Takvim İşleme")
        
        lay.addWidget(self.tabs)

    # 1. Adım: Paket Oluşturma Formu
    def kur_paket_yarat(self, sekme):
        gl = QGridLayout(sekme)
        gl.setContentsMargins(50,30,50,30)
        gl.setSpacing(20)
        
        self.p_tc = QComboBox()
        self.p_tc_guncelle()
        
        self.p_tar = QLineEdit(); self.p_tar.setPlaceholderText("Örn: 15.06.2026")
        
        self.p_gun = QSpinBox()
        self.p_gun.setMinimum(1); self.p_gun.setMaximum(365)
        self.p_gun.setPrefix("Süre: "); self.p_gun.setSuffix(" Gün")
        self.p_gun.valueChanged.connect(self.fiyat_tahmini_guncelle)

        iller = sorted(["Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Amasya", "Ankara", "Antalya", "Artvin", "Aydın", "Balıkesir", "Bilecik", "Bingöl", "Bitlis", "Bolu", "Burdur", "Bursa", "Çanakkale", "Çankırı", "Çorum", "Denizli", "Diyarbakır", "Edirne", "Elazığ", "Erzincan", "Erzurum", "Eskişehir", "Gaziantep", "Giresun", "Gümüşhane", "Hakkari", "Hatay", "Isparta", "Mersin", "İstanbul", "İzmir", "Kars", "Kastamonu", "Kayseri", "Kırklareli", "Kırşehir", "Kocaeli", "Konya", "Kütahya", "Malatya", "Manisa", "Kahramanmaraş", "Mardin", "Muğla", "Muş", "Nevşehir", "Niğde", "Ordu", "Rize", "Sakarya", "Samsun", "Siirt", "Sinop", "Sivas", "Tekirdağ", "Tokat", "Trabzon", "Tunceli", "Şanlıurfa", "Uşak", "Van", "Yozgat", "Zonguldak", "Aksaray", "Bayburt", "Karaman", "Kırıkkale", "Batman", "Şırnak", "Bartın", "Ardahan", "Iğdır", "Yalova", "Karabük", "Kilis", "Osmaniye", "Düzce"])

        self.input_nereden = QComboBox()
        self.input_nereden.addItems(iller); self.input_nereden.setCurrentText("İstanbul")

        self.input_nereye = QComboBox()
        self.input_nereye.addItems(iller); self.input_nereye.setCurrentText("Antalya")
        
        self.p_sigorta = QCheckBox("🛡️ Seyahat Sigortası Ekle (+₺500)")
        self.p_sigorta.setStyleSheet(f"color: {self.C['accent']}; font-weight: bold;")
        self.p_sigorta.stateChanged.connect(self.fiyat_tahmini_guncelle)
        
        self.p_kon = QComboBox(); self.p_ulas = QComboBox()
        self.p_kon.currentIndexChanged.connect(self.fiyat_tahmini_guncelle)
        self.p_ulas.currentIndexChanged.connect(self.fiyat_tahmini_guncelle)
        
        # Katalogdaki hizmetleri tiplerine göre ComboBox'lara ayırıyoruz
        for h in self.sistem.katalog:
            if h.__class__.__name__ == "Konaklama": 
                self.p_kon.addItem(f"🏨 {h._ad} ({h.yildiz} Yıldız)", h._h_id)
            else: 
                self.p_ulas.addItem(f"✈️/🚗 {h._ad}", h._h_id)
            
        # YENİ: Anlık Fiyat Göstergesi
        self.lbl_tahmini_fiyat = QLabel("Tahmini Toplam: ₺0.00")
        self.lbl_tahmini_fiyat.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {self.C['gold']};")

        btn = AnimasyonluButon("PAKETİ DERLE VE ONAYLA", "vurgulu")
        btn.clicked.connect(self.paket_yarat)
        
        gl.addWidget(QLabel("<b>Kayıtlı Müşteri Seçin:</b>"), 0,0); gl.addWidget(self.p_tc, 0,1)
        gl.addWidget(QLabel("<b>Seyahat Tarihi:</b>"), 1,0); gl.addWidget(self.p_tar, 1,1)
        gl.addWidget(QLabel("<b>Seyahat Süresi:</b>"), 2,0); gl.addWidget(self.p_gun, 2,1)
        gl.addWidget(QLabel("<b>Nereden:</b>"), 3,0); gl.addWidget(self.input_nereden, 3,1)
        gl.addWidget(QLabel("<b>Nereye:</b>"), 4,0); gl.addWidget(self.input_nereye, 4,1)
        gl.addWidget(QLabel("<b>Ekstralar:</b>"), 5,0); gl.addWidget(self.p_sigorta, 5,1)
        gl.addWidget(QLabel("<b>Tesis Seçimi:</b>"), 6,0); gl.addWidget(self.p_kon, 6,1)
        gl.addWidget(QLabel("<b>Transfer Seçimi:</b>"), 7,0); gl.addWidget(self.p_ulas, 7,1)
        gl.addWidget(self.lbl_tahmini_fiyat, 8, 0, 1, 1)
        gl.addWidget(btn, 8,1,1,1)

    # Seçilen hizmetlere göre anlık fiyat tahmini yapar (Müşterinin VIP olup olmamasına göre indirimli hesaplar)
    def fiyat_tahmini_guncelle(self):
        try:
            gun = self.p_gun.value()
            kon_id = self.p_kon.currentData()
            ulas_id = self.p_ulas.currentData()
            m_tc = self.p_tc.currentData()
            
            toplam = 0
            # Konaklama hesapla
            h_kon = next((x for x in self.sistem.katalog if x._h_id == kon_id), None)
            if h_kon: toplam += h_kon.fiyat_hesapla(gun)
            
            # Ulaşım hesapla
            h_ulas = next((x for x in self.sistem.katalog if x._h_id == ulas_id), None)
            if h_ulas: toplam += h_ulas.fiyat_hesapla()
            
            if self.p_sigorta.isChecked(): toplam += 500
            
            # Müşteri VIP ise %15 indirim
            m = self.sistem.musteriler.get(m_tc)
            if m and m.get_bilgi()['vip']: toplam *= 0.85
            
            self.lbl_tahmini_fiyat.setText(f"Tahmini Toplam: ₺{toplam:,.2f}")
        except: pass

    def p_tc_guncelle(self):
        self.p_tc.clear()
        for tc, m in self.sistem.musteriler.items():
            self.p_tc.addItem(f"{tc} - {m.get_bilgi()['ad']}", tc)
        if self.p_tc.count() == 0:
            self.p_tc.addItem("Önce Müşteri Kaydedin", None)

    def paket_yarat(self):
        tc = self.p_tc.currentData()
        if tc is None: return QMessageBox.warning(self, "Hata", "Lütfen önce bir müşteri seçin veya kaydedin!")
        self._yukleniyor_efekti("Sistem Derleniyor...", lambda: self._p_yarat(tc))

    def _p_yarat(self, tc):
        nereden = self.input_nereden.currentText()
        nereye = self.input_nereye.currentText()
        sigorta = self.p_sigorta.isChecked()
        if self.sistem.paket_olustur(tc, self.p_tar.text(), self.p_gun.value(), [self.p_kon.currentData(), self.p_ulas.currentData()], nereden, nereye, sigorta):
            self.input_nereden.setCurrentText("İstanbul")
            self.input_nereye.setCurrentText("Antalya")
            self.p_sigorta.setChecked(False)
            self.r_paket_combo_guncelle()
            self.basari_popup_goster("✅ Paket Başarıyla Derlendi!", lambda: self.tabs.setCurrentIndex(1))
        else: 
            QMessageBox.warning(self, "Hata", "İşlem sırasında bir hata oluştu.")

    # İşlem başarılı olduğunda yeşil popup gösterir
    def basari_popup_goster(self, mesaj, yonlendirme_fonk=None):
        self.basari_kutu = QFrame(self.s_paket)
        self.basari_kutu.setStyleSheet(f"background-color: {self.C['card']}; border: 2px solid #00E676; border-radius: 15px;")
        self.basari_kutu.setFixedSize(400, 100)
        
        geo = self.s_paket.geometry()
        self.basari_kutu.move(geo.width() // 2 - 200, geo.height() // 2 - 50)
        
        lay = QVBoxLayout(self.basari_kutu)
        lbl_msg = QLabel(mesaj)
        lbl_msg.setStyleSheet("font-size: 22px; font-weight: bold; text-align: center; border: none; background: transparent; color: #00E676;")
        lbl_msg.setAlignment(Qt.AlignCenter)
        
        lay.addWidget(lbl_msg)
        soft_shadow(self.basari_kutu, blur=30, op=180, color=QColor(0, 230, 118))
        
        self.basari_kutu.show()
        self.basari_kutu.raise_()
        
        self.efekt_b = QGraphicsOpacityEffect(self.basari_kutu)
        self.basari_kutu.setGraphicsEffect(self.efekt_b)
        self.anim_b = QPropertyAnimation(self.efekt_b, b"opacity")
        self.anim_b.setDuration(300)
        self.anim_b.setStartValue(0); self.anim_b.setEndValue(1)
        self.anim_b.start()
        
        QTimer.singleShot(1500, lambda: self._basari_kapat(yonlendirme_fonk))

    def _basari_kapat(self, yonlendirme_fonk):
        self.anim_out = QPropertyAnimation(self.efekt_b, b"opacity")
        self.anim_out.setDuration(300)
        self.anim_out.setStartValue(1); self.anim_out.setEndValue(0)
        self.anim_out.start()
        self.anim_out.finished.connect(self.basari_kutu.deleteLater)
        if yonlendirme_fonk: yonlendirme_fonk()

    def sekme_degisti(self, index):
        if index == 0: 
            self.p_tc_guncelle() 
            self.fiyat_tahmini_guncelle()
        if index == 1: 
            self.r_paket_combo_guncelle()

    # 2. Adım: Rota ve Aktivite Takvimi Ekranı
    def kur_rota_takvim(self, sekme):
        lay = QHBoxLayout(sekme)
        lay.setContentsMargins(30,30,30,30)
        lay.setSpacing(30)
        
        sol = QVBoxLayout()
        
        self.k_hava = QFrame()
        self.k_hava.setFixedHeight(120)
        self.k_hava.setStyleSheet(f"background: {self.C['card']}; border: 1px solid {self.C['accent']}; border-radius: 12px;")
        hl = QVBoxLayout(self.k_hava)
        self.lbl_hava_baslik = QLabel("📍 Varış Noktası Hava Durumu")
        self.lbl_hava_baslik.setStyleSheet(f"color: {self.C['text_dim']}; font-size: 11px; font-weight: bold;")
        self.lbl_hava_deger = QLabel("Veri bekleniyor...")
        self.lbl_hava_deger.setStyleSheet(f"color: {self.C['accent']}; font-size: 22px; font-weight: 900;")
        hl.addWidget(self.lbl_hava_baslik); hl.addWidget(self.lbl_hava_deger)
        sol.addWidget(self.k_hava)
        sol.addSpacing(10)

        sol.addWidget(QLabel("<b>İlgili Paketi Seçin:</b>"))
        self.r_paketler = QComboBox()
        self.r_paketler.currentIndexChanged.connect(self._rota_paket_secimi_degisti)
        sol.addWidget(self.r_paketler)
        sol.addSpacing(10)
        
        sol.addWidget(QLabel("<b>Aktivite Tarihi:</b>"))
        self.r_takvim = QCalendarWidget()
        self.r_takvim.setStyleSheet(f"background: {self.C['card']}; color: {self.C['text']}; selection-background-color: {self.C['accent']}; border-radius:8px;")
        sol.addWidget(self.r_takvim)
        sol.addSpacing(10)
        
        sol.addWidget(QLabel("<b>Aktivite Saati:</b>"))
        self.r_saat = QTimeEdit()
        sol.addWidget(self.r_saat)
        sol.addSpacing(10)
        
        self.r_detay = QLineEdit()
        self.r_detay.setPlaceholderText("Aktivite Detayı (Örn: Müze Gezisi)")
        sol.addWidget(self.r_detay)
        sol.addSpacing(25)
        
        b = AnimasyonluButon("Aktiviteyi Takvime İşle", "altin")
        b.clicked.connect(self.rota_ekle)
        sol.addWidget(b)
        sol.addStretch()
        
        self.r_tablo = QTableWidget(0, 3)
        self.r_tablo.setHorizontalHeaderLabels(["Tarih", "Saat", "Aktivite İçeriği"])
        self.r_tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        lay.addLayout(sol, 1)
        lay.addWidget(self.r_tablo, 2)
        self.r_tablo_guncelle()

    def _rota_paket_secimi_degisti(self):
        self.hava_durumu_simule_et()
        self.takvim_limitlerini_guncelle()

    # ÖNEMLİ: Takvimi seyahatin sadece gerçekleştiği günler arasına kilitler
    def takvim_limitlerini_guncelle(self):
        pid = self.r_paketler.currentData()
        if pid is None: return
        
        p = next((x for x in self.sistem.aktif_paketler if x.seyahat_id == pid), None)
        if p:
            try:
                bas_tarih = QDate.fromString(p.tarih, "dd.MM.yyyy")
                bit_tarih = bas_tarih.addDays(p.gun_sayisi - 1)
                self.r_takvim.setMinimumDate(bas_tarih)
                self.r_takvim.setMaximumDate(bit_tarih)
                self.r_takvim.setSelectedDate(bas_tarih) 
            except: pass

    # Rastgele hava durumu verisi üretir (Gerçekçilik için)
    def hava_durumu_simule_et(self):
        durumlar = [("Güneşli", "☀️"), ("Parçalı Bulutlu", "⛅"), ("Yağmurlu", "🌧️"), ("Karlı", "❄️")]
        durum, ikon = random.choice(durumlar)
        derece = random.randint(5, 35)
        self.lbl_hava_deger.setText(f"{durum} {derece}°C {ikon}")

    def r_paket_combo_guncelle(self):
        self.r_paketler.clear()
        if len(self.sistem.aktif_paketler) == 0:
            self.r_paketler.addItem("Henüz paket yok", None)
            return
        for p in self.sistem.aktif_paketler:
            sigorta_ikon = "🛡️" if p.sigorta else ""
            self.r_paketler.addItem(f"{p.seyahat_id} - {p.musteri.get_bilgi()['ad']} ({p.nereden} ➔ {p.gidis_yeri}) {sigorta_ikon}", p.seyahat_id)
        self.takvim_limitlerini_guncelle()

    def rota_ekle(self):
        pid = self.r_paketler.currentData()
        if pid is None: return QMessageBox.warning(self, "Hata", "Lütfen paket seçin!")
            
        tarih = self.r_takvim.selectedDate().toString("dd.MM.yyyy")
        saat = self.r_saat.time().toString("HH:mm")
        detay = self.r_detay.text()
        
        if pid and detay:
            self.sistem.rotaya_ekle(pid, tarih, saat, detay)
            self.r_tablo_guncelle()
            self.r_detay.clear()
        else:
            QMessageBox.warning(self, "Hata", "Aktivite detayını boş bırakamazsınız.")

    def r_tablo_guncelle(self):
        self.r_tablo.setRowCount(0)
        for p in self.sistem.aktif_paketler:
            for tarih, saatler in p.plan.aktiviteler.items():
                for saat, detay in saatler.items():
                    r = self.r_tablo.rowCount(); self.r_tablo.insertRow(r)
                    self.r_tablo.setItem(r, 0, QTableWidgetItem(f"{p.seyahat_id} | {tarih}"))
                    self.r_tablo.setItem(r, 1, QTableWidgetItem(saat))
                    self.r_tablo.setItem(r, 2, QTableWidgetItem(detay))

    # ---------------- EKRAN 3: FİNANS ----------------
    def kur_finans(self):
        lay = QVBoxLayout(self.s_finans)
        lay.setContentsMargins(40,40,40,40)
        
        ust_lay = QHBoxLayout()
        btn_geri = AnimasyonluButon("🔙 Ana Merkeze Dön", "standart")
        btn_geri.setFixedWidth(200)
        btn_geri.clicked.connect(lambda: self.sayfa_degis(0))
        
        # YENİ: Rapor Yazdırma Butonu
        btn_yazdir = AnimasyonluButon("🖨️ Seyahat Raporunu Yazdır", "altin")
        btn_yazdir.setFixedWidth(250)
        btn_yazdir.clicked.connect(self.rapor_yazdir_simule)
        
        ust_lay.addWidget(btn_geri); ust_lay.addStretch(); ust_lay.addWidget(btn_yazdir)
        lay.addLayout(ust_lay)
        lay.addSpacing(20)
        
        self.ftb = QTableWidget(0, 7)
        self.ftb.setHorizontalHeaderLabels(["Kodu", "Müşteri Adı", "Rota", "Tarih", "Hizmetler", "Sigorta", "Toplam Tutar"])
        self.ftb.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        soft_shadow(self.ftb, blur=15, op=50, color=QColor(0,0,0))
        lay.addWidget(self.ftb)

    # Yazdırma işlemini simüle eden fonksiyon
    def rapor_yazdir_simule(self):
        satir = self.ftb.currentRow()
        if satir == -1: return QMessageBox.information(self, "Bilgi", "Önce tablodan bir kayıt seçmelisin kanka!")
        
        kod = self.ftb.item(satir, 0).text()
        ad = self.ftb.item(satir, 1).text()
        tutar = self.ftb.item(satir, 6).text()
        
        msg = f"""
        --- AIREZ GLOBAL SEYAHAT RAPORU ---
        Paket Kodu: {kod}
        Müşteri: {ad}
        Tahsil Edilen: {tutar}
        
        Rapor başarıyla yazıcıya gönderildi (Simülasyon).
        """
        QMessageBox.information(self, "Yazdırma Başarılı", msg)

    def finans_listele(self):
        self.ftb.setRowCount(0)
        for p in self.sistem.aktif_paketler:
            r = self.ftb.rowCount(); self.ftb.insertRow(r)
            self.ftb.setItem(r, 0, QTableWidgetItem(p.seyahat_id))
            vip_tag = "👑 " if p.musteri.get_bilgi()['vip'] else ""
            self.ftb.setItem(r, 1, QTableWidgetItem(f"{vip_tag}{p.musteri.get_bilgi()['ad']}"))
            self.ftb.setItem(r, 2, QTableWidgetItem(f"{p.nereden} ➔ {p.gidis_yeri}"))
            self.ftb.setItem(r, 3, QTableWidgetItem(p.tarih))
            hizmetler = " + ".join([h._ad for h in p.hizmetler])
            self.ftb.setItem(r, 4, QTableWidgetItem(hizmetler))
            sigorta = QTableWidgetItem("Dahil 🛡️" if p.sigorta else "Yok")
            if p.sigorta: sigorta.setForeground(QColor("#00E676"))
            self.ftb.setItem(r, 5, sigorta)
            tutar = QTableWidgetItem(f"₺{p.toplam_maliyet():,.2f}")
            tutar.setForeground(QColor(self.C['accent']))
            font = QFont(); font.setBold(True); tutar.setFont(font)
            self.ftb.setItem(r, 6, tutar)

    # ---------------- SİSTEM ARAÇLARI & GEÇİŞ EFEKTLERİ ----------------
    # Sayfalar arası kayma animasyonu ile geçiş yapar
    def sayfa_degis(self, idx):
        current_widget = self.sayfalar.currentWidget()
        next_widget = self.sayfalar.widget(idx)
        
        next_widget.setGeometry(self.sayfalar.width(), 0, self.sayfalar.width(), self.sayfalar.height())
        self.sayfalar.setCurrentIndex(idx)
        
        self.anim = QPropertyAnimation(next_widget, b"pos")
        self.anim.setDuration(450) 
        self.anim.setStartValue(QPoint(self.sayfalar.width(), 0))
        self.anim.setEndValue(QPoint(0, 0))
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        
        if idx == 0: self.hub_ozet_guncelle()
        elif idx == 1: self.m_listele()
        elif idx == 2: 
            self.r_tablo_guncelle()
            self.takvim_limitlerini_guncelle()
        elif idx == 3: self.finans_listele()
            
        self.anim.start()

    # Uygulamanın renklerini dinamik olarak değiştirir
    def tema_degis(self, tema_adi):
        self.current_theme = tema_adi
        self.C = THEMES[tema_adi]
        self.setStyleSheet(get_style(self.C))
        
        for btn in self.hub_butonlar: btn.guncelle_stil(False)
        for kart in self.stat_kartlari: kart.tema_guncelle()

        for w in self.findChildren(QFrame):
            old_style = w.styleSheet()
            if old_style and w not in self.hub_butonlar and w not in self.stat_kartlari:
                if "background-color" in old_style:
                    w.setStyleSheet(f"background-color: {self.C['card']}; border-radius: 12px; border: 1px solid {self.C['border']};")
        
        self.k_ciro.setStyleSheet(f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.C['border']}, stop:1 {self.C['card']}); border-radius: 15px; border: 1px solid {self.C['border']};")
        self.lbl_ciro_baslik.setStyleSheet(f"color:{self.C['accent']}; font-weight:bold; font-size:16px;")
        self.lbl_c.setStyleSheet(f"font-size: 38px; font-weight: 900; color: {self.C['text']};")
                
        try: 
            self.m_vip.setStyleSheet(f"color: {self.C['gold']}; font-weight: bold; font-size: 14px;")
            self.filtre_vip.setStyleSheet(f"color: {self.C['gold']}; font-weight: bold; font-size: 14px;")
            self.lbl_yetki.setStyleSheet(f"color: {self.C['gold']}; font-weight: bold; font-size: 13px; background: transparent; padding: 6px 15px; border-radius:15px; border: 1px solid {self.C['gold']};")
            self.p_sigorta.setStyleSheet(f"color: {self.C['accent']}; font-weight: bold;")
            self.k_hava.setStyleSheet(f"background: {self.C['card']}; border: 1px solid {self.C['accent']}; border-radius: 12px;")
            self.lbl_hava_baslik.setStyleSheet(f"color: {self.C['text_dim']}; font-size: 11px; font-weight: bold;")
            self.lbl_hava_deger.setStyleSheet(f"color: {self.C['accent']}; font-size: 22px; font-weight: 900;")
            self.lbl_tahmini_fiyat.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {self.C['gold']};")
        except: pass

    # İşlemler sırasında bekleme efekti
    def _yukleniyor_efekti(self, mesaj, islem):
        orijinal_title = self.windowTitle()
        self.setWindowTitle(f"⏳ {mesaj}")
        self.setEnabled(False) 
        def bitir():
            islem()
            self.setEnabled(True)
            self.setWindowTitle(orijinal_title)
        QTimer.singleShot(600, bitir)

# Uygulama başlangıcı
if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    ex = AirezApp()
    ex.show()
    sys.exit(app.exec_())