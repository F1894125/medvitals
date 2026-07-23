from tkinter import ttk, messagebox
from db.operations import get_all_patients
from utils.logger import setup_logger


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
        ttk.Label(tab_appointments, text="Appointment Scheduler goes here...").pack(pady=20)

    def attempt_logout(self) -> None:
        """
        Prompts the user for confirmation and triggers the logout callback.
        """
        confirm = messagebox.askyesno("Logout", "Are you sure you want to log out?")
        if confirm:
            logger.info("User confirmed logout. Redirecting to login window.")
            self.on_logout()
    
    def setup_patients_tab(self, parent):
        """
        Sets up the layout and widgets for the patient directory tab.

        Args:
            parent (ttk.Frame): The parent frame for the tab.
        """
        logger.info("Setting up patient directory tab...")

        columns = ("ID", "Name", "Phone")
        self.tree = ttk.Treeview(parent, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            
        self.tree.pack(expand=True, fill="both", pady=10)
        
        ttk.Button(parent, text="Refresh Data", command=self.load_patients).pack()
        self.load_patients()

    def load_patients(self):
        """
        Fetches patient records from the database and populates them in the treeview.
        """
        logger.info("Loading patient records...")
        for row in self.tree.get_children():
            self.tree.delete(row) # Clear existing data
        logger.info("Cleared existing patient records from the treeview.")
        
        patients = get_all_patients()

        if patients is None:
            logger.error("Failed to retrieve patient records from the database.")
            messagebox.showerror("Error", "Failed to retrieve patient records from the database.")
            return
        
        logger.info(f"Retrieved {len(patients)} patient records from the database.")

        for patient in patients:
            self.tree.insert("", "end", values=patient)

        logger.info(f"Successfully loaded {len(patients)} patient records.")