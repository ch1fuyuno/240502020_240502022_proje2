import sqlite3
import os

DB_NAME = "netflix_clone.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Rol Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Rol (
        RolID INTEGER PRIMARY KEY AUTOINCREMENT,
        RolAdi TEXT NOT NULL
    )
    ''')

    # Kullanici Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Kullanici (
        KullaniciID INTEGER PRIMARY KEY AUTOINCREMENT,
        Ad TEXT NOT NULL,
        Soyad TEXT NOT NULL,
        Email TEXT NOT NULL UNIQUE,
        Sifre TEXT NOT NULL,
        DogumTarihi TEXT NOT NULL,
        Cinsiyet TEXT NOT NULL,
        Ulke TEXT NOT NULL,
        RolID INTEGER,
        AktifMi INTEGER DEFAULT 1,
        FOREIGN KEY(RolID) REFERENCES Rol(RolID)
    )
    ''')

    # Tur Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Tur (
        TurID INTEGER PRIMARY KEY AUTOINCREMENT,
        TurAdi TEXT NOT NULL
    )
    ''')

    # KullaniciTur Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS KullaniciTur (
        KullaniciID INTEGER,
        TurID INTEGER,
        PRIMARY KEY (KullaniciID, TurID),
        FOREIGN KEY(KullaniciID) REFERENCES Kullanici(KullaniciID),
        FOREIGN KEY(TurID) REFERENCES Tur(TurID)
    )
    ''')

    # Program Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Program (
        ProgramID INTEGER PRIMARY KEY AUTOINCREMENT,
        Adi TEXT NOT NULL,
        Tip TEXT NOT NULL,
        YayinYili INTEGER,
        Uzunluk INTEGER,
        OrtalamaPuan REAL DEFAULT 0.0,
        IzlenmeSayisi INTEGER DEFAULT 0,
        Aciklama TEXT
    )
    ''')

    # ProgramTur Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ProgramTur (
        ProgramID INTEGER,
        TurID INTEGER,
        PRIMARY KEY (ProgramID, TurID),
        FOREIGN KEY(ProgramID) REFERENCES Program(ProgramID),
        FOREIGN KEY(TurID) REFERENCES Tur(TurID)
    )
    ''')

    # Bolum Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Bolum (
        BolumID INTEGER PRIMARY KEY AUTOINCREMENT,
        ProgramID INTEGER,
        BolumNo INTEGER,
        Uzunluk INTEGER,
        FOREIGN KEY(ProgramID) REFERENCES Program(ProgramID)
    )
    ''')

    # Favori Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Favori (
        KullaniciID INTEGER,
        ProgramID INTEGER,
        PRIMARY KEY (KullaniciID, ProgramID),
        FOREIGN KEY(KullaniciID) REFERENCES Kullanici(KullaniciID),
        FOREIGN KEY(ProgramID) REFERENCES Program(ProgramID)
    )
    ''')

    # KullaniciProgram Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS KullaniciProgram (
        KullaniciID INTEGER,
        ProgramID INTEGER,
        VerilenPuan INTEGER,
        PRIMARY KEY (KullaniciID, ProgramID),
        FOREIGN KEY(KullaniciID) REFERENCES Kullanici(KullaniciID),
        FOREIGN KEY(ProgramID) REFERENCES Program(ProgramID)
    )
    ''')

    # IzlemeLog Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS IzlemeLog (
        LogID INTEGER PRIMARY KEY AUTOINCREMENT,
        KullaniciID INTEGER,
        ProgramID INTEGER,
        BolumID INTEGER,
        IzlemeSuresi INTEGER,
        Tarih TEXT,
        TamamlandiMi INTEGER DEFAULT 0,
        FOREIGN KEY(KullaniciID) REFERENCES Kullanici(KullaniciID),
        FOREIGN KEY(ProgramID) REFERENCES Program(ProgramID),
        FOREIGN KEY(BolumID) REFERENCES Bolum(BolumID)
    )
    ''')

    # OturumLog Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS OturumLog (
        LogID INTEGER PRIMARY KEY AUTOINCREMENT,
        KullaniciID INTEGER,
        GirisTarihi TEXT,
        FOREIGN KEY(KullaniciID) REFERENCES Kullanici(KullaniciID)
    )
    ''')

    conn.commit()
    conn.close()

def seed_data():
    conn = get_connection()
    cursor = conn.cursor()

    # Check if we already seeded
    cursor.execute("SELECT COUNT(*) FROM Rol")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    # 1. Rol ekleme
    cursor.execute("INSERT INTO Rol (RolAdi) VALUES ('Normal Kullanici')")
    cursor.execute("INSERT INTO Rol (RolAdi) VALUES ('Yonetici')")

    # Yönetici Hesabı
    cursor.execute("""
        INSERT INTO Kullanici (Ad, Soyad, Email, Sifre, DogumTarihi, Cinsiyet, Ulke, RolID) 
        VALUES ('Admin', 'User', 'admin@netflix.com', 'admin123', '1990-01-01', 'Erkek', 'Turkiye', 2)
    """)

    # 2. Tür Ekleme
    turler = ["Aksiyon", "Macera", "Bilim Kurgu", "Komedi", "Belgesel", "Dram", "Fantastik"]
    for t in turler:
        cursor.execute("INSERT INTO Tur (TurAdi) VALUES (?)", (t,))

    # 3. Programlar (Filmler)
    filmler = [
        ("Recep İvedik 6", "Film", 2019, 110, "Recep İvedik'in maceraları.", ["Komedi"]),
        ("Assassin's Creed", "Film", 2016, 115, "Geçmişin sırları.", ["Aksiyon", "Bilim Kurgu"]),
        ("Yüzüklerin Efendisi", "Film", 2001, 178, "Orta Dünya macerası.", ["Macera", "Fantastik"]),
        ("Maske", "Film", 1994, 101, "Yeşil maskeli adam.", ["Komedi", "Fantastik"]),
        ("Interstellar", "Film", 2014, 169, "Uzayda yolculuk.", ["Bilim Kurgu", "Dram"])
    ]

    for f in filmler:
        cursor.execute("INSERT INTO Program (Adi, Tip, YayinYili, Uzunluk, Aciklama, OrtalamaPuan, IzlenmeSayisi) VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (f[0], f[1], f[2], f[3], f[4], 8.5, 150))
        prog_id = cursor.lastrowid
        for t_adi in f[5]:
            cursor.execute("SELECT TurID FROM Tur WHERE TurAdi=?", (t_adi,))
            res = cursor.fetchone()
            if res:
                cursor.execute("INSERT INTO ProgramTur (ProgramID, TurID) VALUES (?, ?)", (prog_id, res[0]))

    # 4. Programlar (Diziler)
    diziler = [
        ("Diriliş Ertuğrul", "Dizi", 2014, 0, "Osmanlı'nın kuruluşu.", ["Aksiyon", "Dram"]),
        ("Stranger Things", "Dizi", 2016, 0, "Doğaüstü olaylar.", ["Bilim Kurgu", "Macera"]),
        ("The Originals", "Dizi", 2013, 0, "Vampirlerin kökeni.", ["Fantastik", "Dram"])
    ]

    for d in diziler:
        cursor.execute("INSERT INTO Program (Adi, Tip, YayinYili, Uzunluk, Aciklama, OrtalamaPuan, IzlenmeSayisi) VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (d[0], d[1], d[2], d[3], d[4], 9.0, 300))
        prog_id = cursor.lastrowid
        for t_adi in d[5]:
            cursor.execute("SELECT TurID FROM Tur WHERE TurAdi=?", (t_adi,))
            res = cursor.fetchone()
            if res:
                cursor.execute("INSERT INTO ProgramTur (ProgramID, TurID) VALUES (?, ?)", (prog_id, res[0]))
        
        # Dizilere 5'er bölüm ekleyelim
        for b in range(1, 6):
            cursor.execute("INSERT INTO Bolum (ProgramID, BolumNo, Uzunluk) VALUES (?, ?, ?)", (prog_id, b, 45))
            
        # Toplam uzunluk hesapla
        cursor.execute("UPDATE Program SET Uzunluk = ? WHERE ProgramID = ?", (5*45, prog_id))

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    seed_data()
    print("Veritabani ve baslangic verileri basariyla olusturuldu.")
