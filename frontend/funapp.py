import customtkinter as ctk
import requests
from tkinter import messagebox

BG_COLOR        = "#0d2137"   
CARD_COLOR      = "#0f3460"   
SIDEBAR_COLOR   = "#0f3460"   
GREEN_BTN       = "#28a745"   
GREEN_HOVER     = "#218838"
RED_BTN         = "#dc3545"   
RED_HOVER       = "#b02a37"
GREEN_TEXT      = "#4caf50"  
ENTRY_COLOR     = "#6c757d"  

class LoginScreen(ctk.CTk):
  def __init__(self):
    super().__init__()
    self.title("FunsApp - Login")
    self.geometry("700x500")
    self.resizable(False, False)
    self.configure(fg_color=BG_COLOR)
    self.eval('tk::PlaceWindow . center')

    self.title_label = ctk.CTkLabel(
            self, text="LOGIN",
            font=ctk.CTkFont(size=48, weight="bold"),
            text_color=GREEN_TEXT
        )
    self.title_label.pack(pady=(50, 20))

    self.card = ctk.CTkFrame(
            self, fg_color=CARD_COLOR,
            corner_radius=20, width=420, height=300
        )
    self.card.pack(pady=10)
    self.card.pack_propagate(False)

    self.username_entry = ctk.CTkEntry(
            self.card,
            placeholder_text="UserName",
            fg_color=ENTRY_COLOR,
            border_color=ENTRY_COLOR,
            text_color="white",
            placeholder_text_color="#cccccc",
            font=ctk.CTkFont(size=16),
            width=340, height=50,
            corner_radius=8
    )
    self.username_entry.pack(pady=(40, 15))
    self.password_entry = ctk.CTkEntry(
            self.card,
            placeholder_text="Password",
            fg_color=ENTRY_COLOR,
            border_color=ENTRY_COLOR,
            text_color="white",
            placeholder_text_color="#cccccc",
            font=ctk.CTkFont(size=16),
            width=340, height=50,
            corner_radius=8,
            show="●"
        )
    self.password_entry.pack(pady=(0, 20))
    self.login_btn = ctk.CTkButton(
            self.card,
            text="LOGIN",
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color=GREEN_BTN,
            hover_color=GREEN_HOVER,
            text_color="white",
            width=300, height=50,
            corner_radius=10,
            command=self.do_login
        )
    self.login_btn.pack()

    self.status_label = ctk.CTkLabel(
            self, text="",
            font=ctk.CTkFont(size=14),
            text_color="red"
        )
    self.status_label.pack(pady=(10, 0))
    self.bind("<Return>", lambda e: self.do_login())

  def do_login(self):
    username = self.username_entry.get().strip()
    password = self.password_entry.get().strip()

    if not username or not password:
        self.show_status("Please enter both username and password", "orange")
        return

    self.login_btn.configure(text="Logging in...", state="disabled")
    self.after(500, lambda: self.send_login(username, password))

  def send_login(self, username, password):
      try:
          response = requests.post(
              "http://127.0.0.1:5000/login",
              json={
                  "worker_username": username,
                  "worker_password": password
              },
              timeout=5
          )
          data = response.json()

          if response.status_code == 200:
              self.show_status(" Login successful! Opening dashboard...", GREEN_TEXT)
              self.after(1000, lambda: self.open_dashboard(data))
          else:
              self.login_btn.configure(text="LOGIN", state="normal")
              self.show_status(f"{data.get('message', 'Login failed')}", "red")

      except requests.exceptions.ConnectionError:
          self.login_btn.configure(text="LOGIN", state="normal")
          self.show_status("Cannot connect to server", "red")

      except Exception as e:
          self.login_btn.configure(text="LOGIN", state="normal")
          self.show_status(f"Error: {str(e)}", "red")

  def show_status(self, message, color):
      self.status_label.configure(text=message, text_color=color)

  def open_dashboard(self, user_data):
      self.destroy()
      dashboard = Dashboard(user_data)
      dashboard.mainloop()

class Dashboard(ctk.CTk):
  def __init__(self, user_data):
    super().__init__()
    
    self.user_data = user_data
    self.title("FunsApp - Dashboard")
    self.geometry("900x580")
    self.resizable(False, False)
    self.configure(fg_color=BG_COLOR)
    self.eval('tk::PlaceWindow . center')

    self.sidebar = ctk.CTkFrame(
        self, fg_color=SIDEBAR_COLOR,
        width=230, corner_radius=0
    )
    self.sidebar.pack(side="left", fill="y")
    self.sidebar.pack_propagate(False)

    self.avatar = ctk.CTkLabel(
        self.sidebar, text="",
        width=110, height=110,
        fg_color="white",
        corner_radius=55
    )
    self.avatar.pack(pady=(30, 8))

    self.name_label = ctk.CTkLabel(
        self.sidebar,
        text=user_data.get("full_name", "USER").upper(),
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color="white"
    )
    self.name_label.pack(pady=(0, 30))

    self.search_btn = ctk.CTkButton(
        self.sidebar,
        text="SEARCH PATIENT",
        font=ctk.CTkFont(size=13, weight="bold"),
        fg_color=GREEN_BTN,
        hover_color=GREEN_HOVER,
        text_color="white",
        width=180, height=45,
        corner_radius=8,
        command=self.go_search
    )
    self.search_btn.pack(pady=(0, 15))

    self.add_btn = ctk.CTkButton(
        self.sidebar,
        text="ADD PATIENT",
        font=ctk.CTkFont(size=13, weight="bold"),
        fg_color=GREEN_BTN,
        hover_color=GREEN_HOVER,
        text_color="white",
        width=180, height=45,
        corner_radius=8,
        command=self.go_add
    )
    self.add_btn.pack(pady=(0, 15))

    self.logout_btn = ctk.CTkButton(
        self.sidebar,
        text="LOGOUT",
        font=ctk.CTkFont(size=13, weight="bold"),
        fg_color=RED_BTN,
        hover_color=RED_HOVER,
        text_color="white",
        width=180, height=45,
        corner_radius=8,
        command=self.logout
    )
    self.logout_btn.pack(side="bottom", pady=30)

    self.main = ctk.CTkFrame(self, fg_color=BG_COLOR)
    self.main.pack(side="left", fill="both", expand=True)

    self.welcome_label = ctk.CTkLabel(
        self.main,
        text=f"WELCOME\nTO\nFUNSAPP",
        font=ctk.CTkFont(size=52, weight="bold"),
        text_color=GREEN_TEXT,
        justify="center"
    )
    self.welcome_label.place(relx=0.5, rely=0.5, anchor="center")

  def go_search(self):
    self.destroy()
    screen = SearchScreen(self.user_data)
    screen.mainloop()

  def go_add(self):
    self.destroy()
    screen = AddPatientScreen(self.user_data)
    screen.mainloop()

  def logout(self):
      confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
      if confirm:
          self.destroy()
          app = LoginScreen()
          app.mainloop()

class SearchScreen(ctk.CTk):
    def __init__(self, user_data):
      super().__init__()

      self.user_data = user_data
      self.title("FunsApp - Search Patient")
      self.geometry("900x580")
      self.resizable(False, False)
      self.configure(fg_color=BG_COLOR)
      self.eval('tk::PlaceWindow . center')

      self.sidebar = ctk.CTkFrame(
          self, fg_color=SIDEBAR_COLOR,
          width=230, corner_radius=0
      )
      self.sidebar.pack(side="left", fill="y")
      self.sidebar.pack_propagate(False)

      ctk.CTkLabel(
          self.sidebar, text="",
          width=110, height=110,
          fg_color="white",
          corner_radius=55
      ).pack(pady=(30, 8))

      ctk.CTkLabel(
          self.sidebar,
          text=user_data.get("full_name", "USER").upper(),
          font=ctk.CTkFont(size=15, weight="bold"),
          text_color="white"
      ).pack(pady=(0, 30))

      ctk.CTkButton(
          self.sidebar,
          text="SEARCH PATIENT",
          font=ctk.CTkFont(size=13, weight="bold"),
          fg_color=GREEN_BTN,
          hover_color=GREEN_HOVER,
          text_color="white",
          width=180, height=45,
          corner_radius=8,
          command=self.go_search
      ).pack(pady=(0, 15))

      ctk.CTkButton(
          self.sidebar,
          text="ADD PATIENT",
          font=ctk.CTkFont(size=13, weight="bold"),
          fg_color=GREEN_BTN,
          hover_color=GREEN_HOVER,
          text_color="white",
          width=180, height=45,
          corner_radius=8,
          command=self.go_add
      ).pack(pady=(0, 15))

      ctk.CTkButton(
          self.sidebar,
          text="LOGOUT",
          font=ctk.CTkFont(size=13, weight="bold"),
          fg_color=RED_BTN,
          hover_color=RED_HOVER,
          text_color="white",
          width=180, height=45,
          corner_radius=8,
          command=self.logout
      ).pack(side="bottom", pady=30)

      self.main = ctk.CTkFrame(self, fg_color=BG_COLOR)
      self.main.pack(side="left", fill="both", expand=True, padx=30, pady=30)

      search_row = ctk.CTkFrame(self.main, fg_color="transparent")
      search_row.pack(fill="x", pady=(20, 10))

      self.search_entry = ctk.CTkEntry(
          search_row,
          placeholder_text="Enter Patient Number",
          fg_color=ENTRY_COLOR,
          border_color=ENTRY_COLOR,
          text_color="white",
          placeholder_text_color="#cccccc",
          font=ctk.CTkFont(size=15),
          width=420, height=50,
          corner_radius=8
      )
      self.search_entry.pack(side="left", padx=(0, 15))

      self.search_btn = ctk.CTkButton(
          search_row,
          text="SEARCH",
          font=ctk.CTkFont(size=15, weight="bold"),
          fg_color=GREEN_BTN,
          hover_color=GREEN_HOVER,
          text_color="white",
          width=160, height=50,
          corner_radius=8,
          command=self.do_search
      )
      self.search_btn.pack(side="left")

      self.search_entry.bind("<Return>", lambda e: self.do_search())

      self.status_label = ctk.CTkLabel(
          self.main, text="",
          font=ctk.CTkFont(size=13),
          text_color="red"
      )
      self.status_label.pack(anchor="w", pady=(5, 0))

      self.result_frame = ctk.CTkFrame(
          self.main, fg_color="transparent"
      )
      self.result_frame.pack(fill="x", pady=(20, 0))

      self.found_label = ctk.CTkLabel(
          self.result_frame,
          text="",
          font=ctk.CTkFont(size=22, weight="bold"),
          text_color=GREEN_TEXT
      )
      self.found_label.pack(anchor="w", pady=(0, 15))

      details_frame = ctk.CTkFrame(self.result_frame, fg_color="transparent")
      details_frame.pack(anchor="w")

      ctk.CTkLabel(
          details_frame,
          text="PATIENT NAME:",
          font=ctk.CTkFont(size=14, weight="bold"),
          text_color="white"
      ).grid(row=0, column=0, sticky="w", pady=10, padx=(20, 30))

      self.name_val = ctk.CTkLabel(
          details_frame, text="",
          font=ctk.CTkFont(size=14),
          text_color="white"
      )
      self.name_val.grid(row=0, column=1, sticky="w", pady=10)

      ctk.CTkLabel(
          details_frame,
          text="PATIENT NUMBER:",
          font=ctk.CTkFont(size=14, weight="bold"),
          text_color="white"
      ).grid(row=1, column=0, sticky="w", pady=10, padx=(20, 30))

      self.number_val = ctk.CTkLabel(
          details_frame, text="",
          font=ctk.CTkFont(size=14),
          text_color="white"
      )
      self.number_val.grid(row=1, column=1, sticky="w", pady=10)

      ctk.CTkLabel(
          details_frame,
          text="PATIENT DOCUMENTS:",
          font=ctk.CTkFont(size=14, weight="bold"),
          text_color="white"
      ).grid(row=2, column=0, sticky="w", pady=10, padx=(20, 30))

      self.doc_btn = ctk.CTkButton(
          details_frame,
          text="",
          font=ctk.CTkFont(size=13, weight="bold"),
          fg_color=GREEN_BTN,
          hover_color=GREEN_HOVER,
          text_color="white",
          width=120, height=35,
          corner_radius=6,
          command=self.open_document
      )
      self.doc_btn.grid(row=2, column=1, sticky="w", pady=10)

      self.result_frame.pack_forget()
      self.current_file_path = None

    def do_search(self):
      patient_number = self.search_entry.get().strip()

      if not patient_number:
          self.status_label.configure(
              text="Please enter a patient number", text_color="orange"
          )
          self.result_frame.pack_forget()
          return

      self.search_btn.configure(text="Searching...", state="disabled")
      self.status_label.configure(text="")
      self.after(400, lambda: self.send_search(patient_number))

    def send_search(self, patient_number):
      try:
          response = requests.get(
              "http://127.0.0.1:5000/search_patient",
              params={"patient_number": patient_number},
              timeout=5
          )
          data = response.json()

          self.search_btn.configure(text="SEARCH", state="normal")

          if response.status_code == 200:
              patient = data.get("patient", {})
              self.show_result(patient)
          else:
              self.result_frame.pack_forget()
              self.status_label.configure(
                  text=f"{data.get('message', 'Patient not found')}",
                  text_color="red"
              )

      except requests.exceptions.ConnectionError:
          self.search_btn.configure(text="SEARCH", state="normal")
          self.result_frame.pack_forget()
          self.status_label.configure(
              text="Cannot connect to server",
              text_color="red"
          )

      except Exception as e:
          self.search_btn.configure(text="SEARCH", state="normal")
          self.result_frame.pack_forget()
          self.status_label.configure(text=f"Error: {str(e)}", text_color="red")
          
    def show_result(self, patient):
      self.result_frame.pack(fill="x", pady=(20, 0))
      self.found_label.configure(text="PATIENT FOUND")
      self.name_val.configure(text=patient.get("patient_name", "N/A"))
      self.number_val.configure(text=patient.get("patient_number", "N/A"))

      file_name = patient.get("file_name", "")

      self.current_patient_number = patient.get("patient_number")
      self.current_file_name = file_name

      if file_name:
          ext = file_name.split(".")[-1].upper()
          self.doc_btn.configure(text=ext)
      else:
          self.doc_btn.configure(text="NO FILE")

    def open_document(self):
      import os
      if not self.current_patient_number:
          messagebox.showinfo("No File", "No document found for this patient.")
          return

      try:
          import tempfile
          response = requests.get(
              "http://127.0.0.1:5000/get_document",
              params={"patient_number": self.current_patient_number},
              timeout=10
          )

          if response.status_code == 200:
              ext = self.current_file_name.split(".")[-1]
              tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}")
              tmp.write(response.content)
              tmp.close()

              import subprocess
              try:
                  os.startfile(tmp.name)
              except Exception:
                  subprocess.call(["xdg-open", tmp.name])
          else:
              messagebox.showerror("Error", "File not found on server.")

      except requests.exceptions.ConnectionError:
          messagebox.showerror("Error", "Cannot connect to server.")
      except Exception as e:
          messagebox.showerror("Error", f"Could not open file:\n{e}")

    def go_search(self):
      pass 

    def go_add(self):
      self.destroy()
      screen = AddPatientScreen(self.user_data)
      screen.mainloop()

    def logout(self):
      confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
      if confirm:
          self.destroy()
          app = LoginScreen()
          app.mainloop()

class AddPatientScreen(ctk.CTk):
    def __init__(self, user_data):
      super().__init__()

      self.user_data = user_data
      self.selected_file_path = None
      self.selected_file_name = None

      self.title("FunsApp - Add Patient")
      self.geometry("900x580")
      self.resizable(False, False)
      self.configure(fg_color=BG_COLOR)
      self.eval('tk::PlaceWindow . center')

      self.sidebar = ctk.CTkFrame(
          self, fg_color=SIDEBAR_COLOR,
          width=230, corner_radius=0
      )
      self.sidebar.pack(side="left", fill="y")
      self.sidebar.pack_propagate(False)

      ctk.CTkLabel(
          self.sidebar, text="",
          width=110, height=110,
          fg_color="white", corner_radius=55
      ).pack(pady=(30, 8))

      ctk.CTkLabel(
          self.sidebar,
          text=user_data.get("full_name", "USER").upper(),
          font=ctk.CTkFont(size=15, weight="bold"),
          text_color="white"
      ).pack(pady=(0, 30))

      ctk.CTkButton(
          self.sidebar, text="SEARCH PATIENT",
          font=ctk.CTkFont(size=13, weight="bold"),
          fg_color=GREEN_BTN, hover_color=GREEN_HOVER,
          text_color="white", width=180, height=45,
          corner_radius=8, command=self.go_search
      ).pack(pady=(0, 15))

      ctk.CTkButton(
          self.sidebar, text="ADD PATIENT",
          font=ctk.CTkFont(size=13, weight="bold"),
          fg_color=GREEN_BTN, hover_color=GREEN_HOVER,
          text_color="white", width=180, height=45,
          corner_radius=8, command=self.go_add
      ).pack(pady=(0, 15))

      ctk.CTkButton(
          self.sidebar, text="LOGOUT",
          font=ctk.CTkFont(size=13, weight="bold"),
          fg_color=RED_BTN, hover_color=RED_HOVER,
          text_color="white", width=180, height=45,
          corner_radius=8, command=self.logout
      ).pack(side="bottom", pady=30)

      self.main = ctk.CTkFrame(self, fg_color=BG_COLOR)
      self.main.pack(side="left", fill="both", expand=True, padx=40, pady=30)

      ctk.CTkLabel(
          self.main, text="ADD A PATIENT",
          font=ctk.CTkFont(size=28, weight="bold"),
          text_color=GREEN_TEXT
      ).pack(pady=(10, 30))

      form = ctk.CTkFrame(self.main, fg_color="transparent")
      form.pack(anchor="w")

      ctk.CTkLabel(
          form, text="PATIENT NAME:",
          font=ctk.CTkFont(size=14, weight="bold"),
          text_color="white", width=160, anchor="w"
      ).grid(row=0, column=0, sticky="w", pady=12)

      self.name_entry = ctk.CTkEntry(
          form, placeholder_text="Enter Patient full name",
          fg_color=ENTRY_COLOR, border_color=ENTRY_COLOR,
          text_color="white", placeholder_text_color="#cccccc",
          font=ctk.CTkFont(size=14), width=420, height=45, corner_radius=8
      )
      self.name_entry.grid(row=0, column=1, sticky="w", pady=12, padx=(20, 0))

      ctk.CTkLabel(
          form, text="PATIENT NUMBER:",
          font=ctk.CTkFont(size=14, weight="bold"),
          text_color="white", width=160, anchor="w"
      ).grid(row=1, column=0, sticky="w", pady=12)

      self.number_entry = ctk.CTkEntry(
          form, placeholder_text="Enter Patient Number",
          fg_color=ENTRY_COLOR, border_color=ENTRY_COLOR,
          text_color="white", placeholder_text_color="#cccccc",
          font=ctk.CTkFont(size=14), width=420, height=45, corner_radius=8
      )
      self.number_entry.grid(row=1, column=1, sticky="w", pady=12, padx=(20, 0))

      ctk.CTkLabel(
          form, text="PATIENT GENDER:",
          font=ctk.CTkFont(size=14, weight="bold"),
          text_color="white", width=160, anchor="w"
      ).grid(row=2, column=0, sticky="w", pady=12)

      self.gender_entry = ctk.CTkEntry(
          form, placeholder_text="Enter Patient Gender",
          fg_color=ENTRY_COLOR, border_color=ENTRY_COLOR,
          text_color="white", placeholder_text_color="#cccccc",
          font=ctk.CTkFont(size=14), width=420, height=45, corner_radius=8
      )
      self.gender_entry.grid(row=2, column=1, sticky="w", pady=12, padx=(20, 0))

      ctk.CTkLabel(
          form, text="UPLOAD DOCUMENTS:",
          font=ctk.CTkFont(size=14, weight="bold"),
          text_color="white", width=160, anchor="w"
      ).grid(row=3, column=0, sticky="w", pady=12)

      upload_col = ctk.CTkFrame(form, fg_color="transparent")
      upload_col.grid(row=3, column=1, sticky="w", pady=12, padx=(20, 0))

      self.upload_btn = ctk.CTkButton(
          upload_col, text="UPLOAD",
          font=ctk.CTkFont(size=14, weight="bold"),
          fg_color=GREEN_BTN, hover_color=GREEN_HOVER,
          text_color="white", width=160, height=45,
          corner_radius=8, command=self.browse_file
      )
      self.upload_btn.pack(side="left")

      self.file_label = ctk.CTkLabel(
          upload_col, text="No file selected",
          font=ctk.CTkFont(size=12), text_color="gray"
      )
      self.file_label.pack(side="left", padx=(15, 0))

      self.status_label = ctk.CTkLabel(
          self.main, text="",
          font=ctk.CTkFont(size=13), text_color="red"
      )
      self.status_label.pack(anchor="w", pady=(10, 0))

      self.submit_btn = ctk.CTkButton(
          self.main, text="SUBMIT",
          font=ctk.CTkFont(size=16, weight="bold"),
          fg_color=GREEN_BTN, hover_color=GREEN_HOVER,
          text_color="white", width=300, height=50,
          corner_radius=10, command=self.do_submit
      )
      self.submit_btn.pack(pady=(20, 0))

    def browse_file(self):
      from tkinter import filedialog
      path = filedialog.askopenfilename(
          title="Select scanned document",
          filetypes=[("PDF / Images", "*.pdf *.png *.jpg *.jpeg"), ("All files", "*.*")]
      )
      if path:
          self.selected_file_path = path
          self.selected_file_name = path.split("/")[-1]
          self.file_label.configure(
              text=f" {self.selected_file_name}", text_color="white"
          )

    def do_submit(self):
      name   = self.name_entry.get().strip()
      number = self.number_entry.get().strip()
      gender = self.gender_entry.get().strip()

      if not name or not number:
          self.status_label.configure(
              text="  Patient name and number are required", text_color="orange"
          )
          return

      if not self.selected_file_path:
          self.status_label.configure(
              text="  Please upload a document", text_color="orange"
          )
          return

      self.submit_btn.configure(text="Submitting...", state="disabled")
      self.status_label.configure(text="")
      self.after(400, lambda: self.send_patient(name, number, gender))

    def send_patient(self, name, number, gender):
      try:
          with open(self.selected_file_path, "rb") as f:
              response = requests.post(
                  "http://127.0.0.1:5000/add_patient",
                  data={
                      "patient_name": name,
                      "patient_number": number,
                      "gender": gender
                  },
                  files={"document": (self.selected_file_name, f)},
                  timeout=10
              )

          data = response.json()
          self.submit_btn.configure(text="SUBMIT", state="normal")

          if response.status_code == 201:
              self.status_label.configure(
                  text="  Patient added successfully!", text_color=GREEN_TEXT
              )
              # Clear the form
              self.name_entry.delete(0, "end")
              self.number_entry.delete(0, "end")
              self.gender_entry.delete(0, "end")
              self.file_label.configure(text="No file selected", text_color="gray")
              self.selected_file_path = None
              self.selected_file_name = None
          else:
              self.status_label.configure(
                  text=f"  {data.get('message', 'Failed to add patient')}",
                  text_color="red"
              )

      except requests.exceptions.ConnectionError:
          self.submit_btn.configure(text="SUBMIT", state="normal")
          self.status_label.configure(
              text="  Cannot connect to server",
              text_color="red"
          )
      except Exception as e:
          self.submit_btn.configure(text="SUBMIT", state="normal")
          self.status_label.configure(text=f" Error: {str(e)}", text_color="red")

    def go_search(self):
      self.destroy()
      screen = SearchScreen(self.user_data)
      screen.mainloop()

    def go_add(self):
      pass  

    def logout(self):
      confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
      if confirm:
          self.destroy()
          app = LoginScreen()
          app.mainloop()

if __name__ == "__main__":
    app = LoginScreen()
    app.mainloop()
