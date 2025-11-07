    import pandas as pd
    import numpy as np
    import os
    from datetime import datetime
    import matplotlib.pyplot as plt

    ADMIN_FILE = 'admin_credentials.csv'
    CLIENT_FILE = 'client_data.csv'
    TRADE_FILE = 'trade_data.csv'

    def setup_files():
        if not os.path.exists(ADMIN_FILE):
            df = pd.DataFrame(columns=['username', 'password'])
            df.to_csv(ADMIN_FILE, index=False)
            df = pd.DataFrame([{'username': 'admin', 'password': 'admin123'}])
            df.to_csv(ADMIN_FILE, index=False)
            
        if not os.path.exists(CLIENT_FILE):
            pd.DataFrame(columns=['ClientID', 'Username', 'Password', 'BusinessName', 'Approved']).to_csv(CLIENT_FILE, index=False)

        if not os.path.exists(TRADE_FILE):
            pd.DataFrame(columns=['ClientID', 'Product', 'TradeValue', 'TradeType', 'Date']).to_csv(TRADE_FILE, index=False)

    def admin_login():
        username = input("Enter admin username: ")
        password = input("Enter admin password: ")
        admins = pd.read_csv(ADMIN_FILE)
        if ((admins['username'] == username) & (admins['password'] == password)).any():
            print(f"\n✅ Login successful. Welcome, {username}!\n")
            admin_menu()
        else:
            print("❌ Invalid credentials.")

    def view_clients():
        clients = pd.read_csv(CLIENT_FILE)
        if clients.empty:
            print("No clients registered yet.")
        else:
            print("\nRegistered Clients:\n", clients)

    def approve_client():
        clients = pd.read_csv(CLIENT_FILE)
        client_id = input("Enter ClientID to approve: ")
        if client_id in clients['ClientID'].values:
            clients.loc[clients['ClientID'] == client_id, 'Approved'] = 'Yes'
            clients.to_csv(CLIENT_FILE, index=False)
            print("✅ Client approved successfully!")
        else:
            print("❌ Client ID not found.")

    def view_trade_data():
        if os.path.exists(TRADE_FILE):
            df = pd.read_csv(TRADE_FILE)
            print("\nTrade Records:\n", df)
        else:
            print("No trade data available.")

    def generate_reports():
        df = pd.read_csv(TRADE_FILE)
        if df.empty:
            print("No data to generate report.")
            return
        summary = df.groupby('TradeType')['TradeValue'].sum()
        summary.to_csv('trade_summary_report.csv')
        print("\n✅ Trade summary report generated: trade_summary_report.csv\n")
        print(summary)

    def visualize_trade_trends():
        df = pd.read_csv(TRADE_FILE)
        if df.empty:
            print("No trade data to visualize.")
            return
        summary = df.groupby('Product')['TradeValue'].sum().sort_values(ascending=False).head(10)
        summary.plot(kind='bar', title='Top 10 Traded Products', color='teal')
        plt.xlabel('Product')
        plt.ylabel('Total Trade Value')
        plt.tight_layout()
        plt.show()

    def process_trade_data():
        df = pd.read_csv(TRADE_FILE)
        if df.empty:
            print("No data to process.")
            return
        df.dropna(inplace=True)
        total_exports = np.sum(df[df['TradeType'] == 'Export']['TradeValue'])
        total_imports = np.sum(df[df['TradeType'] == 'Import']['TradeValue'])
        trade_balance = total_exports - total_imports
        print("\n===== Trade Summary =====")
        print(f"Total Exports: {total_exports}")
        print(f"Total Imports: {total_imports}")
        print(f"Trade Balance: {trade_balance}")

    def admin_menu():
        while True:
            print("""
    ==== Admin Menu ====
    1. View Registered Clients
    2. Approve Client
    3. View Trade Data
    4. Process Trade Data
    5. Generate Reports
    6. Visualize Trade Trends
    7. Logout
    """)
            choice = input("Enter choice: ")
            if choice == '1':
                view_clients()
            elif choice == '2':
                approve_client()
            elif choice == '3':
                view_trade_data()
            elif choice == '4':
                process_trade_data()
            elif choice == '5':
                generate_reports()
            elif choice == '6':
                visualize_trade_trends()
            elif choice == '7':
                print("Logging out...\n")
                break
            else:
                print("Invalid choice.")

    def register_client():
        client_id = input("Enter new Client ID: ")
        username = input("Choose username: ")
        password = input("Choose password: ")
        business = input("Enter Business Name: ")

        clients = pd.read_csv(CLIENT_FILE)
        if username in clients['Username'].values:
            print("❌ Username already exists!")
            return

        new_client = {'ClientID': client_id, 'Username': username, 'Password': password, 'BusinessName': business, 'Approved': 'No'}
        clients = pd.concat([clients, pd.DataFrame([new_client])], ignore_index=True)
        clients.to_csv(CLIENT_FILE, index=False)
        print("✅ Registration successful! Awaiting admin approval.")

    def client_login():
        username = input("Enter username: ")
        password = input("Enter password: ")
        clients = pd.read_csv(CLIENT_FILE)
        user = clients[(clients['Username'] == username) & (clients['Password'] == password)]
        if not user.empty:
            approved = user.iloc[0]['Approved']
            if approved == 'Yes':
                print(f"\n✅ Welcome {username}! Access granted.\n")
                client_menu(user.iloc[0]['ClientID'])
            else:
                print("⚠️ Account not approved by admin yet.")
        else:
            print("❌ Invalid login credentials.")

    def add_trade_record(client_id):
        product = input("Enter product name: ")
        trade_type = input("Enter Trade Type (Export/Import): ")
        value = float(input("Enter trade value: "))

        data = {
            'ClientID': client_id,
            'Product': product,
            'TradeValue': value,
            'TradeType': trade_type,
            'Date': datetime.now().strftime("%Y-%m-%d")
        }
        df = pd.DataFrame([data])
        df.to_csv(TRADE_FILE, mode='a', header=False, index=False)
        print("✅ Trade record added successfully.")

    def view_my_trades(client_id):
        df = pd.read_csv(TRADE_FILE)
        client_data = df[df['ClientID'] == client_id]
        if client_data.empty:
            print("No trade records found.")
        else:
            print("\nYour Trade Records:\n", client_data)

    def client_menu(client_id):
        while True:
            print("""
    ==== Client Menu ====
    1. Add Trade Record
    2. View My Trade Records
    3. Logout
    """)
            choice = input("Enter choice: ")
            if choice == '1':
                add_trade_record(client_id)
            elif choice == '2':
                view_my_trades(client_id)
            elif choice == '3':
                print("Logging out...\n")
                break
            else:
                print("Invalid choice.")


    def main_menu():
        setup_files()
        print("======================================")
        print("🚢 EXPORTS/IMPORTS TRADE PORTAL SYSTEM")
        print("======================================")

        while True:
            print("""
    Main Menu:
    1. Admin Login
    2. Client Registration
    3. Client Login
    4. Exit
    """)
            choice = input("Enter choice: ")
            if choice == '1':
                admin_login()
            elif choice == '2':
                register_client()
            elif choice == '3':
                client_login()
            elif choice == '4':
                print("Thank you for using the Trade Portal. Goodbye!")
                break
            else:
                print("Invalid option, please try again.")

    if __name__ == "__main__":
        main_menu()
