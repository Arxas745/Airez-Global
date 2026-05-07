# airez_sistemi.py
import json
import sqlite3
from datetime import date, datetime

class Hizmet:
    def __init__(self, h_id: int, ad: str, taban_fiyat: float):
        self._h_id = h_id
        self._ad = ad
        self._taban_fiyat = taban_fiyat

    def fiyat_hesapla(self) -> float:
        return self._taban_fiyat

class Konaklama(Hizmet):
    def __init__(self, h_id: int, ad: str, taban_fiyat: float, yildiz: int, kahvalti_dahil: bool):
        super().__init__(h_id, ad, taban_fiyat)
        self.otel_adi = ad  
        self.yildiz = yildiz
        self.kahvalti = kahvalti_dahil
        self.fiyat = taban_fiyat 

    def fiyat_hesapla(self, gun_sayisi: int) -> float:
        ekstra = 1.20 if self.kahvalti else 1.0
        return (self._taban_fiyat * gun_sayisi) * ekstra

class Ulasim(Hizmet):
    def __init__(self, h_id: int, ad: str, taban_fiyat: float, bagaj_hakki: int, vip_mi: bool):
        super().__init__(h_id, ad, taban_fiyat)
        self.bagaj_hakki = bagaj_hakki
        self.vip_mi = vip_mi

    def fiyat_hesapla(self) -> float:
        vip_carpan = 2.5 if self.vip_mi else 1.0
        bagaj_ucreti = (self.bagaj_hakki - 15) * 50 if self.bagaj_hakki > 15 else 0
        return (self._taban_fiyat * vip_carpan) + bagaj_ucreti

class Musteri:
    def __init__(self, tc_no: str, ad_soyad: str, telefon: str, vip_uye: bool = False):
        self.__tc_no = tc_no
        self.__ad_soyad = ad_soyad
        self.__telefon = telefon
        self.__vip_uye = vip_uye
        self.__puan = 0

    def get_bilgi(self):
        return {
            "tc": self.__tc_no, "ad": self.__ad_soyad, 
            "telefon": self.__telefon, "vip": self.__vip_uye, "puan": self.__puan
        }
    
    def puan_ekle(self, harcama: float):
        self.__puan += int(harcama / 100)

    # Veritabanından gelen eski puanı set etmek için ekledim kanka
    def db_puan_ayarla(self, puan: int):
        self.__puan = puan

class Plan: 
    def __init__(self, rota_bilgisi: str = ""):
        self.rota = rota_bilgisi 
        self.aktiviteler = {} 

    def aktivite_ekle(self, tarih: str, saat: str, detay: str):
        if tarih not in self.aktiviteler:
            self.aktiviteler[tarih] = {}
        self.aktiviteler[tarih][saat] = detay

class Seyahat: 
    def __init__(self, seyahat_id: str, musteri: Musteri, tarih: str, gun_sayisi: int, nereden: str = "İstanbul", gidis_yeri: str = "Belirtilmedi", sigorta: bool = False):
        self.seyahat_id = seyahat_id 
        self.musteri = musteri
        self.tarih = tarih 
        self.gun_sayisi = gun_sayisi
        self.nereden = nereden    
        self.gidis_yeri = gidis_yeri 
        self.sigorta = sigorta
        self.hizmetler = []
        self.plan = Plan(f"{nereden} -> {gidis_yeri}")

    def hizmet_ekle(self, hizmet: Hizmet):
        self.hizmetler.append(hizmet)

    def toplam_maliyet(self) -> float:
        toplam = 0.0
        for h in self.hizmetler:
            if isinstance(h, Konaklama):
                toplam += h.fiyat_hesapla(self.gun_sayisi)
            else:
                toplam += h.fiyat_hesapla()
        
        if self.sigorta:
            toplam += 500.0 # Sabit sigorta ücreti
            
        if self.musteri.get_bilgi()["vip"]: 
            toplam *= 0.85 
        return toplam

class AirezSistem:
    def __init__(self):
        self.katalog = [] 
        self.musteriler = {} 
        self.aktif_paketler = [] 
        self.aktif_kullanici = None 
        
        # Veritabanına çöküyoruz
        self.db = sqlite3.connect("airez_veritabani.sqlite", check_same_thread=False)
        self.cursor = self.db.cursor()
        self.tablolari_kur()
        self.verileri_yukle()

    def tablolari_kur(self):
        self.cursor.executescript("""
            CREATE TABLE IF NOT EXISTS katalog (
                h_id INTEGER PRIMARY KEY, tip TEXT, ad TEXT, fiyat REAL, yildiz INTEGER, kahvalti INTEGER, bagaj INTEGER, vip_mi INTEGER
            );
            CREATE TABLE IF NOT EXISTS musteriler (
                tc TEXT PRIMARY KEY, ad TEXT, telefon TEXT, vip INTEGER, puan INTEGER
            );
            CREATE TABLE IF NOT EXISTS seyahatler (
                s_id TEXT PRIMARY KEY, tc TEXT, tarih TEXT, gun INTEGER, nereden TEXT, nereye TEXT, sigorta INTEGER
            );
            CREATE TABLE IF NOT EXISTS seyahat_hizmetleri (
                s_id TEXT, h_id INTEGER
            );
            CREATE TABLE IF NOT EXISTS rotalar (
                s_id TEXT, tarih TEXT, saat TEXT, detay TEXT
            );
        """)
        self.db.commit()
        
        # DB boşsa ilk açılış için demoları basalım
        self.cursor.execute("SELECT COUNT(*) FROM katalog")
        if self.cursor.fetchone()[0] == 0:
            self.demo_veri_bas()

    def demo_veri_bas(self):
        # Kataloğa demo atıyoruz (1: True, 0: False mantığıyla sqlite uyumlu)
        katalog_verisi = [
            (1, "Konaklama", "Airez Bosphorus Premium", 5500, 5, 1, 0, 0),
            (2, "Konaklama", "Boutique Cave Kapadokya", 3200, 4, 1, 0, 0),
            (3, "Konaklama", "Kaş Sunset Villa", 4000, 0, 0, 0, 0),
            (101, "Ulasim", "Mercedes-Benz S-Class VIP", 8500, 0, 0, 50, 1),
            (102, "Ulasim", "Audi RS7 Özel Escort", 9500, 0, 0, 30, 1),
            (103, "Ulasim", "EcoFly - Standart Uçuş", 1200, 0, 0, 15, 0)
        ]
        self.cursor.executemany("INSERT INTO katalog VALUES (?,?,?,?,?,?,?,?)", katalog_verisi)
        self.db.commit()
        
        # Katalog dolduktan sonra belleğe almamız lazım ki hizmetler kullanılabilsin
        self.katalog_yukle()
        
        self.musteri_ekle("11111111111", "Ece Demir", "05551234567", True)
        self.musteri_ekle("22222222222", "Ahmet Yılmaz", "05321234567", False)

        self.paket_olustur("11111111111", "20.06.2026", 4, [2, 101], "İstanbul", "Nevşehir", True)
        self.paket_olustur("22222222222", "15.07.2026", 2, [1, 103], "Ankara", "İstanbul", False)

        self.rotaya_ekle("PKG-1000", "20.06.2026", "05:30", "Kapadokya Balon Turu (VIP Kapsamında)")
        self.rotaya_ekle("PKG-1000", "21.06.2026", "14:00", "Avanos Çömlek Atölyesi Ziyareti")
        self.rotaya_ekle("PKG-1001", "15.07.2026", "19:30", "Boğaz'da Akşam Yemeği")

    # ----- DB'DEN RAM'E ÇEKME BÖLÜMÜ -----
    def verileri_yukle(self):
        self.katalog.clear()
        self.musteriler.clear()
        self.aktif_paketler.clear()
        self.katalog_yukle()
        self.musteri_yukle()
        self.seyahat_yukle()

    def katalog_yukle(self):
        self.cursor.execute("SELECT * FROM katalog")
        for row in self.cursor.fetchall():
            if row[1] == "Konaklama":
                self.katalog.append(Konaklama(row[0], row[2], row[3], row[4], bool(row[5])))
            else:
                self.katalog.append(Ulasim(row[0], row[2], row[3], row[6], bool(row[7])))

    def musteri_yukle(self):
        self.cursor.execute("SELECT * FROM musteriler")
        for row in self.cursor.fetchall():
            m = Musteri(row[0], row[1], row[2], bool(row[3]))
            m.db_puan_ayarla(row[4]) # Puanı manuel güncelliyoruz
            self.musteriler[row[0]] = m

    def seyahat_yukle(self):
        self.cursor.execute("SELECT * FROM seyahatler")
        for row in self.cursor.fetchall():
            s_id, tc, tarih, gun, nereden, nereye, sigorta = row
            if tc in self.musteriler:
                s = Seyahat(s_id, self.musteriler[tc], tarih, gun, nereden, nereye, bool(sigorta))
                
                # Hizmetleri çek ve bağla
                self.cursor.execute("SELECT h_id FROM seyahat_hizmetleri WHERE s_id=?", (s_id,))
                h_idler = [r[0] for r in self.cursor.fetchall()]
                for hid in h_idler:
                    hizmet = next((x for x in self.katalog if x._h_id == hid), None)
                    if hizmet: s.hizmet_ekle(hizmet)
                    
                # Rotaları çek ve bağla
                self.cursor.execute("SELECT tarih, saat, detay FROM rotalar WHERE s_id=?", (s_id,))
                for rtarih, rsaat, rdetay in self.cursor.fetchall():
                    s.plan.aktivite_ekle(rtarih, rsaat, rdetay)
                    
                self.aktif_paketler.append(s)

    # ----- KAYIT/SİLME İŞLEMLERİ (Önce DB, Sonra RAM) -----
    def yetki_kontrol(self, k_adi, sifre):
        if k_adi == "admin" and sifre == "1234":
            self.aktif_kullanici = "Admin"
            return True
        elif k_adi == "calisan" and sifre == "0000":
            self.aktif_kullanici = "Çalışan"
            return True
        return False

    def musteri_ekle(self, tc, ad, telefon, vip):
        if tc not in self.musteriler:
            self.cursor.execute("INSERT INTO musteriler (tc, ad, telefon, vip, puan) VALUES (?,?,?,?,?)", (tc, ad, telefon, int(vip), 0))
            self.db.commit()
            
            self.musteriler[tc] = Musteri(tc, ad, telefon, vip)
            return True
        return False

    def musteri_sil(self, tc):
        if tc in self.musteriler:
            self.cursor.execute("DELETE FROM musteriler WHERE tc=?", (tc,))
            self.db.commit()
            
            del self.musteriler[tc]
            return True
        return False

    def paket_olustur(self, m_tc, tarih, gun, h_idler, nereden="İstanbul", gidis_yeri="Belirtilmedi", sigorta=False):
        if m_tc not in self.musteriler: return False
        
        # ID için benzersiz sayı oluşturma
        self.cursor.execute("SELECT COUNT(*) FROM seyahatler")
        s_id = f"PKG-{self.cursor.fetchone()[0] + 1000}"
        
        self.cursor.execute("INSERT INTO seyahatler VALUES (?,?,?,?,?,?,?)", (s_id, m_tc, tarih, gun, nereden, gidis_yeri, int(sigorta)))
        for hid in h_idler:
            self.cursor.execute("INSERT INTO seyahat_hizmetleri VALUES (?,?)", (s_id, int(hid)))
            
        self.db.commit()
        
        # Hafızadaki listeyi de güncelleyelim kanka
        seyahat = Seyahat(s_id, self.musteriler[m_tc], tarih, gun, nereden, gidis_yeri, sigorta)
        for hid in h_idler:
            h = next((x for x in self.katalog if x._h_id == int(hid)), None)
            if h: seyahat.hizmet_ekle(h)
            
        seyahat.musteri.puan_ekle(seyahat.toplam_maliyet())
        
        # Puan değiştiği için DB'ye geri yazıyoruz
        yeni_puan = seyahat.musteri.get_bilgi()['puan']
        self.cursor.execute("UPDATE musteriler SET puan=? WHERE tc=?", (yeni_puan, m_tc))
        self.db.commit()
        
        self.aktif_paketler.append(seyahat)
        return True

    def rotaya_ekle(self, s_id, tarih, saat, detay):
        self.cursor.execute("INSERT INTO rotalar VALUES (?,?,?,?)", (s_id, tarih, saat, detay))
        self.db.commit()
        
        for s in self.aktif_paketler:
            if s.seyahat_id == s_id:
                s.plan.aktivite_ekle(tarih, saat, detay)
                return True
        return False

    def ciro_hesapla(self):
        return sum(s.toplam_maliyet() for s in self.aktif_paketler)