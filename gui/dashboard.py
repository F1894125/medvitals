from tkinter import ttk, messagebox
from db.operations import (
    get_all_patients, delete_patient,
    get_all_appointments, delete_appointment
)
from utils.logger import setup_logger
from .forms import PatientFormWindow, AppointmentFormWindow


logger = setup_logger("dashboard")

class DashboardWindow:
    """
    GUI class for the dashboard, accessible post successful login.
    """
    def __init__(self, root, on_logout_callback):
        """
        Initializes the dashboard window layout and tabbed interface.
        """
        self.root = root
        self.root.title("MedVitals - Dashboard")
        self.root.geometry("800x600")
        self.on_logout = on_logout_callback

        logger.info("Initializing dashboard window...")

        top_bar = ttk.Frame(self.root, padding=(10, 10, 10, 0))
        top_bar.pack(fill="x")

        ttk.Label(
            top_bar,
            text="MedVitals Management System",
            font=("Helvetica", 16, "bold"),
        ).pack(side="left", expand=True)

        ttk.Button(
            top_bar, text="Logout", command=self.attempt_logout
        ).pack(side="right", padx=(10, 0))

        notebook = ttk.Notebook(self.root)
        notebook.pack(expand=True, fill="both", padx=10, pady=10)

        tab_patients = ttk.Frame(notebook)
        notebook.add(tab_patients, text="Patient Directory")
        self.setup_patients_tab(tab_patients)

        tab_appointments = ttk.Frame(notebook)
        notebook.add(tab_appointments, text="Appointments")
        self.setup_appointments_tab(tab_appointments)

        logger.info("Dashboard window initialized successfully.")

    def attempt_logout(self) -> None:
        """
        Prompts the user for confirmation and triggers the logout callback.
        """
        confirm = messagebox.askyesno("Logout", "Are you sure you want to log out?")
        if confirm:
            logger.info("User confirmed logout. Redirecting to login window.")
            self.on_logout()
    
    def setup_patients_tab(self, parent: ttk.Frame):
        """
        Sets up the layout and widgets for the patient directory tab.

        Args:
            parent (ttk.Frame): The parent frame for the tab.
        """
        logger.info("Setting up patient directory tab...")

        columns = ("ID", "Full Name", "Phone", "Date of Birth")
        self.tree_patients = ttk.Treeview(parent, columns=columns, show="headings")

        self.tree_patients.column("ID", width=50, anchor="center")
        self.tree_patients.column("Full Name", width=200)
        self.tree_patients.column("Phone", width=120, anchor="center")
        self.tree_patients.column("Date of Birth", width=120, anchor="center")
        
        for col in columns:
            self.tree_patients.heading(col, text=col)    
        self.tree_patients.pack(expand=True, fill="both", pady=(10, 5))

        self.tree_patients.bind(
            "<Double-1>",
            lambda event: self.open_patient_form(is_edit=True)
        )

        ctrl_frame = ttk.Frame(parent)
        ctrl_frame.pack(fill="x", pady=5)
        
        ttk.Button(
            ctrl_frame, text="Add Patient", command=lambda: self.open_patient_form(is_edit=False)
        ).pack(side="left", padx=5)
        ttk.Button(
            ctrl_frame, text="Edit Patient", command=lambda: self.open_patient_form(is_edit=True)
        ).pack(side="left", padx=5)
        ttk.Button(
            ctrl_frame, text="Delete Patient", command=self.delete_patient_record
        ).pack(side="left", padx=5)
        ttk.Button(
            ctrl_frame, text="Refresh Patient Data", command=self.load_patients
        ).pack(side="right", padx=5)

        self.load_patients()

    def load_patients(self):
        """
        Fetches patient records from the database and populates them in the treeview.
        """
        logger.info("Loading patient records...")
        for row in self.tree_patients.get_children():
            self.tree_patients.delete(row) # Clear existing data
        logger.info("Cleared existing patient records from the treeview.")
        
        patients = get_all_patients()

        if patients is None:
            logger.error("Failed to retrieve patient records from the database.")
            messagebox.showerror("Error", "Failed to retrieve patient records from the database.")
            return
        
        logger.info(f"Retrieved {len(patients)} patient records from the database.")

        for patient in patients:
            self.tree_patients.insert("", "end", values=patient)

        logger.info(f"Successfully displayed {len(patients)} patient records.")

    def open_patient_form(self, is_edit: bool) -> None:
        """
        Opens the patient form window for adding or editing a patient.

        Args:
            is_edit (bool): True if editing an existing patient,
            False if adding a new patient.
        """
        patient_id = None
        if is_edit:
            selected = self.tree_patients.selection()
            if not selected:
                messagebox.showwarning("Selection Required", "Please select a patient to edit.")
                logger.warning("No patient selected for editing.")
                return
            patient_id = self.tree_patients.item(selected[0])['values'][0]
            logger.info(f"Editing patient with ID {patient_id}")

        PatientFormWindow(self.root, on_success=self.load_patients, patient_id=patient_id)
        logger.info(f"Opened patient form window for {'editing' if is_edit else 'adding'} a patient.")

    def delete_patient_record(self):
        """
        Prompts the user for confirmation and deletes the selected patient record.
        """
        selected = self.tree_patients.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a patient to delete.")
            logger.warning("No patient selected for deletion.")
            return
        
        patient_id = self.tree_patients.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this patient?"):
            success, msg = delete_patient(patient_id)
            if success:
                self.load_patients()
            else:
                messagebox.showerror("Error", msg)

    def setup_appointments_tab(self, parent: ttk.Frame):
        """
        Sets up the layout and widgets for the appointments tab.
        
        Args:
            parent (ttk.Frame): The parent frame for the tab.
        """
        logger.info("Setting up appointments tab...")
        
        columns = ("Appointment ID", "Patient Name", "Date", "Status")
        self.tree_appointments = ttk.Treeview(parent, columns=columns, show="headings")

        self.tree_appointments.column("Appointment ID", width=100, anchor="center")
        self.tree_appointments.column("Patient Name", width=200)
        self.tree_appointments.column("Date", width=120, anchor="center")
        self.tree_appointments.column("Status", width=120, anchor="center")
        
        for col in columns:
            self.tree_appointments.heading(col, text=col)    
        self.tree_appointments.pack(expand=True, fill="both", pady=(10, 5))
        
        self.tree_appointments.bind(
            "<Double-1>",
            lambda event: self.open_appointment_form(is_edit=True)
        )
        
        ctrl_frame = ttk.Frame(parent)
        ctrl_frame.pack(fill="x", pady=5)
        
        ttk.Button(
            ctrl_frame, text="Add Appointment", command=lambda: self.open_appointment_form(is_edit=False)
        ).pack(side="left", padx=5)
        ttk.Button(
            ctrl_frame, text="Edit Appointment", command=lambda: self.open_appointment_form(is_edit=True)
        ).pack(side="left", padx=5)
        ttk.Button(
            ctrl_frame, text="Delete Appointment", command=self.delete_appointment_record
        ).pack(side="left", padx=5)
        ttk.Button(
            ctrl_frame, text="Refresh Appointment Data", command=self.load_appointments
        ).pack(side="right", padx=5)
        
        self.load_appointments()

    def load_appointments(self):
        """
        Fetches appointment records from the database and populates them in the treeview.
        """
        logger.info("Loading appointment records...")
        for row in self.tree_appointments.get_children():
            self.tree_appointments.delete(row) # Clear existing data
        logger.info("Cleared existing appointment records from the treeview.")
        
        appointments = get_all_appointments()

        if appointments is None:
            logger.error("Failed to retrieve appointment records from the database.")
            messagebox.showerror("Error", "Failed to retrieve appointment records from the database.")
            return
        
        logger.info(f"Retrieved {len(appointments)} appointment records from the database.")

        for appointment in appointments:
            self.tree_appointments.insert("", "end", values=appointment)

        logger.info(f"Successfully displayed {len(appointments)} appointment records.")

    def open_appointment_form(self, is_edit: bool) -> None:
        """
        Opens the appointment form window for adding or editing an appointment.

        Args:
            is_edit (bool): True if editing an existing appointment,
            False if adding a new appointment.
        """
        appointment_id = None
        if is_edit:
            selected = self.tree_appointments.selection()
            if not selected:
                messagebox.showwarning("Selection Required", "Please select an appointment to edit.")
                logger.warning("No appointment selected for editing.")
                return
            appointment_id = self.tree_appointments.item(selected[0])['values'][0]
            logger.info(f"Editing appointment with ID {appointment_id}")

        AppointmentFormWindow(self.root, on_success=self.load_appointments, appointment_id=appointment_id)
        logger.info(f"Opened appointment form window for {'editing' if is_edit else 'adding'} an appointment.")

    def delete_appointment_record(self):
        """
        Prompts the user for confirmation and deletes the selected appointment record.
        """
        selected = self.tree_appointments.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select an appointment to delete.")
            logger.warning("No appointment selected for deletion.")
            return
        
        appointment_id = self.tree_appointments.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this appointment?"):
            success, msg = delete_appointment(appointment_id)
            if success:
                self.load_appointments()
            else:
                messagebox.showerror("Error", msg)