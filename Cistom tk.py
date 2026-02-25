import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import datetime
from PIL import Image
from tkcalendar import Calendar
import mysql.connector
from tkinter import ttk

# Appearance settings
ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue") # Themes: "blue" (standard), "green", "dark-blue")

def submit():
    name = name_var.get().strip()
    mobile = mobile_var.get().strip()
    barber = barber_cb.get().strip()
    appt_date = date_var.get().strip()
    appt_time = time_var.get().strip()

    # 1. View all data fields
    if not name or not mobile or barber == "Select Barber" or not appt_date or not appt_time:
        messagebox.showwarning("Incomplete", "Please fill in all the details and submit.")
        return

    try:
        # 2. XAMPP MySQL Database එකට Connect වීම
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="salon_db"
        )
        cursor = conn.cursor()

        #3. Checking if you have booked in advance
        #Checks if the relevant date, time, and barber are the same
        check_query = "SELECT * FROM appointments WHERE appt_date = %s AND appt_time = %s AND barber_name = %s"
        cursor.execute(check_query, (appt_date, appt_time, barber))
        result = cursor.fetchone()

        if result:
            # If there is a result, it means it has already been booked.
            messagebox.showerror(
                "Already Booked",
                f"Sorry! {appt_date} දින {appt_time} Date {barber} An appointment has already been made for.\n Please choose another time or barber."
            )
        else:
            #4. If there is no booking, save the new data to the database.
            insert_query = "INSERT INTO appointments (customer_name, mobile, barber_name, appt_date, appt_time) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(insert_query, (name, mobile, barber, appt_date, appt_time))
            conn.commit()  #Saving changes

            info = f"Name: {name}\nMobile: {mobile}\nBarber: {barber}\nDate: {appt_date}\nTime: {appt_time}"
            messagebox.showinfo("Success", f"Your time slot has been booked successfully.!\n\n{info}")

            # Deleting data from the form (only if necessary)
            clear_all()

    except mysql.connector.Error as err:
        #
        messagebox.showerror("Database Error", f"Error connecting to database.:\n{err}")

    finally:
        # Displaying an error if unable to connect to the database
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def view_appointments():

    view_win = ctk.CTkToplevel(root)
    view_win.title("All Appointments")
    view_win.geometry("800x400")
    view_win.grab_set()  # You cannot click on the main window until you close this window.
    view_win.after(100, lambda: view_win.focus())


    style = ttk.Style()
    style.theme_use("default")
    style.configure("Treeview",
                    background="#2a2d2e",
                    foreground="white",
                    rowheight=30,
                    fieldbackground="#343638",
                    borderwidth=0)
    style.map('Treeview', background=[('selected', '#22559b')])

    style.configure("Treeview.Heading",
                    background="#565b5e",
                    foreground="white",
                    font=("Arial", 10, "bold"))


    columns = ("ID", "Name", "Mobile", "Barber", "Date", "Time")
    tree = ttk.Treeview(view_win, columns=columns, show="headings")


    tree.heading("ID", text="ID")
    tree.column("ID", width=50, anchor="center")

    tree.heading("Name", text="Customer Name")
    tree.column("Name", width=180, anchor="w")

    tree.heading("Mobile", text="Mobile Number")
    tree.column("Mobile", width=120, anchor="center")

    tree.heading("Barber", text="Barber")
    tree.column("Barber", width=150, anchor="center")

    tree.heading("Date", text="Date")
    tree.column("Date", width=100, anchor="center")

    tree.heading("Time", text="Time")
    tree.column("Time", width=100, anchor="center")

    tree.pack(fill="both", expand=True, padx=20, pady=20)

    # 4. Importing data from the database and putting it into the table
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="salon_db",
            charset="utf8mb4"
        )
        cursor = conn.cursor()

        # Query to get all appointments
        cursor.execute("SELECT * FROM appointments")
        rows = cursor.fetchall()

        # Inserting row by row into the table
        for row in rows:
            tree.insert("", tk.END, values=row)

        conn.close()
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"දත්ත ලබාගැනීමේ දෝෂයක්:\n{err}")

def clear_all():
    name_var.set("")
    mobile_var.set("")
    barber_cb.set("Select Barber")
    date_var.set("")

    time_var.set("")

def open_time_picker():
    tp = ctk.CTkToplevel(root)
    tp.title("Select Time")
    tp.geometry("300x250")
    tp.resizable(False, False)
    tp.after(100, lambda: tp.focus())
    tp.grab_set()

    ctk.CTkLabel(tp, text="Hour (00-23):").grid(row=0, column=0, padx=20, pady=10, sticky="w")
    hour_values = [f"{i:02d}" for i in range(0,24)]
    hour_cb = ctk.CTkComboBox(tp, values=hour_values, width=100)
    hour_cb.grid(row=0, column=1, padx=10, pady=10)
    hour_cb.set(datetime.datetime.now().strftime("%H"))

    ctk.CTkLabel(tp, text="Minute (00-59):").grid(row=1, column=0, padx=20, pady=10, sticky="w")
    min_values = [f"{i:02d}" for i in range(0,60,5)]
    min_cb = ctk.CTkComboBox(tp, values=min_values, width=100)
    min_cb.grid(row=1, column=1, padx=10, pady=10)
    cur_min = int(datetime.datetime.now().strftime("%M"))
    nearest = f"{(cur_min//5)*5:02d}"
    min_cb.set(nearest)

    def set_time():
        h = hour_cb.get()
        m = min_cb.get()
        if not h or not m:
            messagebox.showwarning("Select", "Select both hour and minute.")
            return
        time_var.set(f"{h}:{m}")
        tp.destroy()

    ctk.CTkButton(tp, text="OK", width=100, command=set_time).grid(row=2, column=0, padx=10, pady=20)
    ctk.CTkButton(tp, text="Cancel", width=100, fg_color="gray", command=tp.destroy).grid(row=2, column=1, padx=10, pady=20)

def select_date():
    dp_window = ctk.CTkToplevel(root)
    dp_window.title("Select Date")
    dp_window.geometry("300x300")
    dp_window.grab_set()
    dp_window.after(100, lambda: dp_window.focus())

    # Calendar (this works now that Calendar has been imported)
    cal = Calendar(dp_window, selectmode='day', year=2024, month=5, day=22, date_pattern='yyyy-mm-dd')
    cal.pack(pady=20)

    def set_date():
        date_var.set(cal.get_date())
        dp_window.destroy()

    ctk.CTkButton(dp_window, text="OK", command=set_date).pack(pady=10)

# ===== main window =====
root = ctk.CTk()
root.title("Salon Bena - Book Your Day ❤️")
root.geometry("900x600")
root.resizable(False, False)
icon = tk.PhotoImage(file="icon.png")
root.after(200, lambda: root.iconphoto(False, icon))


side_img = ctk.CTkImage(light_image=Image.open("Image Left.png"),
                        size=(350, 600))

# Variables
name_var = ctk.StringVar()
mobile_var = ctk.StringVar()
date_var = tk.StringVar()
time_var = ctk.StringVar()

# Main Frame (Padding fix)
main_frame = ctk.CTkFrame(root, border_color="#B3FBFF", border_width=2)
main_frame.pack(fill="both", expand=True, padx=20, pady=20)

# 1. Left Frame (Image)
left_frame = ctk.CTkFrame(main_frame, width=350, corner_radius=0)
left_frame.pack(side="left", fill="both")

image_label = ctk.CTkLabel(left_frame, image=side_img, text="")
image_label.pack()

# 2. Right Frame
right_frame = ctk.CTkFrame(main_frame, fg_color="transparent", border_color="#721372", border_width=2)
right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

# Left labels column
labels = ["Name", "Mobile Number", "Select Barber", "Appointment Date", "Time"]
for i, text in enumerate(labels):
    lbl = ctk.CTkLabel(right_frame, text=text)
    lbl.grid(row=i, column=0, sticky="w", padx=(20,20), pady=12)

# Inputs column
name_entry = ctk.CTkEntry(right_frame, textvariable=name_var, width=300, border_color="#1FA5FF", border_width=1)
name_entry.grid(row=0, column=1, sticky="w", pady=12)

mobile_entry = ctk.CTkEntry(right_frame, textvariable=mobile_var, width=250, border_color="#1FA5FF", border_width=1)
mobile_entry.grid(row=1, column=1, sticky="w", pady=12)

# Barber combobox
barber_options = ["Cbinthaka Kumara", "Yohan Sandeepa", "Ushan Gunasekara"]
barber_cb = ctk.CTkComboBox(right_frame, values=barber_options, width=250, border_color="#1FA5FF", border_width=1)
barber_cb.grid(row=2, column=1, sticky="w", pady=12)
barber_cb.set("Select Barber")

# DateEntry (Using tkcalendar)
date_display = ctk.CTkEntry(right_frame, textvariable=date_var, width=150, state="readonly", border_color="#1FA5FF", border_width=1)
date_display.grid(row=3, column=1, sticky="w", padx=(0,10))

date_btn = ctk.CTkButton(right_frame, text="Pick Date", width=100, command=select_date)
date_btn.grid(row=3, column=1, padx = 175)

# Time display + button
time_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
time_frame.grid(row=4, column=1, sticky="w", pady=12)

time_display = ctk.CTkEntry(time_frame, textvariable=time_var, width=150, state="readonly", border_color="#1FA5FF", border_width=1)
time_display.grid(row=0, column=0, padx=(0,10))

time_btn = ctk.CTkButton(time_frame, text="Select Time", width=120, command=open_time_picker)
time_btn.grid(row=0, column=1)

# Buttons: Clear Data and Submit
buttons_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
buttons_frame.grid(row=6, column=0, columnspan=2, pady=40)

clear_btn = ctk.CTkButton(buttons_frame, text="Clear Data", fg_color="#E74C3C", hover_color="#C0392B", command=clear_all, corner_radius=32)
clear_btn.grid(row=0, column=0, padx=30)

submit_btn = ctk.CTkButton(buttons_frame, text="Submit", fg_color="#2ECC71", hover_color="#27AE60", command=submit, corner_radius=32)
submit_btn.grid(row=0, column=1, padx=20)

# View Appointments Button
view_btn = ctk.CTkButton(right_frame, text="View All Appointments", command=view_appointments, fg_color="#311FFF", hover_color="#1F7CFF", height=40, border_color="#2FEEBE", border_width=2)
view_btn.grid(row=7, column=0, columnspan=2, pady=(10, 30)) # grid

name_entry.focus()

root.mainloop()