import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3, datetime, csv, os

# ══════════════════════════════════════════════════════════════════════════════
#  DATABASE
# ══════════════════════════════════════════════════════════════════════════════

DB = "students.db"

def get_conn():
    return sqlite3.connect(DB)

def init_db():
    conn = get_conn(); c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        fullname TEXT DEFAULT '',
        role     TEXT DEFAULT 'admin',
        created  TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS students (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        lrn           TEXT UNIQUE NOT NULL,
        name          TEXT NOT NULL,
        gender        TEXT NOT NULL,
        birthdate     TEXT DEFAULT '',
        address       TEXT DEFAULT '',
        guardian      TEXT DEFAULT '',
        contact       TEXT DEFAULT '',
        email         TEXT DEFAULT '',
        grade_level   TEXT NOT NULL,
        section       TEXT DEFAULT '',
        strand        TEXT DEFAULT '',
        type          TEXT DEFAULT 'OLD',
        status        TEXT DEFAULT 'Enrolled',
        date_enrolled TEXT,
        remarks       TEXT DEFAULT '')""")
    c.execute("""CREATE TABLE IF NOT EXISTS suggestions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL, submitted TEXT)""")
    now = datetime.datetime.now().strftime("%b %d, %Y %I:%M %p")
    c.execute("INSERT OR IGNORE INTO users (username,password,fullname,role,created) VALUES (?,?,?,?,?)",
              ("admin","admin123","Administrator","admin",now))
    samples = [
        ("202100001","Juan Dela Cruz","MALE","Grade 8","Section A","OLD"),
        ("202100002","Maria Santos","FEMALE","Grade 8","Section A","OLD"),
        ("202100003","Pedro Reyes","MALE","Grade 8","Section B","OLD"),
        ("202100004","Ana Garcia","FEMALE","Grade 8","Section B","OLD"),
        ("202100005","Carlo Mendoza","MALE","Grade 8","Section C","OLD"),
        ("202100006","Rosa Bautista","FEMALE","Grade 8","Section C","TRANSFEREE"),
        ("202100007","Jose Aquino","MALE","Grade 8","Section A","OLD"),
        ("202100008","Luisa Villanueva","FEMALE","Grade 8","Section B","OLD"),
        ("202100009","Ramon Torres","MALE","Grade 9","Section A","OLD"),
        ("202100010","Elena Cruz","FEMALE","Grade 9","Section A","NEW"),
        ("202100011","Miguel Reyes","MALE","Grade 10","Section B","OLD"),
        ("202100012","Sofia Lim","FEMALE","Grade 10","Section B","OLD"),
        ("202100013","Antonio Ramos","MALE","Grade 11","Section A","OLD"),
        ("202100014","Gabriela Flores","FEMALE","Grade 11","Section A","TRANSFEREE"),
        ("202100015","Eduardo Navarro","MALE","Grade 12","Section B","OLD"),
        ("202100016","Isabella Santos","FEMALE","Grade 12","Section B","OLD"),
    ]
    for s in samples:
        c.execute("INSERT OR IGNORE INTO students (lrn,name,gender,grade_level,section,type,status,date_enrolled) VALUES (?,?,?,?,?,?,?,?)",
                  (*s,"Enrolled","Aug 25, 2021 9:46 AM"))
    conn.commit(); conn.close()

def verify_login(u,p):
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p))
    row=c.fetchone(); conn.close(); return row

def get_all_users():
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT id,username,fullname,role,created FROM users")
    rows=c.fetchall(); conn.close(); return rows

def add_user(username,password,fullname,role):
    conn=get_conn(); c=conn.cursor()
    now=datetime.datetime.now().strftime("%b %d, %Y %I:%M %p")
    c.execute("INSERT INTO users (username,password,fullname,role,created) VALUES (?,?,?,?,?)",
              (username,password,fullname,role,now))
    conn.commit(); conn.close()

def update_user(uid,username,password,fullname,role):
    conn=get_conn(); c=conn.cursor()
    if password:
        c.execute("UPDATE users SET username=?,password=?,fullname=?,role=? WHERE id=?",
                  (username,password,fullname,role,uid))
    else:
        c.execute("UPDATE users SET username=?,fullname=?,role=? WHERE id=?",
                  (username,fullname,role,uid))
    conn.commit(); conn.close()

def delete_user(uid):
    conn=get_conn(); c=conn.cursor()
    c.execute("DELETE FROM users WHERE id=?",(uid,))
    conn.commit(); conn.close()

def fetch_students(search="",grade="",section="",status="Enrolled"):
    conn=get_conn(); c=conn.cursor()
    q="SELECT id,lrn,name,gender,email,grade_level,section,type,status,date_enrolled FROM students WHERE 1=1"
    params=[]
    if status: q+=" AND status=?"; params.append(status)
    if search:
        q+=" AND (name LIKE ? OR lrn LIKE ? OR email LIKE ? OR section LIKE ?)"
        like=f"%{search}%"; params+=[like,like,like,like]
    if grade: q+=" AND grade_level=?"; params.append(grade)
    if section: q+=" AND section=?"; params.append(section)
    q+=" ORDER BY name ASC"
    c.execute(q,params); rows=c.fetchall(); conn.close(); return rows

def fetch_student_by_id(sid):
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT * FROM students WHERE id=?",(sid,))
    row=c.fetchone(); conn.close(); return row

def count_by_status(status="Enrolled"):
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT COUNT(*) FROM students WHERE status=?",(status,))
    n=c.fetchone()[0]; conn.close(); return n

def count_by_gender(gender,status="Enrolled"):
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT COUNT(*) FROM students WHERE gender=? AND status=?",(gender,status))
    n=c.fetchone()[0]; conn.close(); return n

def count_by_grade(grade):
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT COUNT(*) FROM students WHERE grade_level=? AND status='Enrolled'",(grade,))
    n=c.fetchone()[0]; conn.close(); return n

def count_today_enrolled():
    conn=get_conn(); c=conn.cursor()
    today=datetime.datetime.now().strftime("%b %d, %Y")
    c.execute("SELECT COUNT(*) FROM students WHERE date_enrolled LIKE ?",(f"{today}%",))
    n=c.fetchone()[0]; conn.close(); return n

def insert_student(data):
    conn=get_conn(); c=conn.cursor()
    c.execute("""INSERT INTO students
        (lrn,name,gender,birthdate,address,guardian,contact,email,
         grade_level,section,strand,type,status,date_enrolled,remarks)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",data)
    conn.commit(); conn.close()

def update_student(sid,data):
    conn=get_conn(); c=conn.cursor()
    c.execute("""UPDATE students SET
        lrn=?,name=?,gender=?,birthdate=?,address=?,guardian=?,contact=?,email=?,
        grade_level=?,section=?,strand=?,type=?,status=?,remarks=?
        WHERE id=?""",(*data,sid))
    conn.commit(); conn.close()

def archive_student(sid):
    conn=get_conn(); c=conn.cursor()
    c.execute("UPDATE students SET status='Archived' WHERE id=?",(sid,))
    conn.commit(); conn.close()

def restore_student(sid):
    conn=get_conn(); c=conn.cursor()
    c.execute("UPDATE students SET status='Enrolled' WHERE id=?",(sid,))
    conn.commit(); conn.close()

def delete_student(sid):
    conn=get_conn(); c=conn.cursor()
    c.execute("DELETE FROM students WHERE id=?",(sid,))
    conn.commit(); conn.close()

def add_suggestion(content):
    conn=get_conn(); c=conn.cursor()
    now=datetime.datetime.now().strftime("%b %d, %Y %I:%M %p")
    c.execute("INSERT INTO suggestions (content,submitted) VALUES (?,?)",(content,now))
    conn.commit(); conn.close()

def get_suggestions():
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT * FROM suggestions ORDER BY id DESC")
    rows=c.fetchall(); conn.close(); return rows

def delete_suggestion(sid):
    conn=get_conn()
    conn.execute("DELETE FROM suggestions WHERE id=?",(sid,))
    conn.commit(); conn.close()

def export_students_csv(filepath,rows):
    with open(filepath,"w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(["ID","LRN","Name","Gender","Email","Grade","Section","Type","Status","Date Enrolled"])
        for row in rows: w.writerow(row)

# ══════════════════════════════════════════════════════════════════════════════
#  COLORS & CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════

C = {
    "green_dark":"#1a5c38","green":"#2e7d50","green_light":"#3a9e65",
    "green_btn":"#28a745","sidebar_bg":"#1f6b41","sidebar_sel":"#155230",
    "header_bg":"#2e7d50","white":"#ffffff","bg":"#f4f6f9",
    "card_blue":"#17a2b8","card_orange":"#fd7e14","card_pink":"#e91e8c",
    "card_green":"#28a745","text_dark":"#2d2d2d","text_gray":"#6c757d",
    "tbl_head":"#f8f9fa","red":"#dc3545","yellow":"#ffc107",
    "blue":"#007bff","purple":"#6f42c1",
}
GRADES   = ["Grade 7","Grade 8","Grade 9","Grade 10","Grade 11","Grade 12"]
SECTIONS = ["Section A","Section B","Section C","Section D","Section E",
            "Mabini","Rizal","Bonifacio","Luna","Del Pilar"]
GENDERS  = ["MALE","FEMALE"]
TYPES    = ["OLD","NEW","TRANSFEREE"]
STRANDS  = ["","STEM","ABM","HUMSS","GAS","TVL","Sports","Arts & Design"]
ROLES    = ["admin","teacher","registrar"]
GRADE_COLORS = ["#17a2b8","#fd7e14","#28a745","#e91e8c","#007bff","#6f42c1"]

def apply_style():
    s=ttk.Style(); s.theme_use("clam")
    s.configure("SMS.Treeview",background="white",foreground=C["text_dark"],
                fieldbackground="white",rowheight=28,font=("Arial",9),borderwidth=0)
    s.configure("SMS.Treeview.Heading",background=C["tbl_head"],foreground=C["text_dark"],
                font=("Arial",9,"bold"),relief="flat")
    s.map("SMS.Treeview",background=[("selected","#cce5ff")],foreground=[("selected",C["text_dark"])])

def make_btn(parent,text,color,cmd,padx=10,pady=5,font_size=9):
    return tk.Button(parent,text=text,command=cmd,font=("Arial",font_size,"bold"),
                     bg=color,fg="white",activebackground=color,
                     relief="flat",cursor="hand2",padx=padx,pady=pady)

# ══════════════════════════════════════════════════════════════════════════════
#  LOGIN WINDOW
# ══════════════════════════════════════════════════════════════════════════════

class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Management System – Login")
        self.geometry("460x600"); self.resizable(False,False)
        self.configure(bg=C["green_dark"])
        self._build(); self.bind("<Return>",lambda e: self._login())

    def _build(self):
        top=tk.Frame(self,bg=C["green_dark"]); top.pack(fill="x",pady=28)
        logo=tk.Frame(top,bg="white",width=80,height=80); logo.pack(); logo.pack_propagate(False)
        tk.Label(logo,text="🏫",font=("Arial",36),bg="white").place(relx=.5,rely=.5,anchor="center")
        tk.Label(top,text="GEN. TOMAS MASCARDO NHS",font=("Arial",14,"bold"),
                 bg=C["green_dark"],fg="white").pack(pady=(10,2))
        tk.Label(top,text="Student Management System",font=("Arial",10),
                 bg=C["green_dark"],fg="#a8d5ba").pack()

        card=tk.Frame(self,bg="white",padx=36,pady=28); card.pack(fill="x",padx=30)
        tk.Label(card,text="SIGN IN TO YOUR ACCOUNT",font=("Arial",11,"bold"),
                 bg="white",fg=C["text_dark"]).pack(anchor="w",pady=(0,18))

        tk.Label(card,text="Username",font=("Arial",9,"bold"),bg="white",fg=C["text_gray"]).pack(anchor="w")
        self.uvar=tk.StringVar()
        self.u_entry=tk.Entry(card,textvariable=self.uvar,font=("Arial",11),relief="solid",bd=1)
        self.u_entry.pack(fill="x",ipady=8,pady=(2,14)); self.u_entry.focus()

        tk.Label(card,text="Password",font=("Arial",9,"bold"),bg="white",fg=C["text_gray"]).pack(anchor="w")
        self.pvar=tk.StringVar()
        self.p_entry=tk.Entry(card,textvariable=self.pvar,show="●",font=("Arial",11),relief="solid",bd=1)
        self.p_entry.pack(fill="x",ipady=8,pady=(2,6))

        self.show_pw=tk.BooleanVar()
        tk.Checkbutton(card,text="Show password",variable=self.show_pw,command=self._toggle_pw,
                       font=("Arial",9),bg="white",fg=C["text_gray"],activebackground="white").pack(anchor="w",pady=(0,18))

        tk.Button(card,text="LOG IN",command=self._login,font=("Arial",11,"bold"),
                  bg=C["green_btn"],fg="white",activebackground=C["green_light"],
                  relief="flat",cursor="hand2").pack(fill="x",ipady=10)
        self.msg=tk.Label(card,text="",font=("Arial",9),bg="white",fg=C["red"])
        self.msg.pack(pady=(8,0))
        tk.Label(self,text="Default credentials: admin / admin123",font=("Arial",9,"italic"),
                 bg=C["green_dark"],fg="#a8d5ba").pack(pady=10)

    def _toggle_pw(self):
        self.p_entry.config(show="" if self.show_pw.get() else "●")

    def _login(self):
        u=self.uvar.get().strip(); p=self.pvar.get().strip()
        if not u or not p:
            self.msg.config(text="Please enter username and password."); return
        user=verify_login(u,p)
        if user:
            self.destroy(); MainApp(user).mainloop()
        else:
            self.msg.config(text="❌ Invalid username or password.")
            self.pvar.set(""); self.p_entry.focus()

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN APP
# ══════════════════════════════════════════════════════════════════════════════

class MainApp(tk.Tk):
    def __init__(self,user):
        super().__init__()
        self.user=user
        self.title("Gen. Tomas Mascardo NHS – Student Management System")
        self.geometry("1300x780"); self.minsize(1100,650)
        self.configure(bg=C["bg"]); apply_style()
        self._active_nav=None; self._nav_btns={}
        self._build_skeleton(); self._show_dashboard()

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build_skeleton(self):
        hdr=tk.Frame(self,bg=C["header_bg"],height=50); hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr,text="🏫  GEN. TOMAS MASCARDO NHS",font=("Arial",13,"bold"),
                 bg=C["header_bg"],fg="white").pack(side="left",padx=16)
        rh=tk.Frame(hdr,bg=C["header_bg"]); rh.pack(side="right",padx=14)
        fname=self.user[3] if len(self.user)>3 and self.user[3] else self.user[1]
        role=self.user[4] if len(self.user)>4 else "admin"
        tk.Label(rh,text=f"👤 {fname}  |  {role}",font=("Arial",9),
                 bg=C["header_bg"],fg="white").pack(side="left",padx=(0,12))
        make_btn(rh,"⏻ Logout",C["red"],self._logout,padx=12).pack(side="left")

        body=tk.Frame(self,bg=C["bg"]); body.pack(fill="both",expand=True)
        self.sidebar=tk.Frame(body,bg=C["sidebar_bg"],width=230)
        self.sidebar.pack(side="left",fill="y"); self.sidebar.pack_propagate(False)
        self._build_sidebar()
        self.content=tk.Frame(body,bg=C["bg"]); self.content.pack(side="left",fill="both",expand=True)

    def _build_sidebar(self):
        la=tk.Frame(self.sidebar,bg=C["green_dark"],pady=14); la.pack(fill="x")
        tk.Label(la,text="🏫",font=("Arial",30),bg=C["green_dark"],fg="white").pack()
        tk.Label(la,text="Gen. Tomas\nMascardo NHS",font=("Arial",9,"bold"),
                 bg=C["green_dark"],fg="white",justify="center").pack()
        tk.Label(self.sidebar,text="  MAIN NAVIGATION",font=("Arial",8,"bold"),
                 bg=C["sidebar_bg"],fg="#a8d5ba",anchor="w").pack(fill="x",pady=(10,2))

        nav=[("🏠  Enrollees Today",self._show_dashboard),
             ("👥  Enrolled Students",self._show_enrolled),
             ("📦  Archived Students",self._show_archived),
             ("📊  Statistics",self._show_statistics),
             ("👤  User Accounts",self._show_users),
             ("💡  Suggestions/Ideas",self._show_suggestions)]
        for label,cmd in nav: self._make_nav_btn(label,cmd)

        sf=tk.Frame(self.sidebar,bg=C["sidebar_bg"]); sf.pack(fill="x")
        for lbl,cmd in [("   • Grade View",lambda: self._show_enrolled()),
                         ("   • By Section",lambda: self._show_enrolled()),
                         ("   • Add Student",self._open_add_dialog)]:
            b=tk.Button(sf,text=lbl,font=("Arial",9),bg=C["sidebar_bg"],fg="#c8e6c9",
                        activebackground=C["sidebar_sel"],relief="flat",anchor="w",pady=5,
                        cursor="hand2",command=cmd)
            b.pack(fill="x")
            b.bind("<Enter>",lambda e,btn=b: btn.config(bg=C["sidebar_sel"]))
            b.bind("<Leave>",lambda e,btn=b: btn.config(bg=C["sidebar_bg"]))
        tk.Label(self.sidebar,text="© Gen. Tomas Mascardo NHS",font=("Arial",7),
                 bg=C["sidebar_bg"],fg="#a8d5ba").pack(side="bottom",pady=8)

    def _make_nav_btn(self,label,cmd):
        btn=tk.Button(self.sidebar,text=label,font=("Arial",10),bg=C["sidebar_bg"],fg="white",
                      activebackground=C["sidebar_sel"],relief="flat",anchor="w",pady=9,cursor="hand2")
        btn.config(command=lambda b=btn,c=cmd: self._nav_click(b,c))
        btn.pack(fill="x")
        btn.bind("<Enter>",lambda e,b=btn: b.config(bg=C["sidebar_sel"]) if b is not self._active_nav else None)
        btn.bind("<Leave>",lambda e,b=btn: b.config(bg=C["sidebar_bg"]) if b is not self._active_nav else None)
        self._nav_btns[label]=btn

    def _nav_click(self,btn,cmd):
        if self._active_nav: self._active_nav.config(bg=C["sidebar_bg"])
        if btn: btn.config(bg=C["sidebar_sel"]); self._active_nav=btn
        cmd()

    def _clear(self):
        for w in self.content.winfo_children(): w.destroy()

    def _page_header(self,title,subtitle=""):
        bar=tk.Frame(self.content,bg=C["bg"]); bar.pack(fill="x",padx=20,pady=(14,4))
        tk.Label(bar,text=title,font=("Arial",14,"bold"),bg=C["bg"],fg=C["text_dark"]).pack(side="left")
        if subtitle:
            tk.Label(bar,text=subtitle,font=("Arial",9),bg=C["bg"],fg=C["text_gray"]).pack(side="left",padx=10)
        return bar

    def _divider(self):
        tk.Frame(self.content,bg="#dee2e6",height=1).pack(fill="x",padx=20,pady=4)

    # ══════════════════════════════════════════════════════════════════════════
    #  DASHBOARD
    # ══════════════════════════════════════════════════════════════════════════
    def _show_dashboard(self):
        self._clear()
        self._page_header("DASHBOARD")
        now=datetime.datetime.now()
        enrolled=count_by_status("Enrolled"); archived=count_by_status("Archived")
        today_n=count_today_enrolled(); male_n=count_by_gender("MALE"); female_n=count_by_gender("FEMALE")

        # Stat cards row 1
        cf=tk.Frame(self.content,bg=C["bg"]); cf.pack(fill="x",padx=20,pady=(0,8))
        cards=[(C["card_blue"],"🕐",now.strftime("%B %d, %Y"),now.strftime("%I:%M %p"),"Current Date & Time"),
               (C["card_orange"],"📋","Today's Enrollees",str(today_n),"Enrolled Today"),
               (C["card_pink"],"📦","Archived Students",str(archived),"Total Archived"),
               (C["card_green"],"👥","Enrolled Students",str(enrolled),"Total Enrolled")]
        for i,(color,icon,top_txt,val,sub) in enumerate(cards):
            card=tk.Frame(cf,bg=color,padx=14,pady=14); card.grid(row=0,column=i,padx=5,sticky="ew")
            cf.grid_columnconfigure(i,weight=1)
            left=tk.Frame(card,bg=color); left.pack(side="left",fill="both",expand=True)
            tk.Label(left,text=top_txt,font=("Arial",8),bg=color,fg="white").pack(anchor="w")
            tk.Label(left,text=val,font=("Arial",24,"bold"),bg=color,fg="white").pack(anchor="w")
            tk.Label(left,text=sub,font=("Arial",8),bg=color,fg="#d0f0d0").pack(anchor="w")
            tk.Label(card,text=icon,font=("Arial",30),bg=color,fg="white").pack(side="right",padx=4)

        # Mini cards row 2
        mf=tk.Frame(self.content,bg=C["bg"]); mf.pack(fill="x",padx=20,pady=(0,10))
        mini=[(f"👦 Male",male_n,C["blue"]),(f"👧 Female",female_n,C["card_pink"]),
              ("📚 Grade 8",count_by_grade("Grade 8"),C["card_orange"]),
              ("📚 Grade 9",count_by_grade("Grade 9"),C["card_blue"]),
              ("📚 Grade 10",count_by_grade("Grade 10"),C["green"]),
              ("📚 Grade 11",count_by_grade("Grade 11"),C["purple"])]
        for i,(lbl,n,col) in enumerate(mini):
            m=tk.Frame(mf,bg=col,padx=10,pady=10); m.grid(row=0,column=i,padx=4,sticky="ew")
            mf.grid_columnconfigure(i,weight=1)
            tk.Label(m,text=str(n),font=("Arial",18,"bold"),bg=col,fg="white").pack()
            tk.Label(m,text=lbl,font=("Arial",8),bg=col,fg="white").pack()

        # Recent students table
        sec=tk.Frame(self.content,bg=C["bg"]); sec.pack(fill="both",expand=True,padx=20)
        top_row=tk.Frame(sec,bg=C["bg"]); top_row.pack(fill="x",pady=(0,6))
        tk.Label(top_row,text="ALL GRADE 8 STUDENTS",font=("Arial",11,"bold"),
                 bg=C["bg"],fg=C["text_dark"]).pack(side="left")
        make_btn(top_row,"🖨 Export CSV",C["green_btn"],
                 lambda: self._export_csv(fetch_students(grade="Grade 8")),padx=12).pack(side="right")
        self._render_table(sec,fetch_students(grade="Grade 8"),show_actions=False)

    # ══════════════════════════════════════════════════════════════════════════
    #  ENROLLED STUDENTS
    # ══════════════════════════════════════════════════════════════════════════
    def _show_enrolled(self):
        self._clear()
        self._page_header("ENROLLED STUDENTS",f"Total: {count_by_status('Enrolled')}")
        toolbar=tk.Frame(self.content,bg=C["bg"]); toolbar.pack(fill="x",padx=20,pady=(0,8))
        make_btn(toolbar,"➕ Add Student",C["green_btn"],self._open_add_dialog,padx=12).pack(side="left",padx=(0,6))
        make_btn(toolbar,"📤 Export CSV",C["card_blue"],lambda: self._export_csv(
            fetch_students(search=getattr(self,"_srch",tk.StringVar()).get(),
                           grade="" if getattr(self,"_gf",tk.StringVar()).get()=="All Grades" else getattr(self,"_gf",tk.StringVar()).get(),
                           section="" if getattr(self,"_sf",tk.StringVar()).get()=="All Sections" else getattr(self,"_sf",tk.StringVar()).get())),
            padx=12).pack(side="left",padx=(0,6))
        make_btn(toolbar,"🔄 Refresh",C["text_gray"],self._refresh_enrolled,padx=12).pack(side="left")

        fr=tk.Frame(self.content,bg=C["bg"]); fr.pack(fill="x",padx=20,pady=(0,6))
        tk.Label(fr,text="Grade:",font=("Arial",9),bg=C["bg"],fg=C["text_gray"]).pack(side="left")
        self._gf=tk.StringVar(value="All Grades")
        gcb=ttk.Combobox(fr,textvariable=self._gf,values=["All Grades"]+GRADES,width=12,state="readonly")
        gcb.pack(side="left",padx=(4,12))
        gcb.bind("<<ComboboxSelected>>",lambda e: self._refresh_enrolled())
        tk.Label(fr,text="Section:",font=("Arial",9),bg=C["bg"],fg=C["text_gray"]).pack(side="left")
        self._sf=tk.StringVar(value="All Sections")
        scb=ttk.Combobox(fr,textvariable=self._sf,values=["All Sections"]+SECTIONS,width=14,state="readonly")
        scb.pack(side="left",padx=(4,12))
        scb.bind("<<ComboboxSelected>>",lambda e: self._refresh_enrolled())
        self._srch=tk.StringVar(); self._srch.trace("w",lambda *_: self._refresh_enrolled())
        tk.Label(fr,text="Search:",font=("Arial",9),bg=C["bg"],fg=C["text_gray"]).pack(side="right")
        tk.Entry(fr,textvariable=self._srch,font=("Arial",9),width=22,relief="solid",bd=1).pack(side="right",ipady=4,padx=(0,4))
        tk.Label(fr,text="🔍",font=("Arial",11),bg=C["bg"],fg=C["text_gray"]).pack(side="right")

        self._tbl_frame=tk.Frame(self.content,bg=C["bg"]); self._tbl_frame.pack(fill="both",expand=True,padx=20,pady=(0,8))
        self._refresh_enrolled()

    def _refresh_enrolled(self):
        for w in self._tbl_frame.winfo_children(): w.destroy()
        grade=self._gf.get() if hasattr(self,"_gf") else ""
        section=self._sf.get() if hasattr(self,"_sf") else ""
        search=self._srch.get() if hasattr(self,"_srch") else ""
        rows=fetch_students(search=search,grade="" if grade=="All Grades" else grade,
                            section="" if section=="All Sections" else section,status="Enrolled")
        self._render_table(self._tbl_frame,rows,show_actions=True,on_edit=self._open_edit_dialog)
        sb=tk.Frame(self._tbl_frame,bg=C["bg"]); sb.pack(fill="x",pady=(4,0))
        tk.Label(sb,text=f"Showing {len(rows)} student(s)",font=("Arial",9),bg=C["bg"],fg=C["text_gray"]).pack(side="left")
        tk.Label(sb,text="Double-click row to edit",font=("Arial",9,"italic"),bg=C["bg"],fg=C["text_gray"]).pack(side="right")

    # ══════════════════════════════════════════════════════════════════════════
    #  ARCHIVED STUDENTS
    # ══════════════════════════════════════════════════════════════════════════
    def _show_archived(self):
        self._clear()
        self._page_header("ARCHIVED STUDENTS",f"Total: {count_by_status('Archived')}")
        toolbar=tk.Frame(self.content,bg=C["bg"]); toolbar.pack(fill="x",padx=20,pady=(0,8))
        make_btn(toolbar,"📤 Export CSV",C["card_blue"],
                 lambda: self._export_csv(fetch_students(status="Archived")),padx=12).pack(side="left")
        self._arch_srch=tk.StringVar(); self._arch_srch.trace("w",lambda *_: self._refresh_archived())
        tk.Label(toolbar,text="Search:",font=("Arial",9),bg=C["bg"],fg=C["text_gray"]).pack(side="right")
        tk.Entry(toolbar,textvariable=self._arch_srch,font=("Arial",9),width=22,relief="solid",bd=1).pack(side="right",ipady=4,padx=(0,4))
        self._arch_frame=tk.Frame(self.content,bg=C["bg"]); self._arch_frame.pack(fill="both",expand=True,padx=20,pady=(0,8))
        self._refresh_archived()

    def _refresh_archived(self):
        for w in self._arch_frame.winfo_children(): w.destroy()
        search=self._arch_srch.get() if hasattr(self,"_arch_srch") else ""
        rows=fetch_students(search=search,status="Archived")
        self._render_table(self._arch_frame,rows,show_actions=True,archive_mode=True,on_edit=self._open_archived_dialog)
        sb=tk.Frame(self._arch_frame,bg=C["bg"]); sb.pack(fill="x",pady=(4,0))
        tk.Label(sb,text=f"{len(rows)} archived  |  Double-click to Restore or Delete permanently",
                 font=("Arial",9,"italic"),bg=C["bg"],fg=C["text_gray"]).pack(side="left")

    def _open_archived_dialog(self,sid):
        student=fetch_student_by_id(sid)
        if not student: return
        dlg=tk.Toplevel(self); dlg.title("Archived Student"); dlg.geometry("400x220")
        dlg.resizable(False,False); dlg.configure(bg="white"); dlg.grab_set()
        hdr=tk.Frame(dlg,bg=C["card_orange"],pady=12); hdr.pack(fill="x")
        tk.Label(hdr,text=f"📦  {student[2]}",font=("Arial",12,"bold"),bg=C["card_orange"],fg="white").pack(padx=16)
        body=tk.Frame(dlg,bg="white",padx=20,pady=16); body.pack(fill="both",expand=True)
        info=(f"LRN: {student[1]}\nGrade: {student[9]}  |  Section: {student[10]}\n"
              f"Gender: {student[3]}  |  Type: {student[12]}")
        tk.Label(body,text=info,font=("Arial",10),bg="white",fg=C["text_dark"],justify="left").pack(anchor="w")
        br=tk.Frame(dlg,bg="white",pady=10); br.pack(fill="x",padx=20)
        def do_restore():
            restore_student(sid)
            messagebox.showinfo("Restored",f"{student[2]} restored to Enrolled.",parent=dlg)
            dlg.destroy(); self._refresh_archived()
        def do_delete():
            if messagebox.askyesno("Permanent Delete",f"Permanently delete {student[2]}?\nThis cannot be undone!",parent=dlg):
                delete_student(sid); dlg.destroy(); self._refresh_archived()
        make_btn(br,"♻️ Restore to Enrolled",C["green_btn"],do_restore,padx=12).pack(side="left",padx=(0,6))
        make_btn(br,"🗑️ Delete Forever",C["red"],do_delete,padx=12).pack(side="left")
        make_btn(br,"Cancel",C["text_gray"],dlg.destroy,padx=10).pack(side="right")

    # ══════════════════════════════════════════════════════════════════════════
    #  STATISTICS
    # ══════════════════════════════════════════════════════════════════════════
    def _show_statistics(self):
        self._clear()
        self._page_header("STATISTICS & REPORTS")
        enrolled=count_by_status("Enrolled"); archived=count_by_status("Archived")
        male=count_by_gender("MALE"); female=count_by_gender("FEMALE")

        outer=tk.Frame(self.content,bg=C["bg"]); outer.pack(fill="both",expand=True,padx=20,pady=4)

        # Top summary cards
        r1=tk.Frame(outer,bg=C["bg"]); r1.pack(fill="x",pady=(0,10))
        for i,(lbl,val,col) in enumerate([("Total Enrolled",enrolled,C["card_green"]),
                                           ("Total Archived",archived,C["card_orange"]),
                                           ("Male Students",male,C["blue"]),
                                           ("Female Students",female,C["card_pink"])]):
            box=tk.Frame(r1,bg=col,padx=16,pady=18); box.grid(row=0,column=i,padx=6,sticky="ew")
            r1.grid_columnconfigure(i,weight=1)
            tk.Label(box,text=str(val),font=("Arial",26,"bold"),bg=col,fg="white").pack()
            tk.Label(box,text=lbl,font=("Arial",9),bg=col,fg="white").pack()

        # Per-grade
        tk.Label(outer,text="Students Per Grade Level",font=("Arial",11,"bold"),
                 bg=C["bg"],fg=C["text_dark"]).pack(anchor="w",pady=(8,6))
        gf=tk.Frame(outer,bg=C["bg"]); gf.pack(fill="x")
        grade_data=[]
        for i,g in enumerate(GRADES):
            n=count_by_grade(g); col=GRADE_COLORS[i%len(GRADE_COLORS)]
            grade_data.append((g,n,col))
            box=tk.Frame(gf,bg=col,padx=12,pady=14); box.grid(row=0,column=i,padx=5,sticky="ew")
            gf.grid_columnconfigure(i,weight=1)
            tk.Label(box,text=str(n),font=("Arial",22,"bold"),bg=col,fg="white").pack()
            tk.Label(box,text=g,font=("Arial",8),bg=col,fg="white").pack()

        # Bar chart canvas
        tk.Label(outer,text="Enrollment Bar Chart",font=("Arial",11,"bold"),
                 bg=C["bg"],fg=C["text_dark"]).pack(anchor="w",pady=(14,6))
        canvas=tk.Canvas(outer,bg="white",height=180,relief="solid",bd=1)
        canvas.pack(fill="x",pady=(0,10))

        def draw_chart(event=None):
            canvas.delete("all")
            w=canvas.winfo_width(); h=canvas.winfo_height()
            if w<10: return
            max_val=max((n for _,n,_ in grade_data),default=1) or 1
            bw=(w-80)//len(grade_data)
            for i,(label,val,col) in enumerate(grade_data):
                x0=50+i*bw+10; x1=x0+bw-20
                bh=int((val/max_val)*(h-50)); y0=h-30-bh; y1=h-30
                canvas.create_rectangle(x0,y0,x1,y1,fill=col,outline="")
                canvas.create_text((x0+x1)//2,y0-8,text=str(val),font=("Arial",9,"bold"),fill=C["text_dark"])
                canvas.create_text((x0+x1)//2,h-14,text=label.replace("Grade ","Gr."),font=("Arial",8),fill=C["text_gray"])
            canvas.create_text(18,h//2,text="Students",font=("Arial",8),fill=C["text_gray"],angle=90)

        canvas.bind("<Configure>",draw_chart)
        self.after(100,draw_chart)

        # Type breakdown
        tk.Label(outer,text="By Enrollment Type",font=("Arial",11,"bold"),
                 bg=C["bg"],fg=C["text_dark"]).pack(anchor="w",pady=(10,6))
        tf=tk.Frame(outer,bg=C["bg"]); tf.pack(fill="x")
        for i,t in enumerate(TYPES):
            conn=get_conn(); c2=conn.cursor()
            c2.execute("SELECT COUNT(*) FROM students WHERE type=? AND status='Enrolled'",(t,))
            n=c2.fetchone()[0]; conn.close()
            col=GRADE_COLORS[i%len(GRADE_COLORS)]
            box=tk.Frame(tf,bg=col,padx=14,pady=12); box.grid(row=0,column=i,padx=6,sticky="ew")
            tf.grid_columnconfigure(i,weight=1)
            tk.Label(box,text=str(n),font=("Arial",20,"bold"),bg=col,fg="white").pack()
            tk.Label(box,text=t,font=("Arial",9),bg=col,fg="white").pack()

        make_btn(outer,"📤 Export Full Report (CSV)",C["card_blue"],
                 lambda: self._export_csv(fetch_students(status="Enrolled")),padx=16).pack(anchor="e",pady=10)

    # ══════════════════════════════════════════════════════════════════════════
    #  USER ACCOUNTS
    # ══════════════════════════════════════════════════════════════════════════
    def _show_users(self):
        self._clear()
        self._page_header("USER ACCOUNTS")
        toolbar=tk.Frame(self.content,bg=C["bg"]); toolbar.pack(fill="x",padx=20,pady=(0,8))
        make_btn(toolbar,"➕ Add User",C["green_btn"],self._open_add_user,padx=12).pack(side="left")
        make_btn(toolbar,"🔄 Refresh",C["text_gray"],self._refresh_users,padx=12).pack(side="left",padx=(6,0))
        self._usr_frame=tk.Frame(self.content,bg=C["bg"]); self._usr_frame.pack(fill="both",expand=True,padx=20)
        self._refresh_users()

    def _refresh_users(self):
        for w in self._usr_frame.winfo_children(): w.destroy()
        cols=("ID","Username","Full Name","Role","Created"); col_w=(50,140,200,100,180)
        tframe=tk.Frame(self._usr_frame,bg="white",relief="solid",bd=1); tframe.pack(fill="both",expand=True)
        tree=ttk.Treeview(tframe,columns=cols,show="headings",selectmode="browse",style="SMS.Treeview")
        for col,w in zip(cols,col_w):
            tree.heading(col,text=col); tree.column(col,width=w,anchor="w")
        vsb=ttk.Scrollbar(tframe,orient="vertical",command=tree.yview); tree.configure(yscrollcommand=vsb.set)
        tree.grid(row=0,column=0,sticky="nsew"); vsb.grid(row=0,column=1,sticky="ns")
        tframe.grid_rowconfigure(0,weight=1); tframe.grid_columnconfigure(0,weight=1)
        tree.tag_configure("even",background="white"); tree.tag_configure("odd",background="#f8f9fa")
        for i,row in enumerate(get_all_users()):
            tree.insert("","end",iid=str(row[0]),values=row,tags=("even" if i%2==0 else "odd",))
        tree.bind("<Double-1>",lambda e: self._edit_user(tree))
        sb=tk.Frame(self._usr_frame,bg=C["bg"]); sb.pack(fill="x",pady=(4,0))
        tk.Label(sb,text="Double-click a user to edit or delete",font=("Arial",9,"italic"),
                 bg=C["bg"],fg=C["text_gray"]).pack(side="left")

    def _open_add_user(self): self._user_dialog(mode="add")
    def _edit_user(self,tree):
        item=tree.focus()
        if not item: return
        uid=int(item); vals=tree.item(item,"values"); self._user_dialog(mode="edit",uid=uid,vals=vals)

    def _user_dialog(self,mode="add",uid=None,vals=None):
        dlg=tk.Toplevel(self); dlg.title("Add User" if mode=="add" else "Edit User")
        dlg.geometry("420x320"); dlg.resizable(False,False); dlg.configure(bg="white"); dlg.grab_set()
        hdr=tk.Frame(dlg,bg=C["green"],pady=12); hdr.pack(fill="x")
        tk.Label(hdr,text="👤 "+("Add User" if mode=="add" else "Edit User"),
                 font=("Arial",12,"bold"),bg=C["green"],fg="white").pack()
        body=tk.Frame(dlg,bg="white"); body.pack(fill="both",expand=True,padx=16,pady=10)
        body.columnconfigure(1,weight=1)

        def lbl_entry(label,row,show=None):
            tk.Label(body,text=label,font=("Arial",9,"bold"),bg="white",fg=C["text_gray"]).grid(row=row,column=0,sticky="w",padx=(0,8),pady=5)
            var=tk.StringVar()
            kw=dict(textvariable=var,font=("Arial",10),relief="solid",bd=1,width=25)
            if show: kw["show"]=show
            tk.Entry(body,**kw).grid(row=row,column=1,sticky="ew",pady=5)
            return var
        def lbl_combo(label,row,values):
            tk.Label(body,text=label,font=("Arial",9,"bold"),bg="white",fg=C["text_gray"]).grid(row=row,column=0,sticky="w",padx=(0,8),pady=5)
            var=tk.StringVar()
            ttk.Combobox(body,textvariable=var,values=values,font=("Arial",10),state="readonly",width=23).grid(row=row,column=1,sticky="ew",pady=5)
            return var

        v_user=lbl_entry("Username",0); v_user.set(vals[1] if vals else "")
        v_pw=lbl_entry("Password",1,show="●")
        v_full=lbl_entry("Full Name",2); v_full.set(vals[2] if vals else "")
        v_role=lbl_combo("Role",3,ROLES); v_role.set(vals[3] if vals else "admin")

        if mode=="edit":
            tk.Label(body,text="(leave password blank to keep current)",font=("Arial",8,"italic"),
                     bg="white",fg=C["text_gray"]).grid(row=4,column=0,columnspan=2,sticky="w",pady=(0,4))

        br=tk.Frame(dlg,bg="white",pady=10); br.pack(fill="x",padx=16)
        def save():
            un=v_user.get().strip(); pw=v_pw.get().strip()
            fn=v_full.get().strip(); rl=v_role.get().strip()
            if not un or not fn:
                messagebox.showwarning("Validation","Username and Full Name required.",parent=dlg); return
            if mode=="add" and not pw:
                messagebox.showwarning("Validation","Password required for new user.",parent=dlg); return
            try:
                add_user(un,pw,fn,rl) if mode=="add" else update_user(uid,un,pw,fn,rl)
                messagebox.showinfo("Success","User saved!",parent=dlg)
                dlg.destroy(); self._refresh_users()
            except sqlite3.IntegrityError:
                messagebox.showerror("Duplicate","Username already exists.",parent=dlg)
        def do_del():
            if uid==self.user[0]:
                messagebox.showerror("Error","Cannot delete your own account.",parent=dlg); return
            if messagebox.askyesno("Confirm",f"Delete user '{vals[1]}'?",parent=dlg):
                delete_user(uid); dlg.destroy(); self._refresh_users()
        make_btn(br,"💾 Save",C["green_btn"],save).pack(side="left",padx=(0,6))
        make_btn(br,"Cancel",C["text_gray"],dlg.destroy).pack(side="left")
        if mode=="edit": make_btn(br,"🗑️ Delete",C["red"],do_del).pack(side="right")

    # ══════════════════════════════════════════════════════════════════════════
    #  SUGGESTIONS
    # ══════════════════════════════════════════════════════════════════════════
    def _show_suggestions(self):
        self._clear()
        self._page_header("SUGGESTIONS / IDEAS")
        outer=tk.Frame(self.content,bg=C["bg"]); outer.pack(fill="both",expand=True,padx=20)

        fc=tk.Frame(outer,bg="white",relief="solid",bd=1,padx=20,pady=16); fc.pack(fill="x",pady=(0,12))
        tk.Label(fc,text="Share your suggestion or idea:",font=("Arial",10,"bold"),
                 bg="white",fg=C["text_dark"]).pack(anchor="w",pady=(0,6))
        self._sugg_text=tk.Text(fc,height=5,font=("Arial",10),relief="solid",bd=1,wrap="word")
        self._sugg_text.pack(fill="x",pady=(0,10))
        br=tk.Frame(fc,bg="white"); br.pack(fill="x")
        make_btn(br,"📩 Submit",C["green_btn"],self._submit_suggestion,padx=14).pack(side="right")
        make_btn(br,"🗑️ Clear",C["text_gray"],lambda: self._sugg_text.delete("1.0",tk.END),padx=10).pack(side="right",padx=(0,6))

        tk.Label(outer,text="Submitted Suggestions",font=("Arial",10,"bold"),
                 bg=C["bg"],fg=C["text_dark"]).pack(anchor="w",pady=(0,6))
        self._sugg_list_frame=tk.Frame(outer,bg=C["bg"]); self._sugg_list_frame.pack(fill="both",expand=True)
        self._refresh_suggestions()

    def _submit_suggestion(self):
        content=self._sugg_text.get("1.0",tk.END).strip()
        if not content:
            messagebox.showwarning("Empty","Please write a suggestion before submitting."); return
        add_suggestion(content); self._sugg_text.delete("1.0",tk.END)
        messagebox.showinfo("Thank You","Your suggestion has been submitted!")
        self._refresh_suggestions()

    def _refresh_suggestions(self):
        for w in self._sugg_list_frame.winfo_children(): w.destroy()
        suggs=get_suggestions()
        if not suggs:
            tk.Label(self._sugg_list_frame,text="No suggestions yet.",font=("Arial",10,"italic"),
                     bg=C["bg"],fg=C["text_gray"]).pack(pady=20); return
        canvas=tk.Canvas(self._sugg_list_frame,bg=C["bg"],highlightthickness=0)
        sb=ttk.Scrollbar(self._sugg_list_frame,orient="vertical",command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left",fill="both",expand=True); sb.pack(side="right",fill="y")
        inner=tk.Frame(canvas,bg=C["bg"]); canvas.create_window((0,0),window=inner,anchor="nw")
        for sid,content,submitted in suggs:
            card=tk.Frame(inner,bg="white",relief="solid",bd=1,padx=14,pady=10); card.pack(fill="x",pady=4,padx=2)
            hdr=tk.Frame(card,bg="white"); hdr.pack(fill="x")
            tk.Label(hdr,text=f"#{sid}  •  {submitted}",font=("Arial",8),bg="white",fg=C["text_gray"]).pack(side="left")
            def del_s(s=sid):
                delete_suggestion(s); self._refresh_suggestions()
            tk.Button(hdr,text="✕",font=("Arial",8),bg="white",fg=C["red"],relief="flat",cursor="hand2",command=del_s).pack(side="right")
            tk.Label(card,text=content,font=("Arial",10),bg="white",fg=C["text_dark"],
                     anchor="w",wraplength=700,justify="left").pack(anchor="w",pady=(4,0))
        inner.update_idletasks(); canvas.config(scrollregion=canvas.bbox("all"))

    # ══════════════════════════════════════════════════════════════════════════
    #  SHARED TABLE
    # ══════════════════════════════════════════════════════════════════════════
    def _render_table(self,parent,rows,show_actions=False,archive_mode=False,on_edit=None):
        cols=("ID","LRN","Name","Gender","Email","Grade","Section","Type","Status","Date Enrolled")
        col_w=(40,110,180,65,160,80,90,90,80,150)
        tframe=tk.Frame(parent,bg="white",relief="solid",bd=1); tframe.pack(fill="both",expand=True)
        tree=ttk.Treeview(tframe,columns=cols,show="headings",selectmode="browse",style="SMS.Treeview")
        for col,w in zip(cols,col_w):
            tree.heading(col,text=col,command=lambda c=col: self._sort_tree(tree,c,False))
            tree.column(col,width=w,minwidth=40,anchor="w")
        vsb=ttk.Scrollbar(tframe,orient="vertical",command=tree.yview)
        hsb=ttk.Scrollbar(tframe,orient="horizontal",command=tree.xview)
        tree.configure(yscrollcommand=vsb.set,xscrollcommand=hsb.set)
        tree.grid(row=0,column=0,sticky="nsew"); vsb.grid(row=0,column=1,sticky="ns")
        hsb.grid(row=1,column=0,sticky="ew")
        tframe.grid_rowconfigure(0,weight=1); tframe.grid_columnconfigure(0,weight=1)
        tree.tag_configure("even",background="white"); tree.tag_configure("odd",background="#f8f9fa")
        for i,row in enumerate(rows):
            sid,lrn,name,gender,email,grade,section,stype,status,date_e=row
            tree.insert("","end",iid=str(sid),
                        values=(sid,lrn,name,gender,email or "",grade,section or "",stype,status,date_e or ""),
                        tags=("even" if i%2==0 else "odd",))
        if show_actions and on_edit:
            tree.bind("<Double-1>",lambda e: on_edit(int(tree.focus())) if tree.focus() else None)
        return tree

    def _sort_tree(self,tree,col,reverse):
        data=[(tree.set(k,col),k) for k in tree.get_children("")]
        try: data.sort(key=lambda t: int(t[0]),reverse=reverse)
        except ValueError: data.sort(reverse=reverse)
        for idx,(_,k) in enumerate(data):
            tree.move(k,"",idx); tree.item(k,tags=("even" if idx%2==0 else "odd",))
        tree.heading(col,command=lambda: self._sort_tree(tree,col,not reverse))

    # ══════════════════════════════════════════════════════════════════════════
    #  ADD / EDIT STUDENT
    # ══════════════════════════════════════════════════════════════════════════
    def _open_add_dialog(self): self._student_dialog(mode="add")
    def _open_edit_dialog(self,sid):
        s=fetch_student_by_id(sid)
        if s: self._student_dialog(mode="edit",sid=sid,student=s)

    def _student_dialog(self,mode="add",sid=None,student=None):
        dlg=tk.Toplevel(self); dlg.title("Add Student" if mode=="add" else "Edit Student")
        dlg.geometry("640x640"); dlg.resizable(False,False); dlg.configure(bg="white"); dlg.grab_set()
        hdr_col=C["green"] if mode=="add" else C["card_orange"]
        hdr=tk.Frame(dlg,bg=hdr_col,pady=12); hdr.pack(fill="x")
        tk.Label(hdr,text=("➕ Add New Student" if mode=="add" else "✏️ Edit Student"),
                 font=("Arial",12,"bold"),bg=hdr_col,fg="white").pack(padx=16)

        nb=ttk.Notebook(dlg); nb.pack(fill="both",expand=True,padx=10,pady=10)
        tab1=tk.Frame(nb,bg="white"); tab2=tk.Frame(nb,bg="white")
        nb.add(tab1,text="  Basic Info  "); nb.add(tab2,text="  More Details  ")
        for t in (tab1,tab2):
            t.columnconfigure(1,weight=1); t.columnconfigure(3,weight=1)

        def fe(parent,label,row,col=0,width=22,show=None):
            tk.Label(parent,text=label,font=("Arial",9,"bold"),bg="white",fg=C["text_gray"]).grid(
                row=row,column=col*2,sticky="w",padx=(12,4),pady=5)
            var=tk.StringVar()
            kw=dict(textvariable=var,font=("Arial",10),relief="solid",bd=1,width=width)
            if show: kw["show"]=show
            tk.Entry(parent,**kw).grid(row=row,column=col*2+1,sticky="ew",padx=(0,12),pady=5)
            return var
        def fc(parent,label,row,values,col=0,width=20):
            tk.Label(parent,text=label,font=("Arial",9,"bold"),bg="white",fg=C["text_gray"]).grid(
                row=row,column=col*2,sticky="w",padx=(12,4),pady=5)
            var=tk.StringVar()
            ttk.Combobox(parent,textvariable=var,values=values,font=("Arial",10),
                         state="readonly",width=width).grid(row=row,column=col*2+1,sticky="ew",padx=(0,12),pady=5)
            return var

        v={}
        v["lrn"]=fe(tab1,"LRN *",0)
        v["name"]=fe(tab1,"Full Name *",1)
        v["gender"]=fc(tab1,"Gender *",2,GENDERS)
        v["email"]=fe(tab1,"Email",3)
        v["grade"]=fc(tab1,"Grade Level *",4,GRADES)
        v["section"]=fc(tab1,"Section",5,SECTIONS)
        v["strand"]=fc(tab1,"Strand",6,STRANDS)
        v["type"]=fc(tab1,"Type",7,TYPES)
        v["status"]=fc(tab1,"Status",8,["Enrolled","Archived"])

        v["birthdate"]=fe(tab2,"Birthdate",0)
        v["address"]=fe(tab2,"Address",1)
        v["guardian"]=fe(tab2,"Guardian",2)
        v["contact"]=fe(tab2,"Contact No.",3)
        tk.Label(tab2,text="Remarks",font=("Arial",9,"bold"),bg="white",fg=C["text_gray"]).grid(
            row=4,column=0,sticky="nw",padx=(12,4),pady=5)
        remarks_box=tk.Text(tab2,height=4,font=("Arial",10),relief="solid",bd=1)
        remarks_box.grid(row=4,column=1,sticky="ew",padx=(0,12),pady=5,columnspan=3)

        if mode=="edit" and student:
            # id,lrn,name,gender,birthdate,address,guardian,contact,email,grade_level,section,strand,type,status,date_enrolled,remarks
            mapping=[("lrn",1),("name",2),("gender",3),("birthdate",4),("address",5),
                     ("guardian",6),("contact",7),("email",8),("grade",9),("section",10),
                     ("strand",11),("type",12),("status",13)]
            for key,idx in mapping:
                v[key].set(student[idx] or "")
            remarks_box.insert("1.0",student[15] or "")

        br=tk.Frame(dlg,bg="white",pady=8); br.pack(fill="x",padx=14)

        def save():
            lrn=v["lrn"].get().strip(); name=v["name"].get().strip()
            gender=v["gender"].get().strip(); grade=v["grade"].get().strip()
            section=v["section"].get().strip(); strand=v["strand"].get().strip()
            stype=v["type"].get().strip(); status=v["status"].get().strip() or "Enrolled"
            email=v["email"].get().strip(); bdate=v["birthdate"].get().strip()
            addr=v["address"].get().strip(); guardian=v["guardian"].get().strip()
            contact=v["contact"].get().strip(); remarks=remarks_box.get("1.0",tk.END).strip()
            if not all([lrn,name,gender,grade]):
                messagebox.showwarning("Validation","LRN, Full Name, Gender, and Grade Level are required.",parent=dlg); return
            if len(lrn)<6:
                messagebox.showwarning("Validation","LRN must be at least 6 characters.",parent=dlg); return
            try:
                if mode=="add":
                    now_str=datetime.datetime.now().strftime("%b %d, %Y %I:%M %p")
                    insert_student((lrn,name,gender,bdate,addr,guardian,contact,email,grade,section,strand,stype,status,now_str,remarks))
                    messagebox.showinfo("Success",f"Student '{name}' added successfully!",parent=dlg)
                else:
                    update_student(sid,(lrn,name,gender,bdate,addr,guardian,contact,email,grade,section,strand,stype,status,remarks))
                    messagebox.showinfo("Success",f"Student '{name}' updated!",parent=dlg)
                dlg.destroy()
                if hasattr(self,"_tbl_frame"): self._refresh_enrolled()
            except sqlite3.IntegrityError:
                messagebox.showerror("Duplicate LRN",f"LRN '{lrn}' already exists.",parent=dlg)

        def archive_confirm():
            if messagebox.askyesno("Archive","Archive this student?\nThey will be moved to Archived.",parent=dlg):
                archive_student(sid); messagebox.showinfo("Archived","Student archived.",parent=dlg)
                dlg.destroy()
                if hasattr(self,"_tbl_frame"): self._refresh_enrolled()

        make_btn(br,"💾 Save",C["green_btn"],save,padx=16).pack(side="left",padx=(0,6))
        make_btn(br,"Cancel",C["text_gray"],dlg.destroy,padx=12).pack(side="left")
        if mode=="edit":
            make_btn(br,"📦 Archive",C["card_orange"],archive_confirm,padx=12).pack(side="right",padx=(6,0))

    # ══════════════════════════════════════════════════════════════════════════
    #  EXPORT CSV
    # ══════════════════════════════════════════════════════════════════════════
    def _export_csv(self,rows):
        if not rows:
            messagebox.showinfo("No Data","No records to export."); return
        fp=filedialog.asksaveasfilename(
            defaultextension=".csv",filetypes=[("CSV Files","*.csv"),("All Files","*.*")],
            initialfile=f"students_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        if fp:
            export_students_csv(fp,rows)
            messagebox.showinfo("Exported",f"Data exported to:\n{fp}")

    # ══════════════════════════════════════════════════════════════════════════
    #  LOGOUT
    # ══════════════════════════════════════════════════════════════════════════
    def _logout(self):
        if messagebox.askyesno("Logout","Are you sure you want to logout?"):
            self.destroy(); LoginWindow().mainloop()

# ══════════════════════════════════════════════════════════════════════════════
if __name__=="__main__":
    init_db(); LoginWindow().mainloop()
