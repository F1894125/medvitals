import tkinter as tk
from gui.login import LoginWindow
from gui.dashboard import DashboardWindow
from gui.registration import RegistrationWindow
from utils.logger import setup_logger

logger = setup_logger("main")

class MedVitalsApp:
    """
    Main application class for managing the root window 
    and switching between different GUI views.
    """
    
    def __init__(self) -> None:
        """
        Initializes the main Tkinter application and sets the initial view.
        """
        logger.info("Starting MedVitals Application instance.")
        self.root = tk.Tk()
        self.show_login()

        logger.info("MedVitals Application instance started successfully.")

    def show_login(self) -> None:
        """
        Clears current widgets and displays the Login Window.
        """
        logger.info("Rendering Login Window view.")
        
        for widget in self.root.winfo_children():
            widget.destroy()
            
        LoginWindow(
            self.root,
            on_success_callback=self.show_dashboard,
            on_register_callback=self.show_registration
        )

    def show_registration(self) -> None:
        """
        Clears current widgets and displays the Registration Window.
        """
        logger.info("Rendering Registration Window view.")
        
        for widget in self.root.winfo_children():
            widget.destroy()
            
        RegistrationWindow(
            self.root,
            on_success_callback=self.show_login,
            on_cancel_callback=self.show_login
        )

    def show_dashboard(self) -> None:
        """
        Clears current widgets and displays the main Dashboard Window.
        """
        logger.info("Rendering Dashboard Window view.")
        
        for widget in self.root.winfo_children():
            widget.destroy()
            
        DashboardWindow(self.root, on_logout_callback=self.show_login)

    def run(self) -> None:
        """
        Starts the Tkinter main event loop.
        """
        logger.info("Entering Tkinter main loop. Application is now running.")
        self.root.mainloop()
        logger.info("MedVitals Application closed gracefully by user.")


if __name__ == "__main__":
    app = MedVitalsApp()
    app.run()