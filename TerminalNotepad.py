import tkinter as tk
from tkinter import filedialog, messagebox, font
import os

class TerminalNotepad:
    def __init__(self, root):
        self.root = root
        self.root.title("Terminal Notepad")
        try:
            self.root.iconbitmap('icon.ico')
        except:
               pass
        self.root.geometry("1000x700")
        
        # Get Windows version
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            version = kernel32.GetVersion()
            major = version & 0xFF
            minor = (version >> 8) & 0xFF
            build = (version >> 16) & 0xFFFF
            version_number = f"{major}.{minor}.{build}"
        except:
            version_number = "10.0.19045.6466"
        
        # Configure window
        self.root.configure(bg='black')
        
        # Variables
        self.current_file = ""
        self.is_modified = False
        self.text_color = "#00FF00"  # Lime green
        self.font_style = "normal"
        self.font_size = 11
        self.version_number = version_number
        
        # Color mapping
        self.color_map = {
            "red": "#FF5555",
            "orange": "#FFA500",
            "yellow": "#FFFF55",
            "green": "#55FF55",
            "blue": "#55AAFF",
            "violet": "#C878FF",
            "white": "#FFFFFF",
            "lime": "#00FF00"
        }
        
        # Font style mapping
        self.style_map = {
            "bold": "bold",
            "italic": "italic",
            "underline": "underline",
            "strikeout": "overstrike",
            "regular": "normal",
            "normal": "normal"
        }
        
        # Create menu bar
        self.create_menu()
        
        # Create text widget
        self.text = tk.Text(
            root,
            bg='black',
            fg=self.text_color,
            font=("Consolas", self.font_size),
            insertbackground='#00FF00',
            selectbackground='#333333',
            wrap='none',
            highlightthickness=0,
            borderwidth=0
        )
        self.text.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        self.text.bind('<KeyRelease>', self.on_text_change)
        self.text.bind('<Control-s>', lambda e: self.save_file())
        self.text.bind('<Control-o>', lambda e: self.open_file())
        self.text.bind('<Control-n>', lambda e: self.new_file())
        self.text.bind('<Return>', self.check_command)
        
        # Create status bar
        self.status_frame = tk.Frame(root, bg='black', height=30)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(
            self.status_frame,
            text="Ready",
            bg='black',
            fg=self.text_color,
            font=("Consolas", 10),
            anchor='w',
            padx=5,
            pady=5
        )
        self.status_label.pack(fill=tk.BOTH, expand=True)
        
        # Load system info
        self.load_system_info()
        
    def create_menu(self):
        menubar = tk.Menu(self.root, bg='black', fg='#00FF00', font=("Consolas", 10))
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, bg='black', fg='#00FF00', font=("Consolas", 10), tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New (Ctrl+N)", command=self.new_file)
        file_menu.add_command(label="Open (Ctrl+O)", command=self.open_file)
        file_menu.add_command(label="Save (Ctrl+S)", command=self.save_file)
        file_menu.add_command(label="Save As", command=self.save_file_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, bg='black', fg='#00FF00', font=("Consolas", 10), tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo (Ctrl+Z)", command=lambda: self.safe_undo())
        edit_menu.add_command(label="Redo (Ctrl+Y)", command=lambda: self.safe_redo())
        
        # Help menu
        help_menu = tk.Menu(menubar, bg='black', fg='#00FF00', font=("Consolas", 10), tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Commands", command=self.show_help)
    
    def safe_undo(self):
        try:
            self.text.edit_undo()
        except:
            pass
    
    def safe_redo(self):
        try:
            self.text.edit_redo()
        except:
            pass
    
    def load_system_info(self):
        username = os.getenv('USERNAME', 'User')
        header = f"Microsoft Windows [Version {self.version_number}]\n"
        header += "(c) Microsoft Corporation. All rights reserved.\n\n"
        header += f"C:\\Users\\{username}>"
        
        self.text.insert('1.0', header)
        self.is_modified = False
    
    def on_text_change(self, event=None):
        self.is_modified = True
        self.update_status()
    
    def check_command(self, event):
        # Get the current line
        current_line_num = int(self.text.index(tk.INSERT).split('.')[0])
        line_start = f"{current_line_num}.0"
        line_end = f"{current_line_num}.end"
        current_line = self.text.get(line_start, line_end).strip()
        
        # Check for color change command
        if current_line.startswith("/change textcolor to:"):
            color_name = current_line.replace("/change textcolor to:", "").strip().lower()
            if color_name in self.color_map:
                self.text_color = self.color_map[color_name]
                self.text.config(fg=self.text_color)
                self.status_label.config(fg=self.text_color)
                self.status_label.config(text=f"Text color changed to {color_name}")
                self.update_status()
                return "break"
        
        # Check for font style command
        elif current_line.startswith("/change txtstyle to:"):
            style_name = current_line.replace("/change txtstyle to:", "").strip().lower()
            if style_name in self.style_map:
                self.font_style = self.style_map[style_name]
                self.apply_font_style()
                self.status_label.config(text=f"Font style changed to {style_name}")
                return "break"
    
    def apply_font_style(self):
        if self.font_style == "bold":
            new_font = ("Consolas", self.font_size, "bold")
        elif self.font_style == "italic":
            new_font = ("Consolas", self.font_size, "italic")
        elif self.font_style == "underline":
            new_font = ("Consolas", self.font_size, "underline")
        elif self.font_style == "overstrike":
            new_font = ("Consolas", self.font_size, "overstrike")
        else:
            new_font = ("Consolas", self.font_size)
        
        self.text.config(font=new_font)
    
    def new_file(self):
        if self.is_modified:
            response = messagebox.askyesnocancel("New File", "Do you want to save changes?")
            if response is None:
                return
            elif response:
                self.save_file()
        
        self.current_file = ""
        self.text.delete('1.0', tk.END)
        self.load_system_info()
        self.is_modified = False
        self.update_status()
    
    def open_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Text Files", "*.txt"),
                ("Terminal Files", "*.term"),
                ("All Files", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self.text.delete('1.0', tk.END)
                self.text.insert('1.0', content)
                self.current_file = file_path
                self.is_modified = False
                self.update_status()
                self.status_label.config(text=f"Opened: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file:\n{str(e)}")
    
    def save_file(self):
        if not self.current_file:
            self.save_file_as()
        else:
            try:
                with open(self.current_file, 'w', encoding='utf-8') as f:
                    f.write(self.text.get('1.0', tk.END))
                self.is_modified = False
                self.update_status()
                self.status_label.config(text=f"Saved: {os.path.basename(self.current_file)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file:\n{str(e)}")
    
    def save_file_as(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Terminal Files", "*.term"),
                ("All Files", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.text.get('1.0', tk.END))
                self.current_file = file_path
                self.is_modified = False
                self.update_status()
                self.status_label.config(text=f"Saved: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file:\n{str(e)}")
    
    def update_status(self):
        if self.current_file:
            filename = os.path.basename(self.current_file)
        else:
            filename = "Untitled"
        
        modified = "*" if self.is_modified else ""
        
        # Get cursor position
        cursor_pos = self.text.index(tk.INSERT)
        line, col = cursor_pos.split('.')
        
        status_text = f"{filename}{modified} | Line: {line} | Col: {col}"
        self.status_label.config(text=status_text)
    
    def show_help(self):
        help_text = """TERMINAL NOTEPAD - COMMANDS

TEXT COLOR:
/change textcolor to:red
/change textcolor to:orange
/change textcolor to:yellow
/change textcolor to:green
/change textcolor to:blue
/change textcolor to:violet
/change textcolor to:white
/change textcolor to:lime

FONT STYLE:
/change txtstyle to:bold
/change txtstyle to:italic
/change txtstyle to:underline
/change txtstyle to:strikeout
/change txtstyle to:regular

KEYBOARD SHORTCUTS:
Ctrl+N - New File
Ctrl+O - Open File
Ctrl+S - Save File
Ctrl+Z - Undo
Ctrl+Y - Redo

Type a command and press Enter to execute it."""
        messagebox.showinfo("Help - Commands", help_text)

if __name__ == "__main__":
    root = tk.Tk()
    root.configure(bg='black')
    app = TerminalNotepad(root)
    root.mainloop()
