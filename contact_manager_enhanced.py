import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import re

CONTACTS_FILE = "contacts.json"

class ContactManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Contact Manager")
        self.root.geometry("700x500")
        self.contacts = []
        self.filtered_contacts = []
        self.load_contacts()

        # Title
        tk.Label(root, text="📇 Contact Manager", font=("Segoe UI", 18, "bold")).pack(pady=10)

        # Search Frame
        search_frame = tk.Frame(root)
        search_frame.pack(pady=5)
        tk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_contacts)
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)

        # Treeview with Scrollbar
        tree_frame = tk.Frame(root)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)

        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(tree_frame, columns=("Name", "Phone", "Email"), show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tree.yview)
        
        self.tree.heading("Name", text="Name")
        self.tree.heading("Phone", text="Phone")
        self.tree.heading("Email", text="Email")
        
        self.tree.column("Name", width=200)
        self.tree.column("Phone", width=150)
        self.tree.column("Email", width=250)
        
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Buttons
        frame = tk.Frame(root)
        frame.pack(pady=10)

        tk.Button(frame, text="Add Contact", command=self.add_contact, bg="#4CAF50", fg="white", padx=10).grid(row=0, column=0, padx=5)
        tk.Button(frame, text="Edit Contact", command=self.edit_contact, bg="#2196F3", fg="white", padx=10).grid(row=0, column=1, padx=5)
        tk.Button(frame, text="Delete Contact", command=self.delete_contact, bg="#f44336", fg="white", padx=10).grid(row=0, column=2, padx=5)

        self.refresh_contacts()

    def load_contacts(self):
        """Load contacts from JSON file with error handling"""
        try:
            if os.path.exists(CONTACTS_FILE):
                with open(CONTACTS_FILE, "r") as f:
                    self.contacts = json.load(f)
            else:
                self.contacts = []
        except json.JSONDecodeError:
            messagebox.showerror("Error", "Corrupted contacts file. Starting fresh.")
            self.contacts = []
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load contacts: {str(e)}")
            self.contacts = []

    def save_contacts(self):
        """Save contacts to JSON file with error handling"""
        try:
            with open(CONTACTS_FILE, "w") as f:
                json.dump(self.contacts, f, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save contacts: {str(e)}")

    def is_valid_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def is_valid_phone(self, phone):
        """Validate phone number (digits, spaces, hyphens, parentheses)"""
        pattern = r'^[\d\s\-\+\(\)]{7,}$'
        return re.match(pattern, phone) is not None

    def filter_contacts(self, *args):
        """Filter contacts based on search term"""
        search_term = self.search_var.get().lower()
        self.filtered_contacts = [
            contact for contact in self.contacts
            if search_term in contact["name"].lower() or 
               search_term in contact["phone"].lower() or
               search_term in contact["email"].lower()
        ]
        self.refresh_contacts()

    def refresh_contacts(self):
        """Refresh the treeview with current contacts"""
        for row in self.tree.get_children():
            self.tree.delete(row)
        for contact in self.filtered_contacts:
            self.tree.insert("", tk.END, values=(contact["name"], contact["phone"], contact["email"]))

    def add_contact(self):
        self.contact_window("Add Contact")

    def edit_contact(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a contact to edit.")
            return
        
        # Find the actual index in self.contacts (not filtered list)
        contact_name = self.tree.item(selected[0])["values"][0]
        index = None
        for i, contact in enumerate(self.contacts):
            if contact["name"] == contact_name:
                index = i
                break
        
        if index is not None:
            self.contact_window("Edit Contact", index)

    def delete_contact(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a contact to delete.")
            return
        
        # Confirmation dialog
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this contact?"):
            contact_name = self.tree.item(selected[0])["values"][0]
            # Find and delete from original list
            for i, contact in enumerate(self.contacts):
                if contact["name"] == contact_name:
                    del self.contacts[i]
                    break
            
            self.save_contacts()
            self.filter_contacts()  # Refresh with current search

    def contact_window(self, title, index=None):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry("350x280")
        win.resizable(False, False)

        tk.Label(win, text="Name:", font=("Arial", 10)).pack(pady=5)
        name_entry = tk.Entry(win, width=35)
        name_entry.pack(pady=5)

        tk.Label(win, text="Phone:", font=("Arial", 10)).pack(pady=5)
        phone_entry = tk.Entry(win, width=35)
        phone_entry.pack(pady=5)

        tk.Label(win, text="Email:", font=("Arial", 10)).pack(pady=5)
        email_entry = tk.Entry(win, width=35)
        email_entry.pack(pady=5)

        if index is not None:
            contact = self.contacts[index]
            name_entry.insert(0, contact["name"])
            phone_entry.insert(0, contact["phone"])
            email_entry.insert(0, contact["email"])

        def save():
            name = name_entry.get().strip()
            phone = phone_entry.get().strip()
            email = email_entry.get().strip()

            # Validation
            if not name or not phone or not email:
                messagebox.showerror("Error", "All fields are required.")
                return

            if not self.is_valid_phone(phone):
                messagebox.showerror("Error", "Invalid phone number. Use at least 7 digits with numbers, spaces, hyphens, or parentheses.")
                return

            if not self.is_valid_email(email):
                messagebox.showerror("Error", "Invalid email format. Example: user@example.com")
                return

            if index is None:
                self.contacts.append({"name": name, "phone": phone, "email": email})
            else:
                self.contacts[index] = {"name": name, "phone": phone, "email": email}

            self.save_contacts()
            self.filter_contacts()
            win.destroy()

        # Button Frame
        btn_frame = tk.Frame(win)
        btn_frame.pack(pady=15)

        tk.Button(btn_frame, text="Save", command=save, bg="#4CAF50", fg="white", width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancel", command=win.destroy, bg="#f44336", fg="white", width=10).pack(side=tk.LEFT, padx=5)

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = ContactManager(root)
    root.mainloop()
