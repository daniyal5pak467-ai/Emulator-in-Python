print(r"""
███████╗███╗   ███╗██╗   ██╗██╗      █████╗ ████████╗ ██████╗ ██████╗
██╔════╝████╗ ████║██║   ██║██║     ██╔══██╗╚══██╔══╝██╔═══██╗██╔══██╗
█████╗  ██╔████╔██║██║   ██║██║     ███████║   ██║   ██║   ██║██████╔╝
██╔══╝  ██║╚██╔╝██║██║   ██║██║     ██╔══██║   ██║   ██║   ██║██╔══██╗
███████╗██║ ╚═╝ ██║╚██████╔╝███████╗██║  ██║   ██║   ╚██████╔╝██║  ██║
╚══════╝╚═╝     ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝

>>> SYSTEM INITIALIZING...
>>> LOADING KERNEL...
>>> ACCESS GRANTED
""")
#-----------------Libraries--------------
from tkinter import * # for graphics
from tkinter import messagebox  # for messagebox
import random # for random number generation
import subprocess # for opening external applications
from tkinter import ttk  # module
from PIL import Image, ImageTk  # for image showing
import mysql.connector  # for mysql connector
import hashlib  # for encryption
import os # for sound system
import time # for timing purpose
import winsound # for windows sound
import threading # for threading purpose
from datetime import datetime  # for datetiming
from playsound import playsound  # for custom sound playing
# Method for sound generating
def play_sound(freq=750, duration=150):
    try:# when error occure
        winsound.Beep(freq, duration)
    except:
        pass
 #----------------- CONFIGURATION --------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "emulator"
}
# ----------------- SECURITY FUNCTIONS --------------
def hash_with_salt(password, salt=None):
    if salt is None:
        salt = os.urandom(16).hex()
    value = (salt + password).encode("utf-8")
    hashed = hashlib.sha256(value).hexdigest()
    return salt, hashed
# for database connection
def get_db_connection(with_database=True):
    cfg = DB_CONFIG.copy()
    if not with_database:
        cfg.pop("database", None)
    return mysql.connector.connect(**cfg)
def ensure_database_and_tables():
    # Create database
    cfg = DB_CONFIG.copy()
    cfg.pop("database", None)
    conn = mysql.connector.connect(**cfg)
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
    conn.commit()
    cur.close()
    conn.close()
    # Create users table
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username VARCHAR(100) PRIMARY KEY,
            user_id VARCHAR(100),
            salt VARCHAR(64),
            password_hash VARCHAR(128),
            security_question TEXT,
            security_answer_hash VARCHAR(128),
            created_at DATETIME
        )
    """)
    conn.commit()
    cur.close()
    conn.close()
# -----------------------------------------------------
#  FEEDBACK TABLE FIXED
# -----------------------------------------------------
def ensure_feedback_table():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS feedback_data (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100),
            rating INT,
            feedback TEXT,
            submitted_at DATETIME
        )
    """)
    conn.commit()
    cur.close()
    conn.close()
# -----------------------------------------------------
#  LOGIN WINDOW
# -----------------------------------------------------
class Login:
    def __init__(self, root):
        self.root = root
        root.title("Login - Virtual Desktop")
        root.geometry("700x550")
        root.resizable(False, False)
        # Background music
        threading.Thread(target=self.play_music_loop, daemon=True).start()
        # -------- LOGIN BACKGROUND IMAGE -----------
        try:
            img = Image.open(r"F:\BS Computer Science\Python Programming\Project\hackers.jpg")
            img = img.resize((700, 550))
            self.bg_photo = ImageTk.PhotoImage(img)
            Label(root, image=self.bg_photo).place(x=0, y=0, relwidth=1, relheight=1)
        except:
            root.config(bg="#111")
        # -------- LOGIN FRAME ---------------
        frame = Frame(root, bg="black", bd=2, relief=RIDGE)
        frame.place(relx=0.5, rely=0.5, anchor=CENTER)
        Label(frame, text="Username:", fg="white", bg="black", font=("Arial", 12)).grid(row=0, column=0, pady=8, padx=10)
        self.username_entry = Entry(frame, width=30)
        self.username_entry.grid(row=0, column=1, pady=8)
        Label(frame, text="Password:", fg="white", bg="black", font=("Arial", 12)).grid(row=1, column=0, pady=8, padx=10)
        self.password_entry = Entry(frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, pady=8)
        Button(frame, text="Login", width=12, bg="green", fg="white",
               command=self.login).grid(row=2, column=0, pady=10)
        Button(frame, text="Register", width=12, bg="blue", fg="white",
               command=self.open_register).grid(row=2, column=1, pady=10)
        Button(frame, text="Forgot Password", width=20, bg="yellow",
               fg="black", command=self.forgot_password).grid(row=3, column=0, columnspan=2, pady=10)
    # Background music
    def play_music_loop(self):
        while True:
            try:
                playsound(r"F:\BS Computer Science\Python Programming\Project\loi.mp3")
            except:
                pass
    # LOGIN PROCESS
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showwarning("Login", "Enter username and password")
            return
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT salt, password_hash FROM users WHERE username=%s", (username,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            messagebox.showerror("Login Failed", "Account not found")
            return
        salt, stored_hash = row
        _, entered_hash = hash_with_salt(password, salt)
        if entered_hash == stored_hash:
            play_sound(800)
            messagebox.showinfo("Success", "Login Successful")
            self.launch_desktop()
        else:
            play_sound(300)
            messagebox.showerror("Error", "Incorrect Password")
    def open_register(self):
        RegistrationWindow(self.root)
    def forgot_password(self):
        ForgotPasswordWindow(self.root)
    def launch_desktop(self):
        for w in self.root.winfo_children():
            w.destroy()
        Desktop(self.root)
# -----------------------------------------------------
#  REGISTRATION WINDOW
# -----------------------------------------------------
class RegistrationWindow:
    def __init__(self, root):
        self.win = Toplevel(root)
        self.win.title("Register")
        self.win.geometry("450x500")
        self.win.config(bg="#111")
        Label(self.win, text="Create Account", fg="white", bg="#111",
              font=("Arial", 18, "bold")).pack(pady=10)
        frame = Frame(self.win, bg="#111")
        frame.pack(pady=10)
        Label(frame, text="User ID:", fg="white", bg="#111").grid(row=0, column=0, pady=6)
        self.user_id = Entry(frame, width=30)
        self.user_id.grid(row=0, column=1, pady=6)
        Label(frame, text="Username:", fg="white", bg="#111").grid(row=1, column=0, pady=6)
        self.username = Entry(frame, width=30)
        self.username.grid(row=1, column=1, pady=6)
        Label(frame, text="Password:", fg="white", bg="#111").grid(row=2, column=0, pady=6)
        self.password = Entry(frame, width=30, show="*")
        self.password.grid(row=2, column=1, pady=6)
        Label(frame, text="Confirm Password:", fg="white", bg="#111").grid(row=3, column=0, pady=6)
        self.confirm = Entry(frame, width=30, show="*")
        self.confirm.grid(row=3, column=1, pady=6)
        Label(frame, text="Security Question:", fg="white", bg="#111").grid(row=4, column=0, pady=6)
        self.sec_q = Entry(frame, width=30)
        self.sec_q.grid(row=4, column=1, pady=6)
        Label(frame, text="Security Answer:", fg="white", bg="#111").grid(row=5, column=0, pady=6)
        self.sec_a = Entry(frame, width=30)
        self.sec_a.grid(row=5, column=1, pady=6)
        Button(self.win, text="Register", bg="green", fg="white", width=20,
               command=self.register).pack(pady=20)
    def register(self):
        user_id = self.user_id.get().strip()
        username = self.username.get().strip()
        password = self.password.get().strip()
        confirm = self.confirm.get().strip()
        sec_q = self.sec_q.get().strip()
        sec_a = self.sec_a.get().strip()
        if not all([user_id, username, password, confirm, sec_q, sec_a]):
            messagebox.showwarning("Input", "Please fill all fields")
            return
        if password != confirm:
            messagebox.showwarning("Error", "Passwords do not match")
            return
        salt, p_hash = hash_with_salt(password)
        _, ans_hash = hash_with_salt(sec_a, salt=username)
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT username FROM users WHERE username=%s", (username,))
        if cur.fetchone():
            messagebox.showerror("Error", "Username already taken")
            return
        cur.execute("""
            INSERT INTO users (username, user_id, salt, password_hash, security_question,
            security_answer_hash, created_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (username, user_id, salt, p_hash, sec_q, ans_hash, datetime.now()))
        conn.commit()
        cur.close()
        conn.close()
        messagebox.showinfo("Success", "Account Created!")
        play_sound(850)
        self.win.destroy()
        print("\033[1;32m")
print(r"""
 _                _       _   _                 
| |    ___   __ _(_)_ __ | |_(_) ___  _ __  ___ 
| |   / _ \ / _` | | '_ \| __| |/ _ \| '_ \/ __|
| |__| (_) | (_| | | | | | |_| | (_) | | | \__ \
|_____\___/ \__, |_|_| |_|\__|_|\___/|_| |_|___/
             |___/                               

>>> AUTHENTICATION SUCCESSFUL
>>> SYSTEM ACCESS GRANTED
>>> WELCOME USER
""")
print("\033[0m")
# -----------------------------------------------------
#  FORGOT PASSWORD WINDOW
# -----------------------------------------------------
class ForgotPasswordWindow:
    def __init__(self, root):
        self.win = Toplevel(root)
        self.win.title("Recover Password")
        self.win.geometry("400x350")
        self.win.config(bg="#111")

        Label(self.win, text="Recover Password", fg="white", bg="#111",
              font=("Arial", 16)).pack(pady=10)
        frame = Frame(self.win, bg="#111")
        frame.pack()
        Label(frame, text="Username:", fg="white", bg="#111").grid(row=0, column=0, pady=10)
        self.username_entry = Entry(frame, width=30)
        self.username_entry.grid(row=0, column=1, pady=10)
        Button(self.win, text="Get Security Question", width=22,
               command=self.fetch_question).pack(pady=10)
    def fetch_question(self):
        username = self.username_entry.get().strip()
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT security_question FROM users WHERE username=%s", (username,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            messagebox.showerror("Error", "Username not found")
            return
        question = row[0]
        self.ask_answer(username, question)
    def ask_answer(self, username, question):
        for w in self.win.winfo_children():
            w.destroy()
        Label(self.win, text=question, fg="white", bg="#111",
              wraplength=350).pack(pady=10)
        ans_entry = Entry(self.win, width=35)
        ans_entry.pack(pady=10)
        def verify():
            ans = ans_entry.get().strip()
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT security_answer_hash FROM users WHERE username=%s", (username,))
            row = cur.fetchone()
            cur.close()
            conn.close()
            if not row:
                messagebox.showerror("Error", "User not found")
                return
            stored = row[0]
            _, h = hash_with_salt(ans, salt=username)
            if h == stored:
                self.reset_password(username)
            else:
                messagebox.showerror("Error", "Incorrect Answer")
        Button(self.win, text="Submit", width=18, command=verify).pack(pady=10)
    def reset_password(self, username):
        for w in self.win.winfo_children():
            w.destroy()
        Label(self.win, text="Enter New Password", fg="white", bg="#111").pack(pady=10)
        p1 = Entry(self.win, show="*", width=30)
        p1.pack(pady=5)
        Label(self.win, text="Confirm Password", fg="white", bg="#111").pack(pady=10)
        p2 = Entry(self.win, show="*", width=30)
        p2.pack(pady=5)
        def reset():
            if p1.get() != p2.get():
                messagebox.showerror("Error", "Passwords do not match")
                return
            salt, new_hash = hash_with_salt(p1.get())
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("UPDATE users SET salt=%s, password_hash=%s WHERE username=%s",
                        (salt, new_hash, username))
            conn.commit()
            cur.close()
            conn.close()
            messagebox.showinfo("Success", "Password updated!")
            self.win.destroy()
        Button(self.win, text="Reset Password", bg="green", fg="white",
               width=20, command=reset).pack(pady=20)
print("\033[1;36m")  # Cyan color
print(r"""
██████╗ ███████╗███████╗██╗  ██╗████████╗ ██████╗ ██████╗ 
██╔══██╗██╔════╝██╔════╝██║ ██╔╝╚══██╔══╝██╔═══██╗██╔══██╗
██║  ██║█████╗  ███████╗█████╔╝    ██║   ██║   ██║██████╔╝
██║  ██║██╔══╝  ╚════██║██╔═██╗    ██║   ██║   ██║██╔═══╝ 
██████╔╝███████╗███████║██║  ██╗   ██║   ╚██████╔╝██║     
╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝   ╚═╝    ╚═════╝ ╚═╝     
=================== VIRTUAL DESKTOP ===================
[1] User Logged In
[2] Services Running
[3] Emulator Active
Type command to continue...
""")
print("\033[0m")
class Desktop:
    def __init__(self, root):
        self.root = root
        root.title("Hacking Bot")
        root.attributes("-fullscreen", True)
        # ---- Load Default Wallpaper ----
        try:
            img = Image.open(r"F:\BS Computer Science\Python Programming\Project\log.jpg")
            img = img.resize((self.root.winfo_screenwidth(), self.root.winfo_screenheight()))
            self.bg_photo = ImageTk.PhotoImage(img)
        except:
            self.bg_photo = None

        # ---- Create ONE wallpaper label (always stays at bottom) ----
        self.bg_label = Label(root, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_label.lower()       # keep behind everything

        # ---------------- TASKBAR ----------------
        taskbar = Frame(root, bg="black", height=60)
        taskbar.pack(side=BOTTOM, fill=X)

        # Power menu
        shutdown_btn = Menubutton(taskbar, text="⏻ Power",
                                  bg="#333", fg="white",
                                  font=("Arial", 10, "bold"),
                                  relief=RAISED)
        shutdown_btn.menu = Menu(shutdown_btn, tearoff=0, bg="#333", fg="white")
        shutdown_btn.menu.add_command(label="Shutdown", command=self.shutdown)
        shutdown_btn.menu.add_command(label="Sleep", command=self.sleep)
        shutdown_btn["menu"] = shutdown_btn.menu
        shutdown_btn.pack(side=LEFT, padx=10)

        # Buttons in taskbar
        center = Frame(taskbar, bg="black")
        center.pack()

        btn_style = {"bg": "#333", "fg": "white", "width": 15, "height": 2}

        Button(center, text="ToolKits", command=self.open_this_pc, **btn_style).pack(side=LEFT, padx=8)
        Button(center, text="Game Panel", command=self.game_panel, **btn_style).pack(side=LEFT, padx=8)
        Button(center, text="Media Player", command=self.media_player, **btn_style).pack(side=LEFT, padx=8)
        Button(center, text="Web Browser", command=self.web_browser, **btn_style).pack(side=LEFT, padx=8)
        Button(center, text="Control Panel", command=self.control_panel, **btn_style).pack(side=LEFT, padx=8)

    # ---- CORRECT CHANGE WALLPAPER METHOD ----
    def change_background(self, path):
        try:
            img = Image.open(path)
            img = img.resize((self.root.winfo_screenwidth(), self.root.winfo_screenheight()))
            self.bg_photo = ImageTk.PhotoImage(img)

            # *** Update label instead of creating new ***
            self.bg_label.config(image=self.bg_photo)
            self.bg_label.lower()  # keep behind buttons

        except Exception as e:
            messagebox.showerror("Error", f"Failed to change background:\n{e}")

    # ---------------- Other Functions ----------------
    def open_this_pc(self):
        pc_window = Toplevel(self.root)
        pc_window.title("ToolKits")
        pc_window.geometry("850x540")
        pc_window.config(bg="#111")

        Label(pc_window, text="Toolkits", bg="#111", fg="white",
              font=("Arial", 18, "bold")).pack(pady=10)

        btn_container = Frame(pc_window, bg="#111")
        btn_container.pack(fill=BOTH, expand=True, padx=12, pady=12)

        btn_style = {
            "width": 18, "height": 3,
            "bg": "#222", "fg": "white",
            "font": ("Arial", 10, "bold"),
            "activebackground": "#444"
        }

        print("\033[1;32m")  # Green terminal style

        print(r"""
██╗    ██╗██╗███████╗██╗     ███████╗
██║    ██║██║██╔════╝██║     ██╔════╝
██║ █╗ ██║██║█████╗  ██║     █████╗  
██║███╗██║██║██╔══╝  ██║     ██╔══╝  
╚███╔███╔╝██║██║     ███████╗███████╗
 ╚══╝╚══╝ ╚═╝╚═╝     ╚══════╝╚══════╝

███████╗███████╗ ██████╗██╗   ██╗██████╗ ██╗████████╗██╗   ██╗
██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██║╚══██╔══╝╚██╗ ██╔╝
███████╗█████╗  ██║     ██║   ██║██████╔╝██║   ██║    ╚████╔╝ 
╚════██║██╔══╝  ██║     ██║   ██║██╔══██╗██║   ██║     ╚██╔╝  
███████║███████╗╚██████╗╚██████╔╝██║  ██║██║   ██║      ██║   
╚══════╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝   ╚═╝      ╚═╝   

>>> WIFI SECURITY TESTING MODE
>>> ETHICAL LAB ENVIRONMENT
>>> AUTHORIZED USE ONLY
""")

        print("\033[0m")


        def wifi_tool():
         try:
             from wifi_stealer import steal_wifi_credentials
             win = Toplevel(self.root)
             steal_wifi_credentials(win, self)
         except Exception as e:
            messagebox.showerror("Error", f"Failed to open Control Panel:\n{e}")
            play_sound(800)

        def whatsapp_tool():
         try:
             from crasher import steal_whatsapp_contacts
             win = Toplevel(self.root)
             steal_whatsapp_contacts(win, self)
         except Exception as e:
            messagebox.showerror("Error", f"Failed to open Control Panel:\n{e}")
            play_sound(800)

        def python_terminal():
            term = Toplevel(pc_window)
            term.title("All Hacks Python Terminal")
            term.geometry("600x400")
            term.config(bg="#000")
        # ---------------------------------------------------
        def open_kali_linux():
            try:
            # Path to VirtualBox executable
             vbox_path = r"C:\Program Files\Oracle\VirtualBox\VirtualBox.exe"
            # Name of your Kali Linux VM in VirtualBox
             vm_name = "Kali Linux"
            
            # Start the VM
             subprocess.Popen([vbox_path, "--startvm", vm_name])
             messagebox.showinfo("Kali Linux", "Starting Kali Linux VM...")
            except FileNotFoundError:
             messagebox.showerror("Error", "VirtualBox not found. Please install VirtualBox first.")
            except Exception as e:
             messagebox.showerror("Error", f"Failed to open Kali Linux:\n{e}")
             play_sound(800)

        def open_bluestacks():
            try:
                # Path to BlueStacks 5 executable
                bluestacks_path = r"C:\Program Files\BlueStacks_nxt\HD-Player.exe"
                
                # Start BlueStacks 5
                subprocess.Popen(bluestacks_path)
                messagebox.showinfo("BlueStacks 5", "Starting BlueStacks 5...")
            except FileNotFoundError:
                messagebox.showerror("Error", "BlueStacks 5 not found. Please install BlueStacks 5 first.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open BlueStacks 5:\n{e}")
                play_sound(800)

        def open_phishing_link():
            try:
             chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
             subprocess.Popen([chrome_path, "https://docs.google.com/spreadsheets/d/1Tp7eWGl1wZprh8Yp4LtlLaMzbmwttCPaESrltflDvF4/edit?gid=0#gid=0"])
            except FileNotFoundError:
             messagebox.showerror("Error", "Google Chrome not found")
            except Exception as e:
             messagebox.showerror("Error", f"Failed to open link:\n{e}")

        tools = [
            ("WiFi Stealer (Sim)", wifi_tool),
            ("WhatsApp Number UnBanned",open_bluestacks),
            ("Phishing Links", open_phishing_link),
            ("Wifi Cracking", open_bluestacks),
            ("Location Hack", lambda: messagebox.showinfo("Location Hack", "Running Location Hack...")),
            ("Phone Reset", lambda: messagebox.showinfo("Phone Reset", "Running Phone Reset...")),
            ("Galary Hack", lambda: messagebox.showinfo("Galary Hack", "Running Galary Hack...")),
            ("Corrupt System", lambda: messagebox.showinfo("Corrupt System", "Running Corrupt System...")),
            ("Kali linux", open_kali_linux),
            ("Easy paisa fake", open_bluestacks)
        ]
        cols = 4
        row = col = 0

        for label, cmd in tools:
            btn = Button(btn_container, text=label, command=cmd, **btn_style)
            btn.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            btn_container.grid_columnconfigure(col, weight=1)

            col += 1
            if col >= cols:
                col = 0
                row += 1

        Button(pc_window, text="Back", bg="#333", fg="white",
               font=("Arial", 11, "bold"), width=14,
               command=pc_window.destroy).pack(pady=10)

    def game_panel(self):
        game_window = Toplevel(self.root)
        game_window.title("Game Panel")
        game_window.geometry("400x300")
        game_window.config(bg="#111")
        
        Label(game_window, text="Select a Game", fg="white", bg="#111",
              font=("Arial", 14, "bold")).pack(pady=20)
        
        def open_tic_tac_toe():
            try:
                from Tic_Tac_Toe import tic_tac_toe_game
                win = Toplevel(self.root)
                tic_tac_toe_game(win, self)
                game_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open Tic Tac Toe:\n{e}")
                play_sound(800)
        
        def open_snake():
            try:
                from snake_game import SnakeGame
                win = Toplevel(self.root)
                SnakeGame(win)
                win.protocol("WM_DELETE_WINDOW", lambda: [win.destroy(), game_window.destroy()])
                game_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open Snake game:\n{e}")
                play_sound(800)
        
        Button(game_window, text="Tic Tac Toe", width=20, bg="#222", fg="white",
               command=open_tic_tac_toe).pack(pady=10)
        Button(game_window, text="Snake Game", width=20, bg="#222", fg="white",
               command=open_snake).pack(pady=10)
        Button(game_window, text="Close", width=20, bg="#333", fg="white",
               command=game_window.destroy).pack(pady=10)
   

    def media_player(self):
     messagebox.showinfo("Media Player", "Launching Media Player...")
    
    def web_browser(self):
        messagebox.showinfo("Web Browser", "Launching built-in browser...")
    def control_panel(self):
        try:
            from control_panel import ControlPanel
            win = Toplevel(self.root)
            ControlPanel(win, self)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open Control Panel:\n{e}")

    def shutdown(self):
        if messagebox.askyesno("Shutdown", "Do you want to shutdown?"):
            self.feedback()

    def sleep(self):
        messagebox.showinfo("Sleep", "System entered sleep mode...")
        time.sleep(1)
        messagebox.showinfo("Awake", "Resumed!")

    def feedback(self):
        win = Toplevel(self.root)
        win.title("Feedback")
        win.geometry("350x400")
        win.config(bg="#111")

        Label(win, text="Your Name:", fg="white", bg="#111").pack(pady=5)
        name = Entry(win, width=30)
        name.pack()

        Label(win, text="Rating (1-5):", fg="white", bg="#111").pack(pady=5)
        rating = Entry(win, width=10)
        rating.pack()

        Label(win, text="Feedback:", fg="white", bg="#111").pack(pady=5)
        text = Text(win, width=35, height=5)
        text.pack()

        def submit():
            r = rating.get()
            if not r.isdigit() or not (1 <= int(r) <= 5):
                messagebox.showerror("Error", "Invalid rating")
                return

            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO feedback_data (username, rating, feedback, submitted_at)
                VALUES (%s,%s,%s,%s)
            """, (name.get() or "Anonymous", int(r), text.get("1.0", END), datetime.now()))
            conn.commit()
            cur.close()
            conn.close()

            messagebox.showinfo("Saved", "Feedback saved!")
            self.root.destroy()

        Button(win, text="Submit", width=20, bg="green",
               fg="white", command=submit).pack(pady=15)
        Button(win, text="Cancel", width=20, bg="red",
               fg="white", command=lambda:[win.destroy(), self.root.destroy()]).pack()
#---------------------Runing code -----------------------
if __name__ == "__main__":
    ensure_database_and_tables()
    ensure_feedback_table()

    root = Tk()
    Login(root)
    root.mainloop()