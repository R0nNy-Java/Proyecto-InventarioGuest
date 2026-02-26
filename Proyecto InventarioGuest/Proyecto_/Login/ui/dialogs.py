import tkinter as tk
from tkinter import messagebox
from core.tts import speak

def confirm_logout(root) -> bool:
    res = messagebox.askyesno("Confirmación", "¿Está seguro de querer cerrar sesión?")
    speak("Cierre de sesión" + (" confirmado" if res else " cancelado"))
    return res

def alert(title, message):
    messagebox.showinfo(title, message)
    speak(message)

def error(title, message):
    messagebox.showerror(title, message)
    speak(message)


def confirm_exit(root) -> bool:
    res = messagebox.askyesno("Salir", "¿Desea cerrar Inventario Guest?")
    speak("Salida del sistema " + ("confirmada" if res else "cancelada"))
    return res
