import tkinter as tk

print("Launching basic window...")
root = tk.Tk()
root.title("Test")
root.geometry("300x200")
tk.Label(root, text="Tkinter is working!").pack()
root.mainloop()
