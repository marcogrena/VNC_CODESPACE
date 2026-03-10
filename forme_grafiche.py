import tkinter as tk

# Crea la finestra principale
root = tk.Tk()
root.title("Cerchi e Quadrati")

# Crea un canvas dove disegnare
canvas = tk.Canvas(root, width=400, height=300, bg="white")
canvas.pack()

# Disegna alcuni cerchi (oval)
canvas.create_oval(50, 50, 150, 150, fill="red", outline="black")
canvas.create_oval(200, 50, 300, 150, fill="blue", outline="black")

# Disegna alcuni quadrati (rectangle)
canvas.create_rectangle(50, 180, 150, 280, fill="green", outline="black")
canvas.create_rectangle(200, 180, 300, 280, fill="yellow", outline="black")

# Avvia il loop principale della finestra
root.mainloop()