import sqlite3
from datetime import datetime
from database import get_connection

class DatabaseManager:
    @staticmethod
    def execute_query(query, params=()):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            conn.commit()
            return cursor
        except Exception as e:
            print("DB Hata:", e)
            conn.rollback()
            return None
        finally:
            # Sadece komut çalıştırır, bağlantıyı açık tutar
            pass

    @staticmethod
    def execute_select(query, params=()):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        result = cursor.fetchall()
        conn.close()
        return result

    @staticmethod
    def execute_insert_update(query, params=()):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            conn.commit()
            last_id = cursor.lastrowid
            return last_id
        except Exception as e:
            print("DB Hata:", e)
            conn.rollback()
            return None
        finally:
            conn.close()

class AuthManager:
    @staticmethod
    def login(email, password):
        query = "SELECT * FROM Kullanici WHERE Email = ? AND Sifre = ?"
        res = DatabaseManager.execute_select(query, (email, password))
        if res:
            kullanici_id = res[0][0]
            rol_id = res[0][8]
            aktif_mi = res[0][9]
            if not aktif_mi:
                return False, "Hesabınız pasif hale getirilmiştir."
            
            # Sisteme giriş yapıldığını OturumLog tablosuna kaydeder
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            DatabaseManager.execute_insert_update(
                "INSERT INTO OturumLog (KullaniciID, GirisTarihi) VALUES (?, ?)", 
                (kullanici_id, now)
            )

            if rol_id == 1:
                return True, NormalUser(*res[0])
            else:
                return True, AdminUser(*res[0])
        return False, "E-mail veya şifre hatalı."

    @staticmethod
    def check_email_exists(email):
        res = DatabaseManager.execute_select("SELECT * FROM Kullanici WHERE Email = ?", (email,))
        return len(res) > 0

    @staticmethod
    def register(ad, soyad, email, sifre, dogum_tarihi, cinsiyet, ulke, tur_idler):
        if AuthManager.check_email_exists(email):
            return False, "Bu e-mail adresi zaten kayıtlı."
        
        query = """INSERT INTO Kullanici (Ad, Soyad, Email, Sifre, DogumTarihi, Cinsiyet, Ulke, RolID) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, 1)"""
        k_id = DatabaseManager.execute_insert_update(query, (ad, soyad, email, sifre, dogum_tarihi, cinsiyet, ulke))
        if k_id:
            for t_id in tur_idler:
                DatabaseManager.execute_insert_update("INSERT INTO KullaniciTur (KullaniciID, TurID) VALUES (?, ?)", (k_id, t_id))
            return True, "Kayıt başarılı."
        return False, "Kayıt sırasında bir hata oluştu."

class User:
    def __init__(self, k_id, ad, soyad, email, sifre, dt, cinsiyet, ulke, rol_id, aktif_mi):
        self.k_id = k_id
        self.ad = ad
        self.soyad = soyad
        self.email = email
        self.sifre = sifre
        self.dt = dt
        self.cinsiyet = cinsiyet
        self.ulke = ulke
        self.rol_id = rol_id
        self.aktif_mi = aktif_mi

    def update_password(self, new_password):
        res = DatabaseManager.execute_insert_update("UPDATE Kullanici SET Sifre = ? WHERE KullaniciID = ?", (new_password, self.k_id))
        if res is not None:
            self.sifre = new_password
            return True
        return False
        
    def get_stats(self):
        res = DatabaseManager.execute_select("SELECT SUM(IzlemeSuresi), COUNT(DISTINCT ProgramID) FROM IzlemeLog WHERE KullaniciID=?", (self.k_id,))
        puan_res = DatabaseManager.execute_select("SELECT AVG(VerilenPuan) FROM KullaniciProgram WHERE KullaniciID=?", (self.k_id,))
        toplam_sure = res[0][0] or 0
        izlenen_sayisi = res[0][1] or 0
        ortalama_puan = puan_res[0][0] or 0.0
        return {"toplam_sure": toplam_sure, "izlenen_sayisi": izlenen_sayisi, "ortalama_puan": round(ortalama_puan, 2)}

class NormalUser(User):
    def get_favorites(self):
        query = """
            SELECT P.ProgramID, P.Adi, P.Tip, P.OrtalamaPuan 
            FROM Favori F
            JOIN Program P ON F.ProgramID = P.ProgramID
            WHERE F.KullaniciID = ?
        """
        return DatabaseManager.execute_select(query, (self.k_id,))

    def add_favorite(self, program_id):
        exist = DatabaseManager.execute_select("SELECT * FROM Favori WHERE KullaniciID=? AND ProgramID=?", (self.k_id, program_id))
        if exist:
            return False, "Bu içerik zaten favorilerinizde ekli."
        DatabaseManager.execute_insert_update("INSERT INTO Favori (KullaniciID, ProgramID) VALUES (?, ?)", (self.k_id, program_id))
        return True, "Favorilere eklendi."

    def remove_favorite(self, program_id):
        exist = DatabaseManager.execute_select("SELECT * FROM Favori WHERE KullaniciID=? AND ProgramID=?", (self.k_id, program_id))
        if not exist:
            return False, "Bu içerik zaten favorilerinizde değil."
        DatabaseManager.execute_insert_update("DELETE FROM Favori WHERE KullaniciID = ? AND ProgramID = ?", (self.k_id, program_id))
        return True, "Favorilerden çıkarıldı."

    def get_history(self):
        query = """
            SELECT P.Adi, L.Tarih, B.BolumNo, L.IzlemeSuresi, L.TamamlandiMi,
                   (SELECT VerilenPuan FROM KullaniciProgram KP WHERE KP.KullaniciID=L.KullaniciID AND KP.ProgramID=P.ProgramID) as Puan
            FROM IzlemeLog L
            JOIN Program P ON L.ProgramID = P.ProgramID
            LEFT JOIN Bolum B ON L.BolumID = B.BolumID
            WHERE L.KullaniciID = ?
            ORDER BY L.Tarih DESC
        """
        return DatabaseManager.execute_select(query, (self.k_id,))

class AdminUser(User):
    def get_all_users(self):
        return DatabaseManager.execute_select("SELECT * FROM Kullanici WHERE RolID = 1")

    def ban_user(self, k_id):
        DatabaseManager.execute_insert_update("UPDATE Kullanici SET AktifMi = 0 WHERE KullaniciID = ?", (k_id,))

    def activate_user(self, k_id):
        DatabaseManager.execute_insert_update("UPDATE Kullanici SET AktifMi = 1 WHERE KullaniciID = ?", (k_id,))

    def delete_program(self, program_id):
        DatabaseManager.execute_insert_update("DELETE FROM ProgramTur WHERE ProgramID = ?", (program_id,))
        DatabaseManager.execute_insert_update("DELETE FROM Bolum WHERE ProgramID = ?", (program_id,))
        DatabaseManager.execute_insert_update("DELETE FROM Program WHERE ProgramID = ?", (program_id,))

class ContentManager:
    @staticmethod
    def get_all_programs():
        return DatabaseManager.execute_select("SELECT * FROM Program")

    @staticmethod
    def search_programs(keyword="", tip="", tur_id=None):
        query = "SELECT DISTINCT P.* FROM Program P"
        params = []
        if tur_id:
            query += " JOIN ProgramTur PT ON P.ProgramID = PT.ProgramID"
            
        conditions = []
        if keyword:
            conditions.append("P.Adi LIKE ?")
            params.append(f"%{keyword}%")
        if tip:
            conditions.append("P.Tip = ?")
            params.append(tip)
        if tur_id:
            conditions.append("PT.TurID = ?")
            params.append(tur_id)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)
            
        return DatabaseManager.execute_select(query, tuple(params))

    @staticmethod
    def get_program_details(program_id):
        prog = DatabaseManager.execute_select("SELECT * FROM Program WHERE ProgramID = ?", (program_id,))
        turs = DatabaseManager.execute_select("SELECT T.TurAdi FROM Tur T JOIN ProgramTur PT ON T.TurID = PT.TurID WHERE PT.ProgramID = ?", (program_id,))
        bolums = DatabaseManager.execute_select("SELECT * FROM Bolum WHERE ProgramID = ? ORDER BY BolumNo", (program_id,))
        return {"program": prog[0] if prog else None, "turler": [t[0] for t in turs], "bolumler": bolums}

    @staticmethod
    def get_all_genres():
        return DatabaseManager.execute_select("SELECT * FROM Tur")

    @staticmethod
    def add_genre(ad):
        return DatabaseManager.execute_insert_update("INSERT INTO Tur (TurAdi) VALUES (?)", (ad,))

    @staticmethod
    def delete_genre(tur_id):
        # Kontrol
        cnt = DatabaseManager.execute_select("SELECT COUNT(*) FROM ProgramTur WHERE TurID = ?", (tur_id,))
        if cnt[0][0] > 0:
            return False, "Bu türe bağlı içerikler var, silinemez."
        DatabaseManager.execute_insert_update("DELETE FROM Tur WHERE TurID = ?", (tur_id,))
        return True, "Tür silindi."

    @staticmethod
    def get_recommendations(user_id):
        # Kullanıcının favori türlerine göre en yüksek puanlı 2'şer içerik (Toplam 6)
        fav_turler = DatabaseManager.execute_select("SELECT TurID FROM KullaniciTur WHERE KullaniciID = ?", (user_id,))
        recommendations = []
        for (tid,) in fav_turler:
            query = """
                SELECT P.* FROM Program P
                JOIN ProgramTur PT ON P.ProgramID = PT.ProgramID
                WHERE PT.TurID = ?
                ORDER BY P.OrtalamaPuan DESC
                LIMIT 2
            """
            res = DatabaseManager.execute_select(query, (tid,))
            for r in res:
                if r not in recommendations:
                    recommendations.append(r)
        
        # Eğer 6'dan azsa en çok izlenenlerden tamamla
        if len(recommendations) < 6:
            rem = 6 - len(recommendations)
            existing_ids = [r[0] for r in recommendations]
            placeholders = ",".join(["?"] * len(existing_ids))
            if existing_ids:
                q2 = f"SELECT * FROM Program WHERE ProgramID NOT IN ({placeholders}) ORDER BY IzlenmeSayisi DESC LIMIT ?"
                params = tuple(existing_ids + [rem])
            else:
                q2 = "SELECT * FROM Program ORDER BY IzlenmeSayisi DESC LIMIT ?"
                params = (rem,)
            res2 = DatabaseManager.execute_select(q2, params)
            recommendations.extend(res2)

        return recommendations[:6]

    @staticmethod
    def log_watch(kullanici_id, program_id, bolum_id, sure, tamamlandi_mi):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Daha önce izlenmiş mi diye kontrol edilir (Kaldığı yeri güncellemek için)
        exist = DatabaseManager.execute_select("SELECT LogID FROM IzlemeLog WHERE KullaniciID=? AND ProgramID=? AND BolumID=?", (kullanici_id, program_id, bolum_id))
        if exist:
            DatabaseManager.execute_insert_update("UPDATE IzlemeLog SET IzlemeSuresi=?, Tarih=?, TamamlandiMi=? WHERE LogID=?", (sure, now, tamamlandi_mi, exist[0][0]))
        else:
            DatabaseManager.execute_insert_update(
                "INSERT INTO IzlemeLog (KullaniciID, ProgramID, BolumID, IzlemeSuresi, Tarih, TamamlandiMi) VALUES (?, ?, ?, ?, ?, ?)",
                (kullanici_id, program_id, bolum_id, sure, now, tamamlandi_mi)
            )
        
        # İçeriğin toplam izlenme sayısını 1 artırır
        DatabaseManager.execute_insert_update("UPDATE Program SET IzlenmeSayisi = IzlenmeSayisi + 1 WHERE ProgramID=?", (program_id,))

    @staticmethod
    def check_resume(kullanici_id, program_id, bolum_id=None):
        if bolum_id:
            query = """
                SELECT L.BolumID, B.BolumNo, L.IzlemeSuresi, L.TamamlandiMi 
                FROM IzlemeLog L
                LEFT JOIN Bolum B ON L.BolumID = B.BolumID
                WHERE L.KullaniciID=? AND L.ProgramID=? AND L.BolumID=?
                ORDER BY L.Tarih DESC LIMIT 1
            """
            res = DatabaseManager.execute_select(query, (kullanici_id, program_id, bolum_id))
        else:
            query = """
                SELECT L.BolumID, B.BolumNo, L.IzlemeSuresi, L.TamamlandiMi 
                FROM IzlemeLog L
                LEFT JOIN Bolum B ON L.BolumID = B.BolumID
                WHERE L.KullaniciID=? AND L.ProgramID=? AND L.BolumID IS NULL
                ORDER BY L.Tarih DESC LIMIT 1
            """
            res = DatabaseManager.execute_select(query, (kullanici_id, program_id))
            
        if res and res[0][3] == 0: # Eğer bölüm tamamen bitirilmediyse kaldığı yeri döndür
            return res[0]
        return None

    @staticmethod
    def rate_program(kullanici_id, program_id, puan):
        # Sadece izlenenlere mi? Kontrol et
        izlemis_mi = DatabaseManager.execute_select("SELECT COUNT(*) FROM IzlemeLog WHERE KullaniciID=? AND ProgramID=?", (kullanici_id, program_id))
        if izlemis_mi[0][0] == 0:
            return False, "Sadece izlediğiniz içeriklere puan verebilirsiniz."

        var_mi = DatabaseManager.execute_select("SELECT * FROM KullaniciProgram WHERE KullaniciID=? AND ProgramID=?", (kullanici_id, program_id))
        if var_mi:
            DatabaseManager.execute_insert_update("UPDATE KullaniciProgram SET VerilenPuan=? WHERE KullaniciID=? AND ProgramID=?", (puan, kullanici_id, program_id))
        else:
            DatabaseManager.execute_insert_update("INSERT INTO KullaniciProgram (KullaniciID, ProgramID, VerilenPuan) VALUES (?, ?, ?)", (kullanici_id, program_id, puan))

        # Verilen yeni puana göre içeriğin genel puan ortalamasını hesaplar ve günceller
        avg = DatabaseManager.execute_select("SELECT AVG(VerilenPuan) FROM KullaniciProgram WHERE ProgramID=?", (program_id,))
        DatabaseManager.execute_insert_update("UPDATE Program SET OrtalamaPuan=? WHERE ProgramID=?", (round(avg[0][0],1), program_id))
        return True, "Puan başarıyla kaydedildi."
