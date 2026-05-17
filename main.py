import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from business_logic import AuthManager, ContentManager, NormalUser, AdminUser
from datetime import datetime

BG_COLOR = "#141414"
FG_COLOR = "#FFFFFF"
BTN_COLOR = "#E50914" # Netflix Red
ENTRY_BG = "#333333"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Netflix Clone")
        self.geometry("900x600")
        self.configure(bg=BG_COLOR)
        
        self.current_user = None
        self.frames = {}
        
        # Arayüzün genel renk ve stil (tema) ayarlarının yapıldığı kısım
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background=BG_COLOR)
        style.configure("TLabel", background=BG_COLOR, foreground=FG_COLOR, font=("Arial", 11))
        style.configure("TButton", background=BTN_COLOR, foreground=FG_COLOR, font=("Arial", 10, "bold"), borderwidth=0)
        style.map("TButton", background=[("active", "#b20710")])
        style.configure("TEntry", fieldbackground=ENTRY_BG, foreground=FG_COLOR, borderwidth=0)
        style.configure("Title.TLabel", font=("Arial", 24, "bold"), foreground=BTN_COLOR)
        
        self.show_frame("LoginFrame")

    def show_frame(self, frame_name, *args, **kwargs):
        # Destroy current frame if exists
        for widget in self.winfo_children():
            widget.destroy()
            
        frame_class = globals().get(frame_name)
        if frame_class:
            frame = frame_class(self, *args, **kwargs)
            frame.pack(fill="both", expand=True)

class LoginFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        lbl_title = ttk.Label(self, text="NETFLIX CLONE", style="Title.TLabel")
        lbl_title.pack(pady=40)
        
        frm_form = ttk.Frame(self)
        frm_form.pack(pady=20)
        
        ttk.Label(frm_form, text="E-mail:").grid(row=0, column=0, pady=10, padx=10, sticky="e")
        self.ent_email = ttk.Entry(frm_form, width=30)
        self.ent_email.grid(row=0, column=1, pady=10, padx=10)
        
        ttk.Label(frm_form, text="Şifre:").grid(row=1, column=0, pady=10, padx=10, sticky="e")
        self.ent_sifre = ttk.Entry(frm_form, width=30, show="*")
        self.ent_sifre.grid(row=1, column=1, pady=10, padx=10)
        
        btn_login = ttk.Button(self, text="Giriş Yap", command=self.login)
        btn_login.pack(pady=10)
        
        btn_register = ttk.Button(self, text="Kayıt Ol", command=lambda: parent.show_frame("RegisterFrame"))
        btn_register.pack(pady=5)
        
        lbl_note = ttk.Label(self, text="Test Yönetici Girişi -> E-mail: admin@netflix.com | Şifre: admin123", foreground="gray", font=("Arial", 9))
        lbl_note.pack(side="bottom", pady=20)

    def login(self):
        email = self.ent_email.get().strip()
        sifre = self.ent_sifre.get().strip()
        
        if not email or not sifre:
            messagebox.showwarning("Uyarı", "Lütfen boş alan bırakmayınız.")
            return
            
        success, res = AuthManager.login(email, sifre)
        if success:
            self.parent.current_user = res
            if isinstance(res, NormalUser):
                self.parent.show_frame("HomeFrame")
            else:
                self.parent.show_frame("AdminFrame")
        else:
            messagebox.showerror("Hata", res)

class RegisterFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        lbl_title = ttk.Label(self, text="KAYIT OL", style="Title.TLabel")
        lbl_title.pack(pady=20)
        
        # Grid layout for form
        f = ttk.Frame(self)
        f.pack(pady=10)
        
        ttk.Label(f, text="Ad:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.ent_ad = ttk.Entry(f)
        self.ent_ad.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(f, text="Soyad:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.ent_soyad = ttk.Entry(f)
        self.ent_soyad.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(f, text="E-mail:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.ent_email = ttk.Entry(f)
        self.ent_email.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(f, text="Şifre:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.ent_sifre = ttk.Entry(f, show="*")
        self.ent_sifre.grid(row=3, column=1, padx=5, pady=5)
        
        ttk.Label(f, text="Şifre Tekrar:").grid(row=4, column=0, padx=5, pady=5, sticky="e")
        self.ent_sifre2 = ttk.Entry(f, show="*")
        self.ent_sifre2.grid(row=4, column=1, padx=5, pady=5)
        
        ttk.Label(f, text="D.Tarihi:").grid(row=5, column=0, padx=5, pady=5, sticky="e")
        dt_f = ttk.Frame(f)
        dt_f.grid(row=5, column=1, sticky="w")
        
        self.gun_var = tk.StringVar()
        self.ay_var = tk.StringVar()
        self.yil_var = tk.StringVar()
        
        gunler = [f"{i:02d}" for i in range(1, 32)]
        aylar = [f"{i:02d}" for i in range(1, 13)]
        yillar = [str(i) for i in range(datetime.now().year, 1900, -1)]
        
        ttk.Combobox(dt_f, textvariable=self.gun_var, values=gunler, width=3, state="readonly").pack(side="left", padx=2)
        ttk.Combobox(dt_f, textvariable=self.ay_var, values=aylar, width=3, state="readonly").pack(side="left", padx=2)
        ttk.Combobox(dt_f, textvariable=self.yil_var, values=yillar, width=5, state="readonly").pack(side="left", padx=2)
        
        ttk.Label(f, text="Cinsiyet:").grid(row=6, column=0, padx=5, pady=5, sticky="e")
        self.cinsiyet_var = tk.StringVar(value="Kadın")
        ttk.Combobox(f, textvariable=self.cinsiyet_var, values=["Kadın", "Erkek", "Diğer"], state="readonly").grid(row=6, column=1)
        
        ttk.Label(f, text="Ülke:").grid(row=7, column=0, padx=5, pady=5, sticky="e")
        self.ent_ulke = ttk.Entry(f)
        self.ent_ulke.grid(row=7, column=1, padx=5, pady=5)
        
        ttk.Label(f, text="Favori Türler (3 tane seçiniz):").grid(row=8, column=0, columnspan=2, pady=(15,5))
        
        self.turler = ContentManager.get_all_genres()
        self.tur_vars = {}
        tf = ttk.Frame(f)
        tf.grid(row=9, column=0, columnspan=2)
        
        row_idx, col_idx = 0, 0
        for tid, tname in self.turler:
            var = tk.BooleanVar()
            self.tur_vars[tid] = var
            cb = tk.Checkbutton(tf, text=tname, variable=var, bg=BG_COLOR, fg=FG_COLOR, selectcolor=ENTRY_BG)
            cb.grid(row=row_idx, column=col_idx, sticky="w", padx=5)
            col_idx += 1
            if col_idx > 2:
                col_idx = 0
                row_idx += 1
        
        btn_reg = ttk.Button(self, text="Kayıt Ol", command=self.register)
        btn_reg.pack(pady=10)
        
        btn_back = ttk.Button(self, text="Geri", command=lambda: parent.show_frame("LoginFrame"))
        btn_back.pack(pady=5)

    def register(self):
        ad = self.ent_ad.get().strip()
        soyad = self.ent_soyad.get().strip()
        email = self.ent_email.get().strip()
        sifre = self.ent_sifre.get()
        sifre2 = self.ent_sifre2.get()
        
        gun = self.gun_var.get()
        ay = self.ay_var.get()
        yil = self.yil_var.get()
        dt = ""
        if gun and ay and yil:
            dt = f"{yil}-{ay}-{gun}"
            
        cins = self.cinsiyet_var.get()
        ulke = self.ent_ulke.get().strip()
        
        if not all([ad, soyad, email, sifre, sifre2, dt, ulke]):
            messagebox.showerror("Hata", "Lütfen tüm alanları doldurunuz.")
            return
            
        if "@" not in email or "." not in email:
            messagebox.showerror("Hata", "Geçersiz E-mail formatı.")
            return
            
        if sifre != sifre2:
            messagebox.showerror("Hata", "Şifreler uyuşmuyor.")
            return
            
        if len(sifre) < 6:
            messagebox.showerror("Hata", "Şifre en az 6 karakter olmalıdır.")
            return
            
        try:
            date_obj = datetime.strptime(dt, "%Y-%m-%d")
            if date_obj > datetime.now():
                messagebox.showerror("Hata", "Doğum tarihi bugünden büyük olamaz.")
                return
        except ValueError:
            messagebox.showerror("Hata", "Doğum tarihi formatı YYYY-AA-GG olmalıdır.")
            return
            
        secilen_turler = [tid for tid, var in self.tur_vars.items() if var.get()]
        if len(secilen_turler) != 3:
            messagebox.showerror("Hata", "Lütfen tam olarak 3 farklı tür seçiniz.")
            return
            
        suc, msg = AuthManager.register(ad, soyad, email, sifre, dt, cins, ulke, secilen_turler)
        if suc:
            messagebox.showinfo("Başarılı", msg)
            self.parent.show_frame("LoginFrame")
        else:
            messagebox.showerror("Hata", msg)

class HomeFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        nav_f = ttk.Frame(self)
        nav_f.pack(fill="x", pady=10, padx=10)
        
        ttk.Label(nav_f, text=f"Hoş Geldin, {self.parent.current_user.ad}", style="Title.TLabel", font=("Arial", 16, "bold")).pack(side="left")
        
        ttk.Button(nav_f, text="Çıkış Yap", command=lambda: parent.show_frame("LoginFrame")).pack(side="right", padx=5)
        ttk.Button(nav_f, text="Profil", command=lambda: parent.show_frame("ProfileFrame")).pack(side="right", padx=5)
        ttk.Button(nav_f, text="İzleme Geçmişi", command=lambda: parent.show_frame("HistoryFrame")).pack(side="right", padx=5)
        ttk.Button(nav_f, text="Favoriler", command=lambda: parent.show_frame("FavoritesFrame")).pack(side="right", padx=5)
        
        # Kullanıcının seçtiği favori türlere göre kişiselleştirilmiş film/dizi önerilerinin getirildiği kısım
        rec_f = ttk.Frame(self)
        rec_f.pack(fill="x", pady=10, padx=10)
        ttk.Label(rec_f, text="Sizin İçin Önerilenler", font=("Arial", 14, "bold")).pack(anchor="w")
        
        recs = ContentManager.get_recommendations(self.parent.current_user.k_id)
        rf_list = ttk.Frame(rec_f)
        rf_list.pack(fill="x")
        
        for p in recs:
            btn = tk.Button(rf_list, text=f"{p[1]}\n({p[5]} Puan)", bg=ENTRY_BG, fg=FG_COLOR, 
                            command=lambda pid=p[0]: self.parent.show_frame("DetailFrame", pid))
            btn.pack(side="left", padx=5, pady=5)
            
        # Kullanıcının içerik arayabileceği ve türüne göre filtreleyebileceği üst panel
        sf_f = ttk.Frame(self)
        sf_f.pack(fill="x", pady=10, padx=10)
        
        ttk.Label(sf_f, text="Ara:").pack(side="left", padx=5)
        self.ent_search = ttk.Entry(sf_f)
        self.ent_search.pack(side="left", padx=5)
        
        ttk.Label(sf_f, text="Tip:").pack(side="left", padx=5)
        self.tip_var = tk.StringVar(value="")
        ttk.Combobox(sf_f, textvariable=self.tip_var, values=["", "Film", "Dizi"], state="readonly", width=10).pack(side="left", padx=5)
        
        ttk.Label(sf_f, text="Tür:").pack(side="left", padx=5)
        self.tur_var = tk.StringVar()
        turler = ContentManager.get_all_genres()
        self.tur_dict = {t[1]: t[0] for t in turler}
        ttk.Combobox(sf_f, textvariable=self.tur_var, values=[""] + list(self.tur_dict.keys()), state="readonly", width=15).pack(side="left", padx=5)
        
        ttk.Button(sf_f, text="Filtrele", command=self.load_programs).pack(side="left", padx=10)
        
        # Tüm film ve dizilerin gösterildiği tablo (Treeview) kısmı
        list_f = ttk.Frame(self)
        list_f.pack(fill="both", expand=True, padx=10, pady=10)
        
        columns = ("ID", "Ad", "Tip", "Puan", "İzlenme")
        self.tree = ttk.Treeview(list_f, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            if col == "ID":
                self.tree.column(col, width=0, stretch=tk.NO)
            else:
                self.tree.column(col, width=100)
        self.tree.pack(fill="both", expand=True, side="left")
        
        scrollbar = ttk.Scrollbar(list_f, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.bind("<Double-1>", self.on_double_click)
        
        self.load_programs()

    def load_programs(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        keyword = self.ent_search.get()
        tip = self.tip_var.get()
        tur_isim = self.tur_var.get()
        tur_id = self.tur_dict.get(tur_isim) if tur_isim else None
        
        progs = ContentManager.search_programs(keyword, tip, tur_id)
        for p in progs:
            self.tree.insert("", "end", values=(p[0], p[1], p[2], p[5], p[6]))

    def on_double_click(self, event):
        item = self.tree.selection()
        if item:
            pid = self.tree.item(item[0], "values")[0]
            self.parent.show_frame("DetailFrame", int(pid))

class DetailFrame(ttk.Frame):
    def __init__(self, parent, program_id):
        super().__init__(parent)
        self.parent = parent
        self.program_id = program_id
        
        btn_back = ttk.Button(self, text="Geri Dön", command=lambda: parent.show_frame("HomeFrame"))
        btn_back.pack(anchor="nw", pady=5, padx=5)
        
        details = ContentManager.get_program_details(program_id)
        prog = details["program"]
        if not prog:
            ttk.Label(self, text="Program bulunamadı.").pack()
            return
            
        ttk.Label(self, text=prog[1], style="Title.TLabel").pack(pady=10)
        
        info = f"Tip: {prog[2]} | Yayın Yılı: {prog[3]} | Uzunluk: {prog[4]} dk | Puan: {prog[5]} | İzlenme: {prog[6]}"
        ttk.Label(self, text=info, font=("Arial", 12, "bold")).pack(pady=5)
        
        ttk.Label(self, text=f"Türler: {', '.join(details['turler'])}").pack(pady=5)
        
        ttk.Label(self, text="Açıklama:", font=("Arial", 11, "bold")).pack(pady=(10,0))
        ttk.Label(self, text=prog[7], wraplength=700, justify="center").pack(pady=5)
        
        # Watch / Fav options
        f_opts = ttk.Frame(self)
        f_opts.pack(pady=20)
        
        ttk.Button(f_opts, text="Favorilere Ekle", command=self.add_fav).pack(side="left", padx=10)
        ttk.Button(f_opts, text="Favorilerden Çıkar", command=self.remove_fav).pack(side="left", padx=10)
        
        self.btn_izle = ttk.Button(f_opts, text="İzle", command=self.watch_selected)
        
        self.b_dict = {}
        if prog[2] == "Dizi":
            ttk.Label(f_opts, text="Bölüm Seç:").pack(side="left", padx=5)
            self.bolum_var = tk.StringVar()
            self.b_dict = {f"Bölüm {b[2]}": b[0] for b in details["bolumler"]}
            
            cb = ttk.Combobox(f_opts, textvariable=self.bolum_var, values=list(self.b_dict.keys()), state="readonly")
            cb.pack(side="left", padx=5)
            if self.b_dict:
                self.bolum_var.set(list(self.b_dict.keys())[0])
            else:
                self.bolum_var.set("")
            
            cb.bind("<<ComboboxSelected>>", lambda e: self.update_resume_status())
            
        self.btn_izle.pack(side="left", padx=10)
        self.update_resume_status()

    def update_resume_status(self):
        bolum_id = None
        if self.b_dict and hasattr(self, 'bolum_var') and self.bolum_var.get():
            bolum_id = self.b_dict.get(self.bolum_var.get())
            
        resume_data = ContentManager.check_resume(self.parent.current_user.k_id, self.program_id, bolum_id)
        if resume_data:
            self.baslangic = resume_data[2]
            self.btn_izle.config(text=f"Devam Et ({self.baslangic}. dk)")
        else:
            self.baslangic = 0
            self.btn_izle.config(text="İzle")

    def watch_selected(self):
        bolum_id = None
        if self.b_dict and hasattr(self, 'bolum_var') and self.bolum_var.get():
            bolum_id = self.b_dict.get(self.bolum_var.get())
        self.watch(bolum_id, self.baslangic)

    def add_fav(self):
        suc, msg = self.parent.current_user.add_favorite(self.program_id)
        if suc:
            messagebox.showinfo("Başarılı", msg)
        else:
            messagebox.showwarning("Uyarı", msg)

    def remove_fav(self):
        suc, msg = self.parent.current_user.remove_favorite(self.program_id)
        if suc:
            messagebox.showinfo("Başarılı", msg)
        else:
            messagebox.showwarning("Uyarı", msg)

    def watch(self, bolum_id, baslangic_suresi):
        self.parent.show_frame("WatchFrame", self.program_id, bolum_id, baslangic_suresi)

class WatchFrame(ttk.Frame):
    def __init__(self, parent, program_id, bolum_id, baslangic_suresi):
        super().__init__(parent)
        self.parent = parent
        self.program_id = program_id
        self.bolum_id = bolum_id
        
        details = ContentManager.get_program_details(program_id)
        prog = details["program"]
        
        lbl_title = ttk.Label(self, text=f"{prog[1]} İzleniyor...", style="Title.TLabel")
        lbl_title.pack(pady=20)
        
        if bolum_id:
            b_no = [b[2] for b in details["bolumler"] if b[0] == bolum_id]
            b_txt = b_no[0] if b_no else "?"
            ttk.Label(self, text=f"Bölüm: {b_txt}", font=("Arial", 14)).pack()
            
        ttk.Label(self, text=f"Kaldığınız Süre: {baslangic_suresi} dk", foreground="yellow").pack(pady=10)
        
        f_input = ttk.Frame(self)
        f_input.pack(pady=20)
        
        # Film veya dizinin (bölüm bazlı) toplam süresini hesaplayan kısım
        self.max_sure = prog[4]
        if bolum_id:
            b_len = [b[3] for b in details["bolumler"] if b[0] == bolum_id]
            if b_len:
                self.max_sure = b_len[0]
                
        ttk.Label(f_input, text="Kaçıncı dakikada kaldınız?").grid(row=0, column=0, padx=5)
        
        self.sure_var = tk.DoubleVar(value=baslangic_suresi)
        scale_f = ttk.Frame(f_input)
        scale_f.grid(row=0, column=1, padx=5)
        
        self.scale_sure = ttk.Scale(scale_f, from_=0, to=self.max_sure, orient="horizontal", variable=self.sure_var, length=200, command=self.update_lbl)
        self.scale_sure.pack(side="left")
        
        self.lbl_sure_val = ttk.Label(scale_f, text=f"{int(baslangic_suresi)} / {self.max_sure} dk")
        self.lbl_sure_val.pack(side="left", padx=5)
        
        ttk.Button(f_input, text="Kaydet ve Çık", command=self.save_and_exit).grid(row=2, column=0, columnspan=2, pady=10)
        
        f_rate = ttk.Frame(self)
        f_rate.pack(pady=20)
        ttk.Label(f_rate, text="Puan Ver (1-10):").pack(side="left", padx=5)
        self.ent_puan = ttk.Entry(f_rate, width=5)
        self.ent_puan.pack(side="left", padx=5)
        ttk.Button(f_rate, text="Puanı Kaydet", command=self.rate_prog).pack(side="left", padx=5)
        
    def update_lbl(self, val):
        self.lbl_sure_val.config(text=f"{int(float(val))} / {self.max_sure} dk")

    def save_and_exit(self):
        sure = int(self.sure_var.get())
        tamam = 1 if sure >= self.max_sure * 0.95 else 0
        ContentManager.log_watch(self.parent.current_user.k_id, self.program_id, self.bolum_id, sure, tamam)
        messagebox.showinfo("Başarılı", "İzleme durumu kaydedildi.")
        self.parent.show_frame("DetailFrame", self.program_id)

    def rate_prog(self):
        try:
            p = int(self.ent_puan.get())
            if p < 1 or p > 10:
                raise ValueError
        except:
            messagebox.showerror("Hata", "Lütfen 1 ile 10 arasında geçerli bir sayı giriniz.")
            return
            
        suc, msg = ContentManager.rate_program(self.parent.current_user.k_id, self.program_id, p)
        if suc:
            messagebox.showinfo("Başarılı", msg)
        else:
            messagebox.showerror("Hata", msg)

class ProfileFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        def go_back():
            from business_logic import AdminUser
            if isinstance(self.parent.current_user, AdminUser):
                self.parent.show_frame("AdminFrame")
            else:
                self.parent.show_frame("HomeFrame")
                
        btn_back = ttk.Button(self, text="Geri Dön", command=go_back)
        btn_back.pack(anchor="nw", pady=5, padx=5)
        
        ttk.Label(self, text="PROFİLİM", style="Title.TLabel").pack(pady=10)
        
        user = self.parent.current_user
        stats = user.get_stats()
        
        info = f"""
Ad: {user.ad}
Soyad: {user.soyad}
Email: {user.email}
Doğum Tarihi: {user.dt}
Ülke: {user.ulke}

Toplam İzleme Süresi: {stats['toplam_sure']} dk
İzlenen İçerik Sayısı: {stats['izlenen_sayisi']}
Verilen Ortalama Puan: {stats['ortalama_puan']}
        """
        ttk.Label(self, text=info, font=("Arial", 12)).pack(pady=10)
        
        f_pw = ttk.Frame(self)
        f_pw.pack(pady=20)
        ttk.Label(f_pw, text="Yeni Şifre:").grid(row=0, column=0, padx=5)
        self.ent_pw = ttk.Entry(f_pw, show="*")
        self.ent_pw.grid(row=0, column=1, padx=5)
        ttk.Button(f_pw, text="Şifreyi Güncelle", command=self.update_pw).grid(row=0, column=2, padx=5)
        
    def update_pw(self):
        npw = self.ent_pw.get()
        if len(npw) < 6:
            messagebox.showerror("Hata", "Şifre en az 6 karakter olmalıdır.")
            return
        if self.parent.current_user.update_password(npw):
            messagebox.showinfo("Başarılı", "Şifre güncellendi.")
            self.ent_pw.delete(0, tk.END)

class FavoritesFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        btn_back = ttk.Button(self, text="Ana Sayfa", command=lambda: parent.show_frame("HomeFrame"))
        btn_back.pack(anchor="nw", pady=5, padx=5)
        
        ttk.Label(self, text="FAVORİLERİM", style="Title.TLabel").pack(pady=10)
        
        cols = ("ID", "Ad", "Tip", "Puan")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            if c == "ID":
                self.tree.column(c, width=0, stretch=tk.NO)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)
        
        favs = self.parent.current_user.get_favorites()
        for f in favs:
            self.tree.insert("", "end", values=f)
            
        self.tree.bind("<Double-1>", self.on_dc)
        
    def on_dc(self, event):
        item = self.tree.selection()
        if item:
            pid = self.tree.item(item[0], "values")[0]
            self.parent.show_frame("DetailFrame", int(pid))

class HistoryFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        btn_back = ttk.Button(self, text="Ana Sayfa", command=lambda: parent.show_frame("HomeFrame"))
        btn_back.pack(anchor="nw", pady=5, padx=5)
        
        ttk.Label(self, text="İZLEME GEÇMİŞİM", style="Title.TLabel").pack(pady=10)
        
        cols = ("Program Adı", "Tarih", "Bölüm No", "İzleme Süresi", "Tamamlandı Mı", "Verilen Puan")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)
        
        hist = self.parent.current_user.get_history()
        for h in hist:
            tamam = "Evet" if h[4] == 1 else "Hayır"
            puan = h[5] if h[5] is not None else "-"
            self.tree.insert("", "end", values=(h[0], h[1], h[2] or "-", f"{h[3]} dk", tamam, puan))

class AdminFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        nav_f = ttk.Frame(self)
        nav_f.pack(fill="x", pady=10, padx=10)
        
        ttk.Label(nav_f, text="YÖNETİCİ PANELİ", style="Title.TLabel").pack(side="left")
        ttk.Button(nav_f, text="Çıkış Yap", command=lambda: parent.show_frame("LoginFrame")).pack(side="right", padx=5)
        ttk.Button(nav_f, text="Profil", command=lambda: parent.show_frame("ProfileFrame")).pack(side="right", padx=5)
        
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab_users = ttk.Frame(tabs)
        self.tab_content = ttk.Frame(tabs)
        self.tab_reports = ttk.Frame(tabs)
        
        tabs.add(self.tab_users, text="Kullanıcı Yönetimi")
        tabs.add(self.tab_content, text="İçerik Yönetimi")
        tabs.add(self.tab_reports, text="Raporlar")
        
        self.init_users_tab()
        self.init_content_tab()
        self.init_reports_tab()

    def init_users_tab(self):
        cols = ("ID", "Ad Soyad", "Email", "Aktif Mi")
        self.tr_users = ttk.Treeview(self.tab_users, columns=cols, show="headings")
        for c in cols:
            self.tr_users.heading(c, text=c)
            if c == "ID":
                self.tr_users.column(c, width=0, stretch=tk.NO)
        self.tr_users.pack(fill="both", expand=True, pady=10)
        
        btn_f = ttk.Frame(self.tab_users)
        btn_f.pack(pady=10)
        ttk.Button(btn_f, text="Pasif Yap", command=self.ban_user).pack(side="left", padx=5)
        ttk.Button(btn_f, text="Aktif Yap", command=self.activate_user).pack(side="left", padx=5)
        
        self.load_users()

    def load_users(self):
        for item in self.tr_users.get_children():
            self.tr_users.delete(item)
        users = self.parent.current_user.get_all_users()
        for u in users:
            self.tr_users.insert("", "end", values=(u[0], f"{u[1]} {u[2]}", u[3], "Evet" if u[9] else "Hayır"))

    def ban_user(self):
        sel = self.tr_users.selection()
        if sel:
            uid = self.tr_users.item(sel[0], "values")[0]
            self.parent.current_user.ban_user(int(uid))
            self.load_users()

    def activate_user(self):
        sel = self.tr_users.selection()
        if sel:
            uid = self.tr_users.item(sel[0], "values")[0]
            self.parent.current_user.activate_user(int(uid))
            self.load_users()

    def init_content_tab(self):
        cols = ("ID", "Ad", "Tip", "Yıl")
        self.tr_prog = ttk.Treeview(self.tab_content, columns=cols, show="headings")
        for c in cols:
            self.tr_prog.heading(c, text=c)
            if c == "ID":
                self.tr_prog.column(c, width=0, stretch=tk.NO)
        self.tr_prog.pack(fill="both", expand=True, pady=10)
        
        btn_f = ttk.Frame(self.tab_content)
        btn_f.pack(pady=10)
        ttk.Button(btn_f, text="Yeni İçerik Ekle", command=self.add_prog).pack(side="left", padx=5)
        ttk.Button(btn_f, text="Seçileni Güncelle", command=self.update_prog).pack(side="left", padx=5)
        ttk.Button(btn_f, text="Seçileni Sil", command=self.del_prog).pack(side="left", padx=5)
        ttk.Button(btn_f, text="Yeni Tür Ekle", command=self.add_genre).pack(side="left", padx=15)
        self.load_progs()

    def add_prog(self):
        self.open_prog_form()

    def update_prog(self):
        sel = self.tr_prog.selection()
        if not sel:
            messagebox.showwarning("Uyarı", "Güncellenecek içeriği seçin.")
            return
        pid = self.tr_prog.item(sel[0], "values")[0]
        self.open_prog_form(int(pid))

    def open_prog_form(self, prog_id=None):
        win = tk.Toplevel(self)
        win.title("İçerik Formu")
        win.configure(bg=BG_COLOR)
        
        ttk.Label(win, text="Ad:").grid(row=0, column=0, padx=5, pady=5)
        e_ad = ttk.Entry(win)
        e_ad.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(win, text="Tip:").grid(row=1, column=0, padx=5, pady=5)
        e_tip = ttk.Combobox(win, values=["Film", "Dizi"])
        e_tip.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(win, text="Yıl:").grid(row=2, column=0, padx=5, pady=5)
        e_yil = ttk.Entry(win)
        e_yil.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(win, text="Uzunluk (dk):").grid(row=3, column=0, padx=5, pady=5)
        e_uz = ttk.Entry(win)
        e_uz.grid(row=3, column=1, padx=5, pady=5)
        
        ttk.Label(win, text="Açıklama:").grid(row=4, column=0, padx=5, pady=5)
        e_ac = ttk.Entry(win)
        e_ac.grid(row=4, column=1, padx=5, pady=5)
        
        if prog_id:
            from business_logic import DatabaseManager
            res = DatabaseManager.execute_select("SELECT * FROM Program WHERE ProgramID=?", (prog_id,))
            if res:
                e_ad.insert(0, res[0][1])
                e_tip.set(res[0][2])
                e_yil.insert(0, str(res[0][3]))
                e_uz.insert(0, str(res[0][4]))
                if res[0][7]: e_ac.insert(0, res[0][7])

        def save():
            ad, tip, yil, uz, ac = e_ad.get(), e_tip.get(), e_yil.get(), e_uz.get(), e_ac.get()
            from business_logic import DatabaseManager
            if prog_id:
                res = DatabaseManager.execute_select("SELECT Tip FROM Program WHERE ProgramID=?", (prog_id,))
                old_tip = res[0][0] if res else ""
                
                DatabaseManager.execute_insert_update("UPDATE Program SET Adi=?, Tip=?, YayinYili=?, Uzunluk=?, Aciklama=? WHERE ProgramID=?", (ad, tip, yil, uz, ac, prog_id))
                
                if old_tip == "Film" and tip == "Dizi":
                    uz_val = int(uz) if uz.isdigit() else 45
                    for b in range(1, 4):
                        DatabaseManager.execute_insert_update("INSERT INTO Bolum (ProgramID, BolumNo, Uzunluk) VALUES (?, ?, ?)", (prog_id, b, uz_val//3 if uz_val>0 else 45))
                elif old_tip == "Dizi" and tip == "Film":
                    DatabaseManager.execute_insert_update("DELETE FROM Bolum WHERE ProgramID=?", (prog_id,))
            else:
                new_id = DatabaseManager.execute_insert_update("INSERT INTO Program (Adi, Tip, YayinYili, Uzunluk, Aciklama) VALUES (?, ?, ?, ?, ?)", (ad, tip, yil, uz, ac))
                if tip == "Dizi" and new_id:
                    uz_val = int(uz) if uz.isdigit() else 45
                    for b in range(1, 4):
                        DatabaseManager.execute_insert_update("INSERT INTO Bolum (ProgramID, BolumNo, Uzunluk) VALUES (?, ?, ?)", (new_id, b, uz_val//3 if uz_val>0 else 45))
            self.load_progs()
            win.destroy()
            
        ttk.Button(win, text="Kaydet", command=save).grid(row=5, column=0, columnspan=2, pady=10)

    def add_genre(self):
        new_g = simpledialog.askstring("Yeni Tür", "Tür Adı:")
        if new_g:
            from business_logic import ContentManager
            ContentManager.add_genre(new_g)
            messagebox.showinfo("Başarılı", "Tür eklendi.")

    def load_progs(self):
        for item in self.tr_prog.get_children():
            self.tr_prog.delete(item)
        progs = ContentManager.get_all_programs()
        for p in progs:
            self.tr_prog.insert("", "end", values=(p[0], p[1], p[2], p[3]))

    def del_prog(self):
        sel = self.tr_prog.selection()
        if sel:
            pid = self.tr_prog.item(sel[0], "values")[0]
            self.parent.current_user.delete_program(int(pid))
            self.load_progs()

    def init_reports_tab(self):
        from database import get_connection
        conn = get_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT Adi, IzlenmeSayisi FROM Program ORDER BY IzlenmeSayisi DESC LIMIT 10")
        top10 = cur.fetchall()
        
        cur.execute("SELECT Adi, OrtalamaPuan FROM Program ORDER BY OrtalamaPuan DESC LIMIT 10")
        top10_puan = cur.fetchall()
        
        conn.close()
        
        ttk.Label(self.tab_reports, text="En Çok İzlenen 10 İçerik:", font=("Arial", 12, "bold")).pack(pady=5)
        for t in top10:
            ttk.Label(self.tab_reports, text=f"{t[0]} - {t[1]} izlenme").pack()
            
        ttk.Label(self.tab_reports, text="\nEn Yüksek Puanlı 10 İçerik:", font=("Arial", 12, "bold")).pack(pady=5)
        for t in top10_puan:
            ttk.Label(self.tab_reports, text=f"{t[0]} - {t[1]} puan").pack()

# Other Frames will be added in next step
if __name__ == '__main__':
    app = App()
    app.mainloop()
