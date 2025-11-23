#! /usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
import glob
import csv
from datetime import datetime

try:
    import Tkinter as tk
except ImportError:
    import tkinter as tk
from tkinter import messagebox

try:
    import ttk
    py3 = False
except ImportError:
    import tkinter.ttk as ttk
    py3 = True

import Detection_support
import yagmail


def vp_start_gui():
    global val, w, root
    global prog_location
    prog_call = sys.argv[0]
    prog_location = os.path.split(prog_call)[0]
    root = tk.Tk()
    Detection_support.set_Tk_var()
    top = Detection(root)
    Detection_support.init(root, top)
    root.mainloop()


w = None


def create_Detection(root, *args, **kwargs):
    global w, w_win, rt
    global prog_location
    prog_call = sys.argv[0]
    prog_location = os.path.split(prog_call)[0]
    rt = root
    w = tk.Toplevel(root)
    Detection_support.set_Tk_var()
    top = Detection(w)
    Detection_support.init(w, top, *args, **kwargs)
    return (w, top)


def destroy_Detection():
    global w
    w.destroy()
    w = None


# =====================================================
# FINAL UPDATED DETECTION GUI (WORKS WITH laneOutput/*.txt)
# =====================================================
class Detection:
    def __init__(self, top=None):

        self.index = 0
        self.ChallanImg = 0

        # EMAIL LOGIN
        # Credentials are read from environment variables or email_config.json (if present).
        # To avoid storing passwords in source, set CHALLAN_EMAIL_USER and CHALLAN_EMAIL_PASS
        import json
        import os

        # Read credentials from environment variables (recommended)
        email_user = os.environ.get('CHALLAN_EMAIL_USER')
        email_pass = os.environ.get('CHALLAN_EMAIL_PASS')

        # optional SMTP config
        smtp_host = os.environ.get('CHALLAN_SMTP_HOST')
        smtp_port = os.environ.get('CHALLAN_SMTP_PORT')
        smtp_tls = os.environ.get('CHALLAN_SMTP_TLS')

        # store on self for later test button
        self.email_user = email_user
        self.email_pass = email_pass
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_tls = smtp_tls

        # Fallback: try reading a local config file (not committed)
        cfg_path = os.path.join(os.path.dirname(__file__), 'email_config.json')
        if os.path.exists(cfg_path):
            try:
                with open(cfg_path, 'r') as cf:
                    cfg = json.load(cf)
                    email_user = email_user or cfg.get('user')
                    email_pass = email_pass or cfg.get('password')
                    smtp_host = smtp_host or cfg.get('host')
                    smtp_port = smtp_port or cfg.get('port')
                    smtp_tls = smtp_tls or cfg.get('use_tls')
                    # update self values
                    self.email_user = email_user
                    self.email_pass = email_pass
                    self.smtp_host = smtp_host
                    self.smtp_port = smtp_port
                    self.smtp_tls = smtp_tls
            except Exception:
                pass

        self.yag = None
        if email_user and email_pass:
            # determine SMTP settings to use for verification
            host = smtp_host or 'smtp.gmail.com'
            port = int(smtp_port) if smtp_port else 587
            use_tls = True
            if isinstance(smtp_tls, str):
                use_tls = smtp_tls.lower() in ('1', 'true', 'yes')
            elif isinstance(smtp_tls, bool):
                use_tls = smtp_tls

            # Verify SMTP credentials with smtplib before creating yagmail client.
            try:
                import smtplib
                server = smtplib.SMTP(host, port, timeout=10)
                server.ehlo()
                if use_tls:
                    server.starttls()
                    server.ehlo()
                server.login(email_user, email_pass)
                server.quit()

                # credentials look valid — create yagmail client for sending
                try:
                    # pass host/port to yagmail so it matches verification
                    self.yag = yagmail.SMTP(email_user, email_pass, host=host, port=port)
                except Exception:
                    self.yag = None
            except Exception:
                # authentication failed; leave self.yag as None so GUI shows helpful message
                self.yag = None

        # Load new YOLO output folder
        self.listFiles = sorted(glob.glob("laneOutput/*.txt"))

        if len(self.listFiles) == 0:
            messagebox.showerror("Error", "No detection results found in laneOutput/")
            return

        # --------------------------
        # SEND CHALLAN FUNCTION
        # --------------------------
        def sendChalan(event):

            try:
                if self.ChallanImg >= len(self.listFiles):
                    messagebox.showerror("Error", "No more challan files.")
                    return

                data = open(self.listFiles[self.ChallanImg]).read().split('\n')
                img_path = data[0]

                helmet = self.cmbHelmetStatus.get()
                plate = self.txtPlateNumber.get()
                pax = self.txtPassengers.get()

                amount = 0
                challan_html = ""

                # Rule calculations
                if helmet == "Not Wearing":
                    amount += 500
                    challan_html += "<br><b>Not Wearing Helmet (500 Rs)</b>"

                if pax.isdigit() and int(pax) >= 3:
                    amount += 1000
                    challan_html += "<br><b>3 Passengers (1000 Rs)</b>"

                msg = (
                    "Hi User,<br><br>You have violated:<br>"
                    + challan_html +
                    "<br><br>Total Fine: <b>" + str(amount) + " Rs</b>"
                )

                qr_path = os.path.join("qr", "QR_CODE.jpeg")
                if not os.path.exists(qr_path):
                    messagebox.showerror("Error", "Missing QR_CODE.jpeg inside /qr/")
                    return

                if not self.yag:
                    help_msg = (
                        "Email not configured or authentication failed.\n"
                        "Set the environment variables CHALLAN_EMAIL_USER and CHALLAN_EMAIL_PASS (use a Gmail App Password),\n"
                        "or create email_config.json with keys 'user' and 'password'.\n\n"
                        "Google help: https://support.google.com/accounts/answer/185833"
                    )
                    messagebox.showerror("Error", help_msg)
                    return

                try:
                    self.yag.send(
                        to="omkarjavali11@gmail.com",
                        subject="Traffic Violation Challan",
                        contents=msg,
                        attachments=[img_path, qr_path]
                    )

                    messagebox.showinfo("Success", "Challan sent successfully!")
                except Exception as e:
                    # Provide a helpful hint when Gmail rejects username/password (535)
                    err = str(e)
                    hint = ''
                    if '535' in err or 'Username and Password not accepted' in err or 'BadCredentials' in err:
                        hint = (
                            "\n\nHint: Gmail no longer allows plain username/password for less-secure apps.\n"
                            "Create an App Password and set it as CHALLAN_EMAIL_PASS, or use an SMTP provider.\n"
                            "See: https://support.google.com/accounts/answer/185833"
                        )
                    messagebox.showerror("Error", "Mail sending failed: " + err + hint)

            except Exception as e:
                messagebox.showerror("Error", str(e))

        # --------------------------
        # TEST EMAIL FUNCTION
        # --------------------------
        def testEmail(event):
            # Reads credentials already loaded into self.email_user/self.email_pass
            user = getattr(self, 'email_user', None)
            pwd = getattr(self, 'email_pass', None)

            # If not present, try reading the same fallback config used above
            if not pwd:
                cfg_path = os.path.join(os.path.dirname(__file__), 'email_config.json')
                if os.path.exists(cfg_path):
                    try:
                        with open(cfg_path, 'r') as cf:
                            cfg = json.load(cf)
                            user = user or cfg.get('user')
                            pwd = pwd or cfg.get('password')
                    except Exception as e:
                        messagebox.showerror('Error', 'Failed to read email_config.json: ' + str(e))
                        return

            if not user or not pwd:
                messagebox.showerror('Error', 'No email credentials found. Set CHALLAN_EMAIL_USER and CHALLAN_EMAIL_PASS or create email_config.json')
                return

            try:
                import smtplib
                host = getattr(self, 'smtp_host', None) or 'smtp.gmail.com'
                port = int(getattr(self, 'smtp_port', None)) if getattr(self, 'smtp_port', None) else 587
                smtp_tls_val = getattr(self, 'smtp_tls', None)
                use_tls = True
                if isinstance(smtp_tls_val, str):
                    use_tls = smtp_tls_val.lower() in ('1', 'true', 'yes')
                elif isinstance(smtp_tls_val, bool):
                    use_tls = smtp_tls_val

                server = smtplib.SMTP(host, port, timeout=15)
                server.ehlo()
                if use_tls:
                    server.starttls()
                    server.ehlo()
                server.login(user, pwd)
                server.quit()
                messagebox.showinfo('Success', f'SMTP login succeeded — credentials look valid for {host}:{port}.')
            except Exception as e:
                err = str(e)
                hint = ''
                if '535' in err or 'Username and Password not accepted' in err or 'BadCredentials' in err:
                    hint = ('\n\nHint: Gmail often blocks plain username/password logins. Create an App Password (requires 2-Step Verification) and use it as CHALLAN_EMAIL_PASS.\nSee: https://support.google.com/accounts/answer/185833')
                messagebox.showerror('Error', 'SMTP login failed: ' + err + hint)

        # --------------------------
        # SHOW NEXT OUTPUT
        # --------------------------
        def showOutput(event):

            try:
                if self.index >= len(self.listFiles):
                    messagebox.showinfo("Done", "No more records.")
                    return

                data = open(self.listFiles[self.index]).read().split("\n")

                img_path = data[0]
                hel = data[1]
                lp_status = data[2]
                lp_number = data[3]
                passengers = data[4]

                # Load image
                if os.path.exists(img_path):
                    self.img = tk.PhotoImage(file=img_path)
                    self.lblRider.configure(image=self.img)
                else:
                    self.lblRider.configure(text="Image Missing")

                # Helmet status
                if hel == "True":
                    self.cmbHelmetStatus.set("Wearing")
                elif hel == "False":
                    self.cmbHelmetStatus.set("Not Wearing")
                else:
                    self.cmbHelmetStatus.set("Not Found")

                # LP status
                if lp_status == "True":
                    self.cmbPlateStatus.set("Visible")
                elif lp_status == "False":
                    self.cmbPlateStatus.set("Not Visible")
                else:
                    self.cmbPlateStatus.set("Not Found")

                # LP Number
                self.txtPlateNumber.delete(0, "end")
                if lp_number != "None":
                    self.txtPlateNumber.insert(0, lp_number)

                # Passengers
                self.txtPassengers.delete(0, "end")
                self.txtPassengers.insert(0, passengers)

                self.index += 1
                self.ChallanImg += 1

            except Exception as e:
                messagebox.showerror("Error", str(e))

        # =========================================================
        # EXCEL GENERATION
        # =========================================================
        def generate_excel():

            os.makedirs("excels", exist_ok=True)

            now = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            filename = f"excels/{now}_output.csv"

            with open(filename, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Helmet', 'Plate Visible', 'Plate Number', 'Passengers'])

                for f in self.listFiles:
                    d = open(f).read().split("\n")
                    writer.writerow([
                        d[1],
                        d[2],
                        d[3],
                        d[4]
                    ])

        generate_excel()

        # =========================================================
        # GUI DESIGN
        # =========================================================

        _bgcolor = "#d9d9d9"
        font16 = ("Segoe UI", 16)

        top.geometry("1469x907+100+50")
        top.title("Traffic Violation System")
        top.configure(background=_bgcolor)
        top.state("zoomed")

        self.Label1 = tk.Label(top, text="Smart Traffic Violation Detection System",
                               background=_bgcolor, font=("Schadow BT", 32))
        self.Label1.place(relx=0.05, rely=0.02)

        # Rider Image
        self.lblRider = tk.Label(top, background="#d2d2d2")
        self.lblRider.place(relx=0.03, rely=0.12, width=650, height=700)

        # Right panel
        self.Frame1 = tk.Frame(top, background=_bgcolor, relief="groove", borderwidth=2)
        self.Frame1.place(relx=0.50, rely=0.12, width=700, height=700)

        # Helmet
        tk.Label(self.Frame1, text="Helmet Status:", background=_bgcolor, font=font16)\
            .place(relx=0.05, rely=0.05)
        self.cmbHelmetStatus = ttk.Combobox(self.Frame1, values=["Wearing", "Not Wearing", "Not Found"])
        self.cmbHelmetStatus.place(relx=0.55, rely=0.05, width=250)

        # Plate Status
        tk.Label(self.Frame1, text="Plate Status:", background=_bgcolor, font=font16)\
            .place(relx=0.05, rely=0.18)
        self.cmbPlateStatus = ttk.Combobox(self.Frame1, values=["Visible", "Not Visible", "Not Found"])
        self.cmbPlateStatus.place(relx=0.55, rely=0.18, width=250)

        # Plate Number
        tk.Label(self.Frame1, text="Plate Number:", background=_bgcolor, font=font16)\
            .place(relx=0.05, rely=0.32)
        self.txtPlateNumber = tk.Entry(self.Frame1, font=font16)
        self.txtPlateNumber.place(relx=0.55, rely=0.32, width=250)

        # Passengers
        tk.Label(self.Frame1, text="Passengers:", background=_bgcolor, font=font16)\
            .place(relx=0.05, rely=0.45)
        self.txtPassengers = tk.Entry(self.Frame1, font=font16)
        self.txtPassengers.place(relx=0.55, rely=0.45, width=250)

        # Buttons
        btnNext = tk.Button(self.Frame1, text="Next Image", command=lambda: showOutput(None),
                            font=font16, width=15)
        btnNext.place(relx=0.10, rely=0.70)

        btnSend = tk.Button(self.Frame1, text="Send Challan", command=lambda: sendChalan(None),
                            font=font16, width=15)
        btnSend.place(relx=0.55, rely=0.70)

        btnTest = tk.Button(self.Frame1, text="Test Email", command=lambda: testEmail(None),
                    font=font16, width=15)
        btnTest.place(relx=0.33, rely=0.70)

        btnExit = tk.Button(self.Frame1, text="EXIT", background="red",
                            fg="white", command=top.destroy, font=font16)
        btnExit.place(relx=0.33, rely=0.86)

        # Show first record immediately
        showOutput(None)
