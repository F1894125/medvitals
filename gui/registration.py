import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from utils.logger import setup_logger
from utils.helpers import validate_password_registration
from db.operations import create_new_staff_member


logger = setup_logger("registration")

class RegistrationWindow:
    """
    GUI class for new staff registration window.
    """
    def __init__(self, root, on_success_callback, on_cancel_callback):
        """
        Initializes the registration window layout and widgets.

        Args:
            root (tk.Tk): The root window.
            on_success_callback: A callback function to trigger
            the transition to the login window after successful
            registration.
        """
        self.root = root
        self.root.title("MedVitals - Staff Registration")
        self.root.geometry("300x340")
        self.on_success = on_success_callback
        self.on_cancel = on_cancel_callback

        logger.info("Initializing registration window...")

        assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
        logo_path = os.path.join(assets_dir, "medvitals_logo.jpg")

        if os.path.exists(logo_path):
            resized_logo = Image.open(logo_path).resize((64, 64), Image.Resampling.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(resized_logo)
            self.root.iconphoto(False, self.logo_img)
            logger.info(f"Logo loaded successfully from '{logo_path}'.")
        else:
            logger.warning(f"Logo not found at '{logo_path}'.")
            self.logo_img = None

        frame = ttk.Frame(self.root, padding=20)
        frame.pack(expand=True, fill="both")

        if self.logo_img:
            ttk.Label(frame, image=self.logo_img).pack(pady=(0, 10))

        ttk.Label(frame, text="Username:").pack(anchor="w")
        self.entry_username = ttk.Entry(frame)
        self.entry_username.pack(fill="x", pady=2)

        ttk.Label(frame, text="Role:").pack(anchor="w")
        self.entry_role = ttk.Combobox(
            frame, values=["Doctor", "Nurse", "Receptionist"], state="readonly"
        )
        self.entry_role.pack(fill="x", pady=2)

        ttk.Label(frame, text="Password:").pack(anchor="w")
        self.entry_password = ttk.Entry(frame, show="*")
        self.entry_password.pack(fill="x", pady=2)

        ttk.Label(frame, text="Confirm Password:").pack(anchor="w")
        self.entry_confirm_password = ttk.Entry(frame, show="*")
        self.entry_confirm_password.pack(fill="x", pady=2)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=15)

        ttk.Button(
            btn_frame, text="Register", command=self.attempt_registration
        ).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(
            btn_frame, text="Back to Login", command=self.on_cancel
        ).pack(side="right", expand=True, fill="x", padx=2)

        logger.info("Registration window initialized.")

    def attempt_registration(self):
        """
        Attempts to register a new staff member.
        """
        username = self.entry_username.get()
        role = self.entry_role.get()
        password = self.entry_password.get()
        confirm_password = self.entry_confirm_password.get()

        if not username:
            logger.error("Empty username, registration attempt aborted.")
            messagebox.showerror("Error", "Please enter a username.")
            return None

        if not role:
            logger.error("Empty role, registration attempt aborted.")
            messagebox.showerror("Error", "Please select a role.")
            return None

        is_valid, messages = validate_password_registration(password, confirm_password)
        if not is_valid:
            logger.error(f"Invalid password, registration attempt aborted: {messages}")
            messagebox.showerror("Error", messages)
            return None

        created, message = create_new_staff_member(username, password, role)
        if created:
            logger.info(f"New staff member '{username}' created successfully.")
            messagebox.showinfo("Success", "Registration successful! You can now log in.")
            self.on_success()
        else:
            logger.error(f"Failed to create new staff member '{username}', registration attempt aborted.")
            messagebox.showerror("Error", "Registration failed. Please try again.")