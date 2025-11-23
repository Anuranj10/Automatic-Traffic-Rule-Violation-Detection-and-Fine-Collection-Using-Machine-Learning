#! /usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import glob
import yagmail
import os
from tkinter import messagebox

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


import Detection_support


def vp_start_gui():
    """Start GUI"""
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
    """Start when imported from another module"""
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


class Detection:
    def __init__(self, top=None):

        self.index = 0
        self.ChallanImg = 0

        # Email client
        self.yag = yagmail.SMTP("autoemailsender2@gmail.com",
                                "tczewxnxfrpviped")

        # ✅ read from laneOutput folder (new)
        self.listFiles = sorted(glob.glob("laneOutput/*.txt"))

        def sendChalan(event):

            try:
                if len(self.listFiles) == 0:
                    messagebox.showerror("Error", "No results available.")
                    return

                if self.ChallanImg >= len(self.listFiles):
                    messagebox.showerror("Error", "No more challans left!")
                    return

                data = open(self.listFiles[self.ChallanImg]).read().split("\n")
                image_path = data[0]

                helmet = self.cmbHelmetStatus.get()
                passengers = self.txtPassengers.get()

                amount = 0
                msg = ""

                if helmet == "Not Wearing":
                    amount += 500
                    msg += "<br>Not Wearing Helmet (500 Rs)"

                if passengers.isdigit() and int(passengers) >= 3:
                    amount += 1000
                    msg += "<br>3 Passengers (1000 Rs)"

                if amount == 0:
                    msg = "<br>No violations found."

                email_content = f"""
                <b>Traffic Rule Violations:</b>
                {msg}
                <br><br>
                <b>Total Fine: {amount} Rs</b>
                """

                self.yag.send(
                    to="iamsahilsk99@gmail.com",
                    subject="Traffic Rule Challan",
                    contents=email_content,
                    attachments=image_path
                )

                messagebox.showinfo("Challan", "Challan sent successfully.")

            except Exception as e:
                messagebox.showerror("Error", str(e))

        def showOutput(event):

            try:
                if len(self.listFiles) == 0:
                    messagebox.showerror("Error", "No output files found.")
                    return

                if self.index >= len(self.listFiles):
                    messagebox.showinfo("Finished", "All images viewed.")
                    return

                data = open(self.listFiles[self.index]).read().split("\n")
                image_path = data[0]

                # Load image
                try:
                    self.img = tk.PhotoImage(file=image_path)
                    self.lblRider.config(image=self.img)
                except:
                    self.lblRider.config(text="Image not found.")

                # helmet
                if data[1] == "True":
                    self.cmbHelmetStatus.set("Wearing")
                elif data[1] == "False":
                    self.cmbHelmetStatus.set("Not Wearing")
                else:
                    self.cmbHelmetStatus.set("Not Found")

                # plate
                if data[2] == "True":
                    self.cmbPlateStatus.set("Visible")
                elif data[2] == "False":
                    self.cmbPlateStatus.set("Not Visible")
                else:
                    self.cmbPlateStatus.set("Not Found")

                # plate number
                self.txtPlateNumber.delete(0, "end")
                if data[3] != "None":
                    self.txtPlateNumber.insert(0, data[3])

                # passengers
                self.txtPassengers.delete(0, "end")
                self.txtPassengers.insert(0, data[4])

                # signal
                if "Breaked" in data[5]:
                    self.cmbSignal.set("Breaked")
                else:
                    self.cmbSignal.set("Not Breaked")

                self.index += 1
                self.ChallanImg += 1

            except Exception as e:
                messagebox.showerror("Error", str(e))

        def close(event):
            top.destroy()

        # -------------------- GUI ------------------------

        top.geometry("1200x800")
        top.title("Violation Results Viewer")
        top.configure(background="#d9d9d9")
        top.state("zoomed")

        self.lblRider = tk.Label(top, bg="#ddd")
        self.lblRider.place(relx=0.02, rely=0.12, width=700, height=700)

        frame = tk.Frame(top, bg="#ddd")
        frame.place(relx=0.55, rely=0.12, width=500, height=700)

        tk.Label(frame, text="Helmet:", bg="#ddd").place(relx=0.1, rely=0.05)
        self.cmbHelmetStatus = ttk.Combobox(frame)
        self.cmbHelmetStatus['values'] = ['Wearing', 'Not Wearing', 'Not Found']
        self.cmbHelmetStatus.place(relx=0.45, rely=0.05)

        tk.Label(frame, text="Plate:", bg="#ddd").place(relx=0.1, rely=0.15)
        self.cmbPlateStatus = ttk.Combobox(frame)
        self.cmbPlateStatus['values'] = ['Visible', 'Not Visible', 'Not Found']
        self.cmbPlateStatus.place(relx=0.45, rely=0.15)

        tk.Label(frame, text="Plate Number:", bg="#ddd").place(relx=0.1, rely=0.25)
        self.txtPlateNumber = tk.Entry(frame)
        self.txtPlateNumber.place(relx=0.45, rely=0.25)

        tk.Label(frame, text="Passengers:", bg="#ddd").place(relx=0.1, rely=0.35)
        self.txtPassengers = tk.Entry(frame)
        self.txtPassengers.place(relx=0.45, rely=0.35)

        tk.Label(frame, text="Signal:", bg="#ddd").place(relx=0.1, rely=0.45)
        self.cmbSignal = ttk.Combobox(frame)
        self.cmbSignal['values'] = ['Breaked', 'Not Breaked']
        self.cmbSignal.place(relx=0.45, rely=0.45)

        self.btnNextImage = tk.Button(frame, text="Next Image")
        self.btnNextImage.place(relx=0.1, rely=0.65, width=150, height=50)
        self.btnNextImage.bind("<Button-1>", showOutput)

        self.btnSendChallan = tk.Button(frame, text="Send Challan")
        self.btnSendChallan.place(relx=0.55, rely=0.65, width=150, height=50)
        self.btnSendChallan.bind("<Button-1>", sendChalan)

        self.btnExit = tk.Button(frame, text="Exit", bg="red", fg="white")
        self.btnExit.place(relx=0.33, rely=0.80, width=150, height=50)
        self.btnExit.bind("<Button-1>", close)

        # auto show first
        showOutput(None)


vp_start_gui()
