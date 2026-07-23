import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from db.operations import verify_login
from utils.logger import setup_logger


logger = setup_logger("login")

class LoginWindow:
    """
    GUI class for the staff authentication window.
    """
    def __init__(self, root, on_success_callback, on_register_callback):
        """
        Initializes the login window layout and widgets.

        Args:
            root (tk.Tk): The root window.
            on_success_callback: A callback function to trigger
            the transition to the dashboard after successful login.
            on_register_callback: A callback function to trigger
            the transition to the registration window.
        """
        self.root = root
        self.root.title("MedVitals - Staff Login")
        self.root.geometry("300x340")
        self.on_success = on_success_callback
        self.on_register = on_register_callback

        logger.info("Initializing login window...")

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
        self.entry_username.pack(fill="x", pady=5)

        ttk.Label(frame, text="Password:").pack(anchor="w")
        self.entry_password = ttk.Entry(frame, show="*")
        self.entry_password.pack(fill="x", pady=5)

        ttk.Button(
            frame, text="Login", command=self.attempt_login
        ).pack(fill="x", pady=10)
        ttk.Button(
            frame, text="Register", command=self.on_register
        ).pack(fill="x")

        logger.info("Login window initialized successfully.")

    def attempt_login(self):
        username = self.entry_username.get()
        password = self.entry_password.get()

        logger.info(f"Login button clicked by user '{username}'...")

        if not username or not password:
            logger.error("Empty username or password, login attempt aborted.")
            messagebox.showerror("Error", "Please enter both username and password.")
            return None
        
        role = verify_login(username, password)
        if role:
            logger.info(f"User '{username}' authenticated successfully, role: '{role}'.")
            messagebox.showinfo("Success", f"Welcome back! Logged in as {role}.")
            self.on_success()
        else:
            logger.error(f"Authentication failed for user '{username}', login attempt aborted.")
            messagebox.showerror("Error", "Invalid username or password.")