"""
Eye Break Reminder with Window
- Shows a countdown timer window
- Window pops up when it's time for a break
- System tray icon for pause/quit
- Click taskbar icon to show/hide window
"""

import threading
import time
import tkinter as tk
from tkinter import font as tkfont

# You'll need to install pystray and pillow:
# pip install pystray pillow
import pystray
from PIL import Image, ImageDraw

INTERVAL_MINUTES = 20

class EyeBreakReminder:
    def __init__(self):
        self.paused = False
        self.running = True
        self.icon = None
        self.seconds_remaining = INTERVAL_MINUTES * 60
        self.root = None
        self.time_label = None
        self.status_label = None
        self.break_mode = False
        
    def create_icon_image(self, color="green"):
        """Create a simple colored circle icon."""
        size = 64
        image = Image.new('RGB', (size, size), color='black')
        draw = ImageDraw.Draw(image)
        
        # Draw glasses shape (simplified)
        white = (255, 255, 255)
        # Left lens
        draw.ellipse([8, 24, 28, 44], outline=white, width=2)
        # Right lens
        draw.ellipse([36, 24, 56, 44], outline=white, width=2)
        # Bridge
        draw.arc([26, 28, 38, 40], 0, 180, fill=white, width=2)
        # Left arm
        draw.line([8, 30, 2, 26], fill=white, width=2)
        # Right arm
        draw.line([56, 30, 62, 26], fill=white, width=2)
        
        # Add indicator color
        if color == "green":
            draw.ellipse([28, 4, 36, 12], fill=(34, 139, 34))
        elif color == "gray":
            draw.ellipse([28, 4, 36, 12], fill=(169, 169, 169))
        elif color == "red":
            draw.ellipse([28, 4, 36, 12], fill=(220, 20, 60))
            
        return image
    
    def format_time(self, seconds):
        """Format seconds as MM:SS."""
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes:02d}:{secs:02d}"
    
    def show_break_screen(self):
        """Show the break reminder by bringing window to front."""
        self.break_mode = True
        if self.root:
            self.root.deiconify()  # Show if minimized
            self.root.lift()  # Bring to front
            self.root.attributes('-topmost', True)  # Force on top
            self.root.after(100, lambda: self.root.attributes('-topmost', False))  # Then allow other windows
            self.root.focus_force()
            self.update_display()
            # Update tray icon to red during break
            if self.icon:
                self.icon.icon = self.create_icon_image("red")
    
    def end_break(self):
        """End the break and reset the timer."""
        self.break_mode = False
        self.seconds_remaining = INTERVAL_MINUTES * 60
        if self.icon:
            self.icon.icon = self.create_icon_image("green" if not self.paused else "gray")
        self.update_display()
    
    def update_display(self):
        """Update the window display."""
        if not self.root or not self.time_label:
            return
            
        if self.break_mode:
            self.time_label.config(text="00:00", fg="#ff6b6b")
            self.status_label.config(text="Time for an eye break!\nLook outside for a minute 🌳", fg="#ff6b6b")
            self.pause_btn.config(state=tk.DISABLED)
            self.break_btn.pack(pady=10)
        else:
            self.time_label.config(text=self.format_time(self.seconds_remaining), fg="#2ecc71" if not self.paused else "#95a5a6")
            if self.paused:
                self.status_label.config(text="PAUSED", fg="#95a5a6")
            else:
                self.status_label.config(text="until next break", fg="#bdc3c7")
            self.pause_btn.config(state=tk.NORMAL)
            self.break_btn.pack_forget()
    
    def toggle_pause(self, icon=None, item=None):
        """Toggle pause state."""
        if self.break_mode:
            return
        self.paused = not self.paused
        # Update icon color
        if self.icon:
            self.icon.icon = self.create_icon_image("gray" if self.paused else "green")
        # Update button text
        if self.pause_btn:
            self.pause_btn.config(text="Resume" if self.paused else "Pause")
        self.update_display()
        
    def quit_app(self, icon=None, item=None):
        """Quit the application."""
        self.running = False
        if self.root:
            self.root.quit()
            self.root.destroy()
        if icon:
            icon.stop()
    
    def toggle_window(self, icon=None, item=None):
        """Show/hide the main window."""
        if self.root:
            if self.root.state() == 'withdrawn' or self.root.state() == 'iconic':
                self.root.deiconify()
                self.root.lift()
            else:
                self.root.iconify()
    
    def reminder_loop(self):
        """Background thread that handles the reminder timing."""
        while self.running:
            time.sleep(1)
            
            if not self.paused and not self.break_mode:
                self.seconds_remaining -= 1
                
                # Update display every second
                if self.root and self.time_label:
                    try:
                        self.root.after(0, self.update_display)
                    except:
                        pass
                
                if self.seconds_remaining <= 0:
                    self.root.after(0, self.show_break_screen)
    
    def get_menu(self):
        """Create the right-click menu."""
        return pystray.Menu(
            pystray.MenuItem("Show/Hide", self.toggle_window, default=True),
            pystray.MenuItem(
                lambda item: "Resume" if self.paused else "Pause",
                self.toggle_pause
            ),
            pystray.MenuItem("Quit", self.quit_app)
        )
    
    def on_closing(self):
        """Handle window close button - minimize instead of quit."""
        self.root.iconify()
    
    def create_window(self):
        """Create the main timer window."""
        self.root = tk.Tk()
        self.root.title("Eye Break")
        self.root.geometry("300x200")
        self.root.configure(bg="#2c3e50")
        
        # Make window stay on top initially, then allow normal behavior
        self.root.attributes('-topmost', False)
        
        # Handle close button
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Create fonts
        time_font = tkfont.Font(family="Helvetica", size=48, weight="bold")
        status_font = tkfont.Font(family="Helvetica", size=14)
        button_font = tkfont.Font(family="Helvetica", size=11)
        
        # Timer display
        self.time_label = tk.Label(
            self.root, 
            text=self.format_time(self.seconds_remaining),
            font=time_font,
            fg="#2ecc71",
            bg="#2c3e50"
        )
        self.time_label.pack(pady=(20, 5))
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="until next break",
            font=status_font,
            fg="#bdc3c7",
            bg="#2c3e50"
        )
        self.status_label.pack(pady=(0, 15))
        
        # Pause button
        self.pause_btn = tk.Button(
            self.root,
            text="Pause",
            font=button_font,
            command=self.toggle_pause,
            bg="#34495e",
            fg="white",
            activebackground="#4a6278",
            activeforeground="white",
            relief=tk.FLAT,
            padx=20,
            pady=5
        )
        self.pause_btn.pack(pady=5)
        
        # Break complete button (hidden initially)
        self.break_btn = tk.Button(
            self.root,
            text="I'm back!",
            font=button_font,
            command=self.end_break,
            bg="#27ae60",
            fg="white",
            activebackground="#2ecc71",
            activeforeground="white",
            relief=tk.FLAT,
            padx=20,
            pady=5
        )
        # Don't pack yet - shown only during break
        
    def run_tray(self):
        """Run the system tray icon."""
        self.icon = pystray.Icon(
            "eye_break",
            self.create_icon_image("green"),
            "Eye Break Reminder",
            self.get_menu()
        )
        self.icon.run()
    
    def run(self):
        """Start the application."""
        # Create window
        self.create_window()
        
        # Start reminder thread
        reminder_thread = threading.Thread(target=self.reminder_loop, daemon=True)
        reminder_thread.start()
        
        # Start tray icon in separate thread
        tray_thread = threading.Thread(target=self.run_tray, daemon=True)
        tray_thread.start()
        
        print("Eye Break Reminder is running!")
        print(f"You'll be reminded every {INTERVAL_MINUTES} minutes.")
        
        # Run the main window loop
        self.root.mainloop()
        
        # Cleanup
        self.running = False
        if self.icon:
            self.icon.stop()


if __name__ == "__main__":
    app = EyeBreakReminder()
    app.run()
