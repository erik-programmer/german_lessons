import tkinter as tk
import random
import json
from enum import Enum
from tkinter import ttk
from datetime import datetime


class User(Enum):
    MARK = 1
    ERIK = 2


class GermanLessonForm:
    def __init__(self, root, user: User, callback):
        self.user = user
        data = json.load(open(f"{self.user.name.lower()}.json"))
        self.callback = callback
        self.correct = 0
        self.incorrect = 0
        self.dictionary: list[str] = data["words"]
        self.frame = tk.Frame(root)
        self.entry_text = tk.StringVar()
        self.textbox = tk.Entry(
            self.frame,
            textvariable=self.entry_text,
            disabledforeground="black",
        )
        self.textbox.bind("<Return>", lambda _: self.button_pressed())
        self.smile_label = tk.Label(self.frame)
        self.label = tk.Label(self.frame)
        self.button = tk.Button(
            self.frame, text="Go", command=self.button_pressed, state="disabled"
        )
        self.progressbar = ttk.Progressbar(self.frame)

    def lesson_done(self):
        self.deactivate()
        self.callback(self.user)

    def button_pressed(self):

        self.label.pack()
        self.smile_label.pack()

        if self.random_word == self.entry_text.get():
            self.progressbar["value"] += 10
            self.correct += 1
            self.dictionary.remove(self.random_word)
            self.label.config(text=f"richtig")
            self.label.config(bg="green")
        else:
            self.incorrect += 1
            self.label.config(text=f"falsch")
            self.label.config(bg="red")
        if self.correct < 10:
            self.button.config(state="disabled")
            self.frame.after(1000, self.start)
        else:
            self.button.config(state="disabled")
            data = json.load(open(f"{self.user.name.lower()}.json"))
            data["correct"] += self.correct
            data["incorrect"] += self.incorrect
            data["history"].insert(
                0,
                {
                    "correct": self.correct,
                    "incorrect": self.incorrect,
                    "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                },
            )
            data["words"] = self.dictionary
            json.dump(data, open(f"{self.user.name.lower()}.json", "w"))
            self.frame.after(1000, self.lesson_done)

        self.smile_image = tk.PhotoImage(file=f"images/smile{10 - self.correct}.png")
        self.smile_label.config(image=self.smile_image)

    def time_is_up(self):
        self.button.config(state="normal")
        self.textbox.config(state="normal")
        self.entry_text.set("")

    def init_form(self):
        self.frame.pack()
        self.textbox.pack()
        self.button.pack()
        self.label.pack()
        self.smile_label.pack()
        self.progressbar.pack()
        self.start()

    def start(self):
        self.random_word = random.choice(self.dictionary)
        self.button.config(state="disabled")
        self.textbox.config(state="disabled")
        self.entry_text.set(self.random_word)
        self.label.pack_forget()
        self.smile_label.pack_forget()
        self.frame.after(2200, self.time_is_up)

    def activate(self):
        self.frame.tkraise()

    def deactivate(self):
        self.frame.pack_forget()


class UserSelectionForm:
    def __init__(self, root, callback):
        self.frame = tk.Frame(root)
        self.callback = callback
        self.button1 = tk.Button(
            self.frame, text="Mark", command=lambda: self.button_pressed(User.MARK)
        )
        self.button2 = tk.Button(
            self.frame, text="Erik", command=lambda: self.button_pressed(User.ERIK)
        )

    def button_pressed(self, user):
        self.deactivate()
        self.callback(user)

    def init_form(self):
        self.frame.pack()
        self.button1.pack(pady=10)
        self.button2.pack(pady=10)

    def activate(self):
        self.frame.tkraise()

    def deactivate(self):
        self.frame.pack_forget()


class StatisticsForm:
    def __init__(self, root, user: User):
        self.frame = tk.Frame(root)
        self.data = json.load(open(f"{user.name.lower()}.json"))
        self.correct_label = tk.Label(
            self.frame, text="Richtig: " + str(self.data["correct"])
        )
        self.incorrect_label = tk.Label(
            self.frame, text="Falsch: " + str(self.data["incorrect"])
        )
        self.left_label = tk.Label(
            self.frame, text="Noch übrig: " + str(len(self.data["words"]))
        )
        self.history_botton = tk.Button(
            self.frame, text="Verlauf anzeigen", command=self.show_history
        )

    def show_history(self):
        for h in self.data["history"]:
            l = tk.Label(
                self.frame,
                text=f"{h["datetime"]}: {h["correct"]}/{h["correct"]+ h["incorrect"]}",
            )
            l.pack()
        self.history_botton.config(state="disabled")

    def init_form(self):
        self.frame.pack()
        self.correct_label.pack()
        self.incorrect_label.pack()
        self.left_label.pack()
        self.history_botton.pack()

    def activate(self):
        self.frame.tkraise()

    def deactivate(self):
        self.frame.pack_forget()


root = tk.Tk()
root.geometry("200x200")


def lesson_done(user):
    sf = StatisticsForm(root, user)
    sf.init_form()
    sf.activate()


def user_selected(user: User):
    gm = GermanLessonForm(root, user, lesson_done)
    gm.init_form()
    gm.activate()


us = UserSelectionForm(root, user_selected)


us.init_form()

us.activate()
root.mainloop()
