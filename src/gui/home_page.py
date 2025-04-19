import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import pathlib

current_path = pathlib.Path(__file__).parent.resolve()
PHOTO_PATH = str(current_path.parent.parent / 'Chess_pieces') + '/'

class HomePage:
    def __init__(self, root=None):
        if root is None:
            self.root = tk.Tk()
        else:
            self.root = root
            
        self.root.title('Chess Game')
        self.root.geometry('600x500')
        self.root.config(bg='#2c3e50')
        
        self.game_mode = tk.StringVar(value="human")
        self.callback = None
        
        self._create_widgets()
        
    def _create_widgets(self):
        # Main frame
        main_frame = tk.Frame(self.root, bg='#2c3e50', padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)
        
        # Title
        title_label = tk.Label(main_frame, text="Chess Game", 
                              font=("Arial", 24, "bold"),
                              fg='white', bg='#2c3e50')
        title_label.pack(pady=(0, 30))
        
        # Try to load chess logo
        try:
            self.logo = ImageTk.PhotoImage(file=PHOTO_PATH + 'Chess_kdt60.png')
            
            logo_label = tk.Label(main_frame, image=self.logo, bg='#2c3e50')
            logo_label.pack(pady=(0, 30))
        except:
            # Logo not found, display text instead
            logo_label = tk.Label(main_frame, text="♞ ♟ ♚ ♛ ♝ ♜", 
                                 font=("Arial", 30),
                                 fg='white', bg='#2c3e50')
            logo_label.pack(pady=(0, 30))
        
        # Mode selection frame
        mode_frame = tk.Frame(main_frame, bg='#2c3e50', pady=20)
        mode_frame.pack(fill=tk.X)
        
        mode_label = tk.Label(mode_frame, text="Select Game Mode:", 
                             font=("Arial", 14),
                             fg='white', bg='#2c3e50')
        mode_label.pack(anchor=tk.W, pady=(0, 10))
        
        # Radio buttons for game mode
        human_radio = tk.Radiobutton(mode_frame, text="Human vs Human", 
                                    variable=self.game_mode, value="human",
                                    font=("Arial", 12),
                                    fg='white', bg='#2c3e50',
                                    selectcolor='#34495e')
        human_radio.pack(anchor=tk.W, pady=5)
        
        bot_radio = tk.Radiobutton(mode_frame, text="Human vs Bot", 
                                  variable=self.game_mode, value="bot",
                                  font=("Arial", 12),
                                  fg='white', bg='#2c3e50',
                                  selectcolor='#34495e')
        bot_radio.pack(anchor=tk.W, pady=5)
        
        # Start button
        start_button = tk.Button(main_frame, text="Start Game", 
                               command=self.start_game,
                               font=("Arial", 14, "bold"),
                               bg='#27ae60', fg='white',
                               padx=20, pady=10,
                               activebackground='#2ecc71')
        start_button.pack(pady=30)
        
    def start_game(self):
        if self.callback:
            self.callback(self.game_mode.get())
        else:
            print("Callback not set")
            
    def set_callback(self, callback):
        """Set the callback function to be called when the start button is pressed"""
        self.callback = callback
        
    def show(self):
        """Show the home page"""
        self.root.mainloop()
        
    def hide(self):
        """Hide the home page"""
        self.root.withdraw()
        
    def destroy(self):
        """Destroy the home page"""
        self.root.destroy()
    