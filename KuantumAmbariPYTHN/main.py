# main.py
from abc import ABC, abstractmethod
from typing import List
import random
import sys

# --- Özel exception ---
class KuantumCokusuException(Exception):
    def __init__(self, nesne_id: str):
        super().__init__(f"Kuantum Çöküşü! Patlayan nesne ID: {nesne_id}")
        self.nesne_id = nesne_id

# --- Abstract base class: KuantumNesnesi ---
class KuantumNesnesi(ABC):
    def __init__(self, id: str, stabilite: float, tehlike_seviyesi: int):
        self._id = id
        self._stabilite = None
        self.stabilite = stabilite  # setter ile kontrol edilir
        self.tehlike_seviyesi = tehlike_seviyesi

    @property
    def id(self):
        return self._id

    @property
    def stabilite(self):
        return self._stabilite

    @stabilite.setter
    def stabilite(self, value: float):
        # kapsülleme: 0-100 aralığı zorunlu
        if value < 0:
            self._stabilite = 0.0
        elif value > 100:
            self._stabilite = 100.0
        else:
            self._stabilite = float(value)
        # Eğer stabilite 0 veya altına düşerse exception fırlatılmayacak burada;
        # stabilitenin düştüğü işlemler sırasında kontrol edip exception fırlatacağız.

    @abstractmethod
    def AnalizEt(self):
        pass

    def DurumBilgisi(self) -> str:
        return f"ID: {self.id} | Tür: {self.__class__.__name__} | Stabilite: {self.stabilite:.1f}% | Tehlike: {self.tehlike_seviyesi}"

# --- IKritik arayüzü (mixin) ---
class IKritik(ABC):
    @abstractmethod
    def AcilDurumSogutmasi(self):
        """Stabiliteyi +50 (maks 100) arttırır."""
        pass

# --- Somut sınıflar ---
class VeriPaketi(KuantumNesnesi):
    def __init__(self, id):
        super().__init__(id, stabilite=100.0, tehlike_seviyesi=1)

    def AnalizEt(self):
        # Stabilite 5 azalır
        self.stabilite = self.stabilite - 5
        print("Veri içeriği okundu.")
        if self.stabilite <= 0:
            raise KuantumCokusuException(self.id)

class KaranlikMadde(KuantumNesnesi, IKritik):
    def __init__(self, id):
        super().__init__(id, stabilite=80.0, tehlike_seviyesi=7)

    def AnalizEt(self):
        self.stabilite = self.stabilite - 15
        print("Karanlık madde analiz edildi.")
        if self.stabilite <= 0:
            raise KuantumCokusuException(self.id)

    def AcilDurumSogutmasi(self):
        self.stabilite = min(100.0, self.stabilite + 50)
        print(f"{self.id} için acil soğutma uygulandı. Yeni stabilite: {self.stabilite:.1f}%")

class AntiMadde(KuantumNesnesi, IKritik):
    def __init__(self, id):
        super().__init__(id, stabilite=60.0, tehlike_seviyesi=10)

    def AnalizEt(self):
        self.stabilite = self.stabilite - 25
        print("Evrenin dokusu titriyor...")
        if self.stabilite <= 0:
            raise KuantumCokusuException(self.id)

    def AcilDurumSogutmasi(self):
        self.stabilite = min(100.0, self.stabilite + 50)
        print(f"{self.id} için acil soğutma uygulandı. Yeni stabilite: {self.stabilite:.1f}%")

# --- Yardımcı fonksiyonlar ---
def yeni_nesne_uret(counter: int) -> KuantumNesnesi:
    tip = random.choice(['VeriPaketi', 'KaranlikMadde', 'AntiMadde'])
    id = f"{tip[:3].upper()}-{counter:03d}"
    if tip == 'VeriPaketi':
        return VeriPaketi(id)
    elif tip == 'KaranlikMadde':
        return KaranlikMadde(id)
    else:
        return AntiMadde(id)

def listele(env: List[KuantumNesnesi]):
    print("\n--- Envanter Durum Raporu ---")
    for nesne in env:
        print(nesne.DurumBilgisi())
    print("-----------------------------\n")

def bul(env: List[KuantumNesnesi], id: str):
    for nesne in env:
        if nesne.id == id:
            return nesne
    return None

# --- Main döngüsü ---
def main():
    env: List[KuantumNesnesi] = []
    counter = 1
    try:
        while True:
            print("""
\t\tKUANTUM AMBARI KONTROL PANELİ
\t\t1. Yeni Nesne Ekle
\t\t2. Tüm Envanteri Listele
\t\t3. Nesneyi Analiz Et (ID ile)
\t\t4. Acil Durum Soğutması Yap (sadece IKritik)
\t\t5. Çıkış
""")
            secim = input("Seçiminiz: ").strip()
            if secim == '1':
                nesne = yeni_nesne_uret(counter)
                env.append(nesne)
                print(f"Yeni nesne eklendi: {nesne.DurumBilgisi()}")
                counter += 1

            elif secim == '2':
                listele(env)

            elif secim == '3':
                id = input("Analiz edilecek nesne ID'si: ").strip()
                nesne = bul(env, id)
                if not nesne:
                    print("Böyle bir ID bulunamadı.")
                    continue
                try:
                    nesne.AnalizEt()
                    print(f"Analiz tamamlandı. Yeni stabilite: {nesne.stabilite:.1f}%")
                except KuantumCokusuException as e:
                    # Game Over: yakalanan exception ana try'da daha geniş olarak da yönetilebilir.
                    raise

            elif secim == '4':
                id = input("Soğutulacak nesne ID'si: ").strip()
                nesne = bul(env, id)
                if not nesne:
                    print("Böyle bir ID bulunamadı.")
                    continue
                if isinstance(nesne, IKritik):
                    nesne.AcilDurumSogutmasi()
                else:
                    print("Bu nesne soğutulamaz!")

            elif secim == '5':
                print("Çıkış yapılıyor. İyi çalışmalar.")
                break
            else:
                print("Geçersiz seçim. Tekrar deneyin.")
    except KuantumCokusuException as e:
        print("\n\nSİSTEM ÇÖKTÜ! TAHLİYE BAŞLATILIYOR...")
        print(str(e))
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nProgram kullanıcı tarafından sonlandırıldı.")
        sys.exit(0)

if __name__ == "__main__":
    main()

