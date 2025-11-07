import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import numpy as np
import os
from datetime import datetime
import matplotlib.pyplot as plt

# --------------------------
# File setup
# --------------------------
ADMIN_FILE = 'admin_credentials.csv'
CLIENT_FILE = 'client_data.csv'
TRADE_FILE = 'trade_data.csv'

def setup_files():
    if not os.path.exists(ADMIN_FILE):
        df = pd.DataFrame([{'username': 'admin', 'password': 'admin123'}])
        df.to_csv(ADMIN_FILE, index=False)
    if not os.path.exists(CLIENT_FILE):
        pd.DataFrame(columns=['ClientID', 'Username', 'Password', 'BusinessName', 'Approved']).to_csv(CLIENT_FILE, index=False)
    if not os.path.exists(TRADE_FILE):
        pd.DataFrame(columns=['ClientID', 'Product', 'TradeValue', 'TradeType', 'Date']).to_csv(TRADE_FILE, index=False)

setup_files()

# --------------------------
# GUI setup
# --------------------------
root = tk.Tk()
root.title("Exports/Imports Trade Portal")
root.geometry("800x600")
root.configure(bg="#f5f5f5")

# --------------------------
# Utility Functions
# --------------------------
def clear_frame():
    for widget in root.winfo_children():
        widget.destroy()

def go_home():
    clear_frame()
    main_menu()

# --------------------------
# Admin Dashboard
# --------------------------
def admin_dashboard():
    clear_frame()
    tk.Label(root, text="Admin Dashboard", font=("Arial", 18, "bold"), bg="#f5f5f5").pack(pady=20)
    
    def view_clients():
        clients = pd.read_csv(CLIENT_FILE)
        if clients.empty:
            messagebox.showinfo("Info", "No clients registered.")
            return
        top = tk.Toplevel(root)
        top.title("Registered Clients")
        tree = ttk.Treeview(top, columns=list(clients.columns), show='headings')
        for col in clients.columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        for i, row in clients.iterrows():
            tree.insert("", "end", values=list(row))
        tree.pack(fill=tk.BOTH, expand=True)

    def approve_client():
        cid = simple_input("Enter ClientID to approve:")
        if not cid: return
        clients = pd.read_csv(CLIENT_FILE)
        if cid in clients['ClientID'].values:
            clients.loc[clients['ClientID'] == cid, 'Approved'] = 'Yes'
            clients.to_csv(CLIENT_FILE, index=False)
            messagebox.showinfo("Success", "Client approved successfully!")
        else:
            messagebox.showerror("Error", "Client not found.")

    def view_trades():
        df = pd.read_csv(TRADE_FILE)
        if df.empty:
            messagebox.showinfo("Info", "No trade data available.")
            return
        top = tk.Toplevel(root)
        top.title("Trade Data")
        tree = ttk.Treeview(top, columns=list(df.columns), show='headings')
        for col in df.columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        for _, row in df.iterrows():
            tree.insert("", "end", values=list(row))
        tree.pack(fill=tk.BOTH, expand=True)

    def process_data():
        df = pd.read_csv(TRADE_FILE)
        if df.empty:
            messagebox.showinfo("Info", "No data to process.")
            return
        total_exports = np.sum(df[df['TradeType'] == 'Export']['TradeValue'])
        total_imports = np.sum(df[df['TradeType'] == 'Import']['TradeValue'])
        balance = total_exports - total_imports
        messagebox.showinfo("Trade Summary", 
                            f"Total Exports: {total_exports}\nTotal Imports: {total_imports}\nTrade Balance: {balance}")

    def visualize_trends():
        df = pd.read_csv(TRADE_FILE)
        if df.empty:
            messagebox.showinfo("Info", "No trade data to visualize.")
            return
        summary = df.groupby('Product')['TradeValue'].sum().sort_values(ascending=False).head(10)
        summary.plot(kind='bar', color='teal', title='Top 10 Traded Products')
        plt.xlabel('Product')
        plt.ylabel('Trade Value')
        plt.tight_layout()
        plt.show()

    tk.Button(root, text="View Clients", width=20, command=view_clients, bg="#008CBA", fg="white").pack(pady=5)
    tk.Button(root, text="Approve Client", width=20, command=approve_client, bg="#4CAF50", fg="white").pack(pady=5)
    tk.Button(root, text="View Trade Data", width=20, command=view_trades, bg="#2196F3", fg="white").pack(pady=5)
    tk.Button(root, text="Process Trade Data", width=20, command=process_data, bg="#FF9800", fg="white").pack(pady=5)
    tk.Button(root, text="Visualize Trade Trends", width=20, command=visualize_trends, bg="#9C27B0", fg="white").pack(pady=5)
    tk.Button(root, text="Logout", width=20, command=go_home, bg="#f44336", fg="white").pack(pady=20)

# --------------------------
# Client Dashboard
# --------------------------
def client_dashboard(client_id):
    clear_frame()
    tk.Label(root, text=f"Client Dashboard ({client_id})", font=("Arial", 18, "bold"), bg="#f5f5f5").pack(pady=20)

    def add_trade():
        top = tk.Toplevel(root)
        top.title("Add Trade Record")
        tk.Label(top, text="Product:").grid(row=0, column=0, padx=10, pady=5)
        tk.Label(top, text="Trade Type (Export/Import):").grid(row=1, column=0, padx=10, pady=5)
        tk.Label(top, text="Trade Value:").grid(row=2, column=0, padx=10, pady=5)

        product = tk.Entry(top)
        ttype = tk.Entry(top)
        value = tk.Entry(top)
        product.grid(row=0, column=1)
        ttype.grid(row=1, column=1)
        value.grid(row=2, column=1)

        def save_trade():
            try:
                val = float(value.get())
            except ValueError:
                messagebox.showerror("Error", "Invalid trade value.")
                return
            data = {'ClientID': client_id, 'Product': product.get(),
                    'TradeValue': val, 'TradeType': ttype.get(),
                    'Date': datetime.now().strftime("%Y-%m-%d")}
            df = pd.DataFrame([data])
            df.to_csv(TRADE_FILE, mode='a', header=False, index=False)
            messagebox.showinfo("Success", "Trade record added.")
            top.destroy()

        tk.Button(top, text="Add", command=save_trade, bg="#4CAF50", fg="white").grid(row=3, column=0, columnspan=2, pady=10)

    def view_trades():
        df = pd.read_csv(TRADE_FILE)
        client_data = df[df['ClientID'] == client_id]
        if client_data.empty:
            messagebox.showinfo("Info", "No trades found.")
            return
        top = tk.Toplevel(root)
        top.title("My Trade Records")
        tree = ttk.Treeview(top, columns=list(client_data.columns), show='headings')
        for col in client_data.columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        for _, row in client_data.iterrows():
            tree.insert("", "end", values=list(row))
        tree.pack(fill=tk.BOTH, expand=True)

    tk.Button(root, text="Add Trade Record", width=25, command=add_trade, bg="#4CAF50", fg="white").pack(pady=10)
    tk.Button(root, text="View My Trades", width=25, command=view_trades, bg="#2196F3", fg="white").pack(pady=10)
    tk.Button(root, text="Logout", width=25, command=go_home, bg="#f44336", fg="white").pack(pady=20)

# --------------------------
# Helper function for input
# --------------------------
def simple_input(prompt):
    top = tk.Toplevel(root)
    top.title("Input")
    tk.Label(top, text=prompt).pack(padx=10, pady=5)
    entry = tk.Entry(top)
    entry.pack(padx=10, pady=5)
    val = []

    def submit():
        val.append(entry.get())
        top.destroy()
    tk.Button(top, text="Submit", command=submit).pack(pady=5)
    top.wait_window()
    return val[0] if val else None

# --------------------------
# Login and Registration
# --------------------------
def admin_login():
    clear_frame()
    tk.Label(root, text="Admin Login", font=("Arial", 18, "bold"), bg="#f5f5f5").pack(pady=20)

    tk.Label(root, text="Username:").pack()
    username = tk.Entry(root)
    username.pack()
    tk.Label(root, text="Password:").pack()
    password = tk.Entry(root, show="*")
    password.pack()

    def login_action():
        df = pd.read_csv(ADMIN_FILE)
        if ((df['username'] == username.get()) & (df['password'] == password.get())).any():
            admin_dashboard()
        else:
            messagebox.showerror("Error", "Invalid credentials")

    tk.Button(root, text="Login", command=login_action, bg="#4CAF50", fg="white").pack(pady=10)
    tk.Button(root, text="Back", command=go_home).pack()

def client_login():
    clear_frame()
    tk.Label(root, text="Client Login", font=("Arial", 18, "bold"), bg="#f5f5f5").pack(pady=20)

    tk.Label(root, text="Username:").pack()
    username = tk.Entry(root)
    username.pack()
    tk.Label(root, text="Password:").pack()
    password = tk.Entry(root, show="*")
    password.pack()

    def login_action():
        clients = pd.read_csv(CLIENT_FILE)
        user = clients[(clients['Username'] == username.get()) & (clients['Password'] == password.get())]
        if not user.empty:
            if user.iloc[0]['Approved'] == 'Yes':
                client_dashboard(user.iloc[0]['ClientID'])
            else:
                messagebox.showwarning("Pending", "Admin approval required.")
        else:
            messagebox.showerror("Error", "Invalid login credentials.")

    tk.Button(root, text="Login", command=login_action, bg="#4CAF50", fg="white").pack(pady=10)
    tk.Button(root, text="Back", command=go_home).pack()

def client_register():
    clear_frame()
    tk.Label(root, text="Client Registration", font=("Arial", 18, "bold"), bg="#f5f5f5").pack(pady=20)

    labels = ["Client ID", "Username", "Password", "Business Name"]
    entries = []
    for lbl in labels:
        tk.Label(root, text=lbl).pack()
        e = tk.Entry(root)
        e.pack()
        entries.append(e)

    def register_action():
        cid, user, pwd, biz = [e.get() for e in entries]
        clients = pd.read_csv(CLIENT_FILE)
        if user in clients['Username'].values:
            messagebox.showerror("Error", "Username already exists.")
            return
        new_client = {'ClientID': cid, 'Username': user, 'Password': pwd, 'BusinessName': biz, 'Approved': 'No'}
        clients = pd.concat([clients, pd.DataFrame([new_client])], ignore_index=True)
        clients.to_csv(CLIENT_FILE, index=False)
        messagebox.showinfo("Success", "Registration successful! Awaiting admin approval.")
        go_home()

    tk.Button(root, text="Register", command=register_action, bg="#4CAF50", fg="white").pack(pady=10)
    tk.Button(root, text="Back", command=go_home).pack()

# --------------------------
# Main Menu
# --------------------------
def main_menu():
    clear_frame()
    tk.Label(root, text="Exports/Imports Trade Portal", font=("Arial", 20, "bold"), bg="#f5f5f5").pack(pady=40)
    tk.Button(root, text="Admin Login", width=25, command=admin_login, bg="#2196F3", fg="white").pack(pady=10)
    tk.Button(root, text="Client Registration", width=25, command=client_register, bg="#4CAF50", fg="white").pack(pady=10)
    tk.Button(root, text="Client Login", width=25, command=client_login, bg="#FF9800", fg="white").pack(pady=10)
    tk.Button(root, text="Exit", width=25, command=root.destroy, bg="#f44336", fg="white").pack(pady=20)

main_menu()
root.mainloop()
