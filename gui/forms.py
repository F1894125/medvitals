import os
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk, messagebox
from db.operations import (
    add_patient, get_patient_by_id, get_all_patients, update_patient,
    add_appointment, get_appointment_by_id, update_appointment
)
from utils.logger import setup_logger
from utils.helpers import validate_patient_details, validate_appointment_details


logger = setup_logger("forms")

class PatientFormWindow(tk.Toplevel):
    def __init__(self, parent: tk.Tk, on_success, patient_id: str|None = None):
        """
        Initializes the patient form window layout and widgets.

        Args:
            parent (tk.Tk): The root window.
            on_success: A callback function to trigger the transition
            to the dashboard after successful form submission.
        """
        super().__init__(parent)
        self.title("Patient Details" if patient_id else "New Patient")
        self.geometry("300x400")
        self.grab_set()

        self.on_success = on_success
        self.patient_id = patient_id

        assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
        logo_path = os.path.join(assets_dir, "patient_logo.jpg")

        if os.path.exists(logo_path):
            resized_logo = Image.open(logo_path).resize((64, 64), Image.Resampling.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(resized_logo)
            self.iconphoto(False, self.logo_img)
            logger.info(f"Logo loaded successfully from '{logo_path}'.")
        else:
            logger.warning(f"Logo not found at '{logo_path}'.")
            self.logo_img = None

        frame = ttk.Frame(self, padding=20)
        frame.pack(expand=True, fill="both")

        if self.logo_img:
            ttk.Label(frame, image=self.logo_img).pack(pady=(0, 10))

        ttk.Label(frame, text="Full Name:").pack(anchor="w")
        self.entry_name = ttk.Entry(frame)
        self.entry_name.pack(fill="x", pady=(0, 10))

        ttk.Label(frame, text="Phone:").pack(anchor="w")
        self.entry_phone = ttk.Entry(frame)
        self.entry_phone.pack(fill="x", pady=(0, 20))

        ttk.Label(frame, text="Date of Birth (YYYY-MM-DD):").pack(anchor="w")
        self.entry_dob = ttk.Entry(frame)
        self.entry_dob.pack(fill="x", pady=(0, 20))

        ttk.Label(frame, text="Medical History (Optional):").pack(anchor="w")
        self.entry_history = tk.Text(frame, height=4, wrap="word")
        self.entry_history.pack(fill="x", pady=(0, 20))

        ttk.Button(frame, text="Submit", command=self.submit).pack(fill="x")

        if self.patient_id:
            self.load_existing_patient()

    def load_existing_patient(self) -> None:
        """
        Loads the details of an existing patient into the form.
        """
        patient = get_patient_by_id(self.patient_id)
        if patient:
            logger.info(f"Patient with ID {self.patient_id} found.")
            self.entry_name.insert(0, patient[1])
            self.entry_phone.insert(0, patient[2])
            self.entry_dob.insert(0, str(patient[3]))
            if patient[4]:
                self.entry_history.insert("1.0", patient[4])
        else:
            logger.warning(f"Patient with ID {self.patient_id} not found.")

    def submit(self) -> None:
        """
        Submits the form data.
        """
        full_name = self.entry_name.get()
        phone = self.entry_phone.get()
        dob = self.entry_dob.get()
        history = self.entry_history.get("1.0", tk.END).strip()

        is_valid, messages = validate_patient_details(full_name, phone, dob)
        if not is_valid:
            logger.error(f"Invalid patient details, form submission aborted: {messages}")
            messagebox.showerror("Error", messages)
            return

        if self.patient_id:
            success, message = update_patient(
                self.patient_id,
                full_name=full_name,
                phone=phone,
                date_of_birth=dob,
                medical_history=history
            )
        else:
            success, message = add_patient(full_name, phone, dob, history)

        if success:
            logger.info(message)
            messagebox.showinfo("Success", message)
            self.on_success()
            self.destroy()
        else:
            logger.error(message)
            messagebox.showerror("Error", message)

class AppointmentFormWindow(tk.Toplevel):
    def __init__(self, parent: tk.Tk, on_success, appointment_id: str|None = None):
        """
        Initializes the appointment form window layout and widgets.

        Args:
            parent (tk.Tk): The root window.
            on_success: A callback function to trigger the transition
            to the dashboard after successful form submission.
        """
        super().__init__(parent)
        self.title("Appointment Details" if appointment_id else "New Appointment")
        self.geometry("350x450")
        self.grab_set() # Prevents interaction with the parent window until the form is closed

        self.on_success = on_success
        self.appointment_id = appointment_id

        assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
        logo_path = os.path.join(assets_dir, "appointment_logo.jpg")

        if os.path.exists(logo_path):
            resized_logo = Image.open(logo_path).resize((64, 64), Image.Resampling.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(resized_logo)
            self.iconphoto(False, self.logo_img)
            logger.info(f"Logo loaded successfully from '{logo_path}'.")
        else:
            logger.warning(f"Logo not found at '{logo_path}'.")
            self.logo_img = None

        frame = ttk.Frame(self, padding=20)
        frame.pack(expand=True, fill="both")

        if self.logo_img:
            ttk.Label(frame, image=self.logo_img).pack(pady=(0, 10))

        ttk.Label(frame, text="Select Patient:").pack(anchor="w")

        patients = get_all_patients()
        self.patient_map = {p[1]: p[0] for p in (patients or [])}

        self.combo_patient = ttk.Combobox(
            frame, values=list(self.patient_map.keys()), state="readonly"
        )
        self.combo_patient.pack(fill="x", pady=(0, 10))

        ttk.Label(frame, text="Date (YYYY-MM-DD):").pack(anchor="w")
        self.entry_date = ttk.Entry(frame)
        self.entry_date.pack(fill="x", pady=(0, 10))

        ttk.Label(frame, text="Cause:").pack(anchor="w")
        self.entry_cause = tk.Text(frame, height=4, wrap="word")
        self.entry_cause.pack(fill="x", pady=(0, 20))

        ttk.Label(frame, text="Status:").pack(anchor="w")
        self.combo_status = ttk.Combobox(
            frame, values=["Scheduled", "Completed", "Cancelled"], state="readonly"
        )
        self.combo_status.pack(fill="x", pady=(0, 20))

        ttk.Button(frame, text="Submit", command=self.submit).pack(fill="x")

        if self.appointment_id:
            self.load_existing_appointment()

    def load_existing_appointment(self) -> None:
        """
        Loads the details of an existing appointment into the form.
        """
        appointment = get_appointment_by_id(self.appointment_id)
        if appointment:
            logger.info(f"Appointment with ID {self.appointment_id} found.")

            # Reverse lookup to get patient name from patient ID
            patient_id = appointment[1]
            patient_name = next(
                (name for name, pid in self.patient_map.items() if pid == patient_id), ""
            )
            self.combo_patient.set(patient_name)

            self.entry_date.insert(0, appointment[2].strftime("%Y-%m-%d"))
            self.entry_cause.insert("1.0", appointment[3])
            self.combo_status.set(appointment[4])
        else:
            logger.warning(f"Appointment with ID {self.appointment_id} not found.")

    def submit(self):
        """
        Submits the form data.
        """
        # Forward lookup to get patient ID from patient name
        patient_name = self.combo_patient.get()
        patient_id = self.patient_map.get(patient_name)

        date = self.entry_date.get().strip()
        cause = self.entry_cause.get("1.0", tk.END).strip()
        status = self.combo_status.get()

        is_valid, messages = validate_appointment_details(date, cause, status)
        if not is_valid:
            logger.error(f"Invalid appointment details, form submission aborted: {messages}")
            messagebox.showerror("Error", messages)
            return

        if self.appointment_id:
            success, message = update_appointment(
                self.appointment_id,
                patient_id=patient_id,
                appointment_date=date,
                cause=cause,
                status=status
            )
        else:
            success, message = add_appointment(patient_id, date, cause, status)

        if success:
            logger.info(message)
            messagebox.showinfo("Success", message)
            self.on_success()
            self.destroy()
        else:
            logger.error(message)
            messagebox.showerror("Error", message)