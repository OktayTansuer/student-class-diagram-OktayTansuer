import tkinter as tk
from tkinter import ttk, messagebox
import requests

API_URL = "http://127.0.0.1:5000"

def clear_fields():
  id_entry.delete(0, tk.END)
  name_entry.delete(0, tk.END)
  major_entry.delete(0, tk.END)

def refresh():
  try:
    c_res = requests.get(f"{API_URL}/courses")
    if c_res.status_code == 200:
      courses = c_res.json()
      lines = []
      codes = []
      for c in courses:
        lines.append(f"{c['code']} - {c['title']} ({c['enrolled']}/{c['capacity']})")
        codes.append(c['code'])
      courses_label.config(text="\n".join(lines))
      course_box['values'] = codes
      if codes and course_box.get() not in codes:
        course_box.set(codes[0])

    s_res = requests.get(f"{API_URL}/students")
    if s_res.status_code == 200:
      student_list.delete(0, tk.END)
      for s in s_res.json():
        courses_text = ", ".join(s['courses']) if s['courses'] else "None"
        student_list.insert(tk.END, f"{s['student_id']} | {s['name']} | {s['major']} | {courses_text}")
  except requests.exceptions.ConnectionError:
    messagebox.showerror("Error", "Run student_system.py first.")

def add_student():
  sid = id_entry.get().strip()
  name = name_entry.get().strip()
  major = major_entry.get().strip()

  if not sid.isdigit() or name == "" or major == "":
    messagebox.showwarning("Warning", "Enter a valid ID, name, and major.")
    return

  data = {
      "student_id": int(sid),
      "name": name,
      "major": major
  }

  try:
    res = requests.post(f"{API_URL}/students", json=data)
    if res.status_code == 201:
      messagebox.showinfo("Done", "Student added.")
      clear_fields()
      refresh()
    else:
      messagebox.showerror("Error", res.json().get("error", "Could not add student."))
  except requests.exceptions.ConnectionError:
    messagebox.showerror("Error", "Run student_system.py first.")

def update_student():
  sid = id_entry.get().strip()
  if not sid.isdigit():
    messagebox.showwarning("Warning", "Enter a valid student ID.")
    return

  data = {}
  if name_entry.get().strip() != "":
    data["name"] = name_entry.get().strip()
  if major_entry.get().strip() != "":
    data["major"] = major_entry.get().strip()

  if not data:
    messagebox.showwarning("Warning", "Enter a new name or major.")
    return

  try:
    res = requests.put(f"{API_URL}/students/{sid}", json=data)
    if res.status_code == 200:
      messagebox.showinfo("Done", "Student updated.")
      refresh()
    else:
      messagebox.showerror("Error", res.json().get("error", "Student not found."))
  except requests.exceptions.ConnectionError:
    messagebox.showerror("Error", "Run student_system.py first.")

def delete_student():
  sid = id_entry.get().strip()
  if not sid.isdigit():
    messagebox.showwarning("Warning", "Enter a valid student ID.")
    return

  try:
    res = requests.delete(f"{API_URL}/students/{sid}")
    if res.status_code == 200:
      messagebox.showinfo("Done", "Student deleted.")
      clear_fields()
      refresh()
    else:
      messagebox.showerror("Error", res.json().get("error", "Student not found."))
  except requests.exceptions.ConnectionError:
    messagebox.showerror("Error", "Run student_system.py first.")

def find_student():
  sid = id_entry.get().strip()
  if sid == "":
    refresh()
    return
  if not sid.isdigit():
    messagebox.showwarning("Warning", "Enter a valid student ID.")
    return

  try:
    res = requests.get(f"{API_URL}/students/{sid}")
    if res.status_code == 200:
      s = res.json()
      student_list.delete(0, tk.END)
      courses_text = ", ".join(s['courses']) if s['courses'] else "None"
      student_list.insert(tk.END, f"{s['student_id']} | {s['name']} | {s['major']} | {courses_text}")
    else:
      messagebox.showerror("Error", res.json().get("error", "Student not found."))
  except requests.exceptions.ConnectionError:
    messagebox.showerror("Error", "Run student_system.py first.")

def enroll_course():
  sid = id_entry.get().strip()
  code = course_box.get()
  if not sid.isdigit() or code == "":
    messagebox.showwarning("Warning", "Enter a valid student ID and select a course.")
    return

  try:
    res = requests.post(f"{API_URL}/students/{sid}/enroll", json={"course_code": code})
    if res.status_code == 200:
      messagebox.showinfo("Done", f"Enrolled in {code}.")
      refresh()
    else:
      messagebox.showerror("Error", res.json().get("error", "Enrollment failed."))
  except requests.exceptions.ConnectionError:
    messagebox.showerror("Error", "Run student_system.py first.")

def drop_course():
  sid = id_entry.get().strip()
  code = course_box.get()
  if not sid.isdigit() or code == "":
    messagebox.showwarning("Warning", "Enter a valid student ID and select a course.")
    return

  try:
    res = requests.post(f"{API_URL}/students/{sid}/drop", json={"course_code": code})
    if res.status_code == 200:
      messagebox.showinfo("Done", f"Dropped {code}.")
      refresh()
    else:
      messagebox.showerror("Error", res.json().get("error", "Drop failed."))
  except requests.exceptions.ConnectionError:
    messagebox.showerror("Error", "Run student_system.py first.")

def select_student(event):
  selected = student_list.curselection()
  if not selected:
    return
  parts = student_list.get(selected[0]).split(" | ")
  if len(parts) < 3:
    return
  clear_fields()
  id_entry.insert(0, parts[0])
  name_entry.insert(0, parts[1])
  major_entry.insert(0, parts[2])

root = tk.Tk()
root.title("Student Management")
root.geometry("650x500")

tk.Label(root, text="Courses", font=("Arial", 11, "bold")).pack(pady=(10, 2))
courses_label = tk.Label(root, text="")
courses_label.pack()

form = tk.Frame(root)
form.pack(pady=10)

tk.Label(form, text="Student ID:").grid(row=0, column=0, padx=5, pady=4, sticky="e")
id_entry = tk.Entry(form, width=28)
id_entry.grid(row=0, column=1, padx=5, pady=4)

tk.Label(form, text="Name:").grid(row=1, column=0, padx=5, pady=4, sticky="e")
name_entry = tk.Entry(form, width=28)
name_entry.grid(row=1, column=1, padx=5, pady=4)

tk.Label(form, text="Major:").grid(row=2, column=0, padx=5, pady=4, sticky="e")
major_entry = tk.Entry(form, width=28)
major_entry.grid(row=2, column=1, padx=5, pady=4)

btns = tk.Frame(root)
btns.pack(pady=5)

tk.Button(btns, text="Add", width=9, command=add_student).pack(side=tk.LEFT, padx=3)
tk.Button(btns, text="Update", width=9, command=update_student).pack(side=tk.LEFT, padx=3)
tk.Button(btns, text="Delete", width=9, command=delete_student).pack(side=tk.LEFT, padx=3)
tk.Button(btns, text="Find", width=9, command=find_student).pack(side=tk.LEFT, padx=3)
tk.Button(btns, text="Show All", width=9, command=refresh).pack(side=tk.LEFT, padx=3)

course_frame = tk.Frame(root)
course_frame.pack(pady=10)

tk.Label(course_frame, text="Course:").pack(side=tk.LEFT, padx=5)
course_box = ttk.Combobox(course_frame, state="readonly", width=15)
course_box.pack(side=tk.LEFT, padx=5)
tk.Button(course_frame, text="Enroll", width=9, command=enroll_course).pack(side=tk.LEFT, padx=3)
tk.Button(course_frame, text="Drop", width=9, command=drop_course).pack(side=tk.LEFT, padx=3)

tk.Label(root, text="Students (click to select)", font=("Arial", 10, "bold")).pack(pady=(8, 2))
student_list = tk.Listbox(root, width=82, height=10)
student_list.pack(pady=5, padx=15)
student_list.bind("<<ListboxSelect>>", select_student)

refresh()
root.mainloop()
