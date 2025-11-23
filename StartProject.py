#! /usr/bin/env python
# -*- coding: utf-8 -*-

import sys
try:
    import Tkinter as tk
except ImportError:
    import tkinter as tk

try:
    import ttk
    py3 = False
except ImportError:
    import tkinter.ttk as ttk
    py3 = True

import os
import Detection  # viewer GUI after detection
import Home       # keep if you have an admin Home.py

def vp_start_gui():
    """Starting point when module is the main routine."""
    global val, w, root
    global prog_location

    prog_call = sys.argv[0]
    prog_location = os.path.split(prog_call)[0]

    root = tk.Tk()
    top = Toplevel1(root)
    root.mainloop()


w = None


def create_Toplevel1(root, *args, **kwargs):
    global w, w_win, rt
    global prog_location

    prog_call = sys.argv[0]
    prog_location = os.path.split(prog_call)[0]

    rt = root
    w = tk.Toplevel(root)
    top = Toplevel1(w)
    return (w, top)


def destroy_Toplevel1():
    global w
    w.destroy()
    w = None


class Toplevel1:
    def __init__(self, top=None):

        # ---------------- EXIT SYSTEM ----------------
        def btnExit(event):
            top.destroy()
            sys.exit()

        # ---------------- RUN DETECTION SCRIPT (FOLDER MODE) ----------------
        def run_detection_script():
            print("\n➡ Running LaneTrafficRuleDetectorImg.py (Folder Mode)...\n")
            os.system("python LaneTrafficRuleDetectorImg.py")

            # After detection finishes, open results viewer
            print("\n➡ Opening Detection Results Viewer...\n")
            Detection.vp_start_gui()

        # ---------------- LOGIN CHECK ----------------
        def loginCheck():
            userName = self.txtUsername.get().strip()
            password = self.txtPassword.get().strip()

            if not userName or not password:
                self.lblCredintialChk.config(text="Please provide all details")
                return "Denied"

            # Lane user login
            if userName.lower() == "lane" and password == "pass123":
                top.destroy()
                run_detection_script()
                return "Access"

            # Admin login (if Home.py exists)
            if userName.lower() == "admin" and password == "pass123":
                return "Admin"

            self.lblCredintialChk.config(text="Incorrect Username or Password")
            return "Denied"

        # ---------------- ADMIN MODE BUTTON ----------------
        def btnCompression(event):
            result = loginCheck()
            if result == "Admin":
                top.destroy()
                try:
                    Home.vp_start_gui()
                except Exception:
                    pass

        # ---------------- GUI LAYOUT ----------------

        _bgcolor = '#d9d9d9'
        font11 = ("Courier New", 13)

        top.geometry("905x620")
        top.title("Traffic Rule Violation Detection System")
        top.configure(background=_bgcolor)

        # Center window
        windowWidth = 905
        windowHeight = 620
        positionRight = int(root.winfo_screenwidth() / 2 - windowWidth / 2)
        positionDown = int(root.winfo_screenheight() / 2 - windowHeight / 2)
        top.geometry("+{}+{}".format(positionRight, positionDown))

        # Background Image (optional)
        self.Label1 = tk.Label(top)
        self.Label1.place(relx=0, rely=0, width=905, height=620)
        try:
            photo_location = os.path.join("images", "back - Copy.png")
            self._img0 = tk.PhotoImage(file=photo_location)
            self.Label1.configure(image=self._img0)
        except:
            self.Label1.config(bg="#d9d9d9")

        # Username Input
        self.txtUsername = tk.Entry(top, font=font11, justify="center")
        self.txtUsername.place(relx=0.125, rely=0.350, height=44, relwidth=0.281)

        # Password Input
        self.txtPassword = tk.Entry(top, font=font11, justify="center", show="*")
        self.txtPassword.place(relx=0.125, rely=0.478, height=44, relwidth=0.281)

        # Credential Status Label
        self.lblCredintialChk = tk.Label(
            top, bg="white", fg="#ff0f3f", font=("Segoe UI", 10, "bold")
        )
        self.lblCredintialChk.place(relx=0.120, rely=0.580, height=34, width=260)

        # Start System Button
        self.btnComparission = tk.Button(top, bg="white")
        self.btnComparission.place(relx=0.22, rely=0.650, height=86, width=86)
        try:
            icon_location = os.path.join("images", "Algorithm-comparisson_icon.png")
            self._img2 = tk.PhotoImage(file=icon_location)
            self.btnComparission.configure(image=self._img2)
        except:
            self.btnComparission.configure(text="START")

        self.btnComparission.bind("<Button-1>", btnCompression)

        # Label under button
        self.lblCredintial = tk.Label(
            top, bg="white", fg="blue", text="Start System", font=("Segoe UI", 10, "bold")
        )
        self.lblCredintial.place(relx=0.22, rely=0.790, height=34, width=86)

        # Logout Button
        self.btnLogOut = tk.Button(
            top, text="Log Out", bg="blue", fg="white", font=("Segoe UI", 10, "bold")
        )
        self.btnLogOut.place(relx=0.1580, rely=0.860, height=35, width=200)
        self.btnLogOut.bind("<Button-1>", btnExit)


vp_start_gui()
