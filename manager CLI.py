import os
import json
import hashlib
import getpass
from Crypto.Cipher import AES
import base64

PASSWORD_FILE = "passwords.enc"
MASTER_HASH_FILE = "master.hash"

ENCRYPTION_KEY = b'0123456789012345' 

def pad(data):
    return data + (16 - len(data) % 16) * chr(16 - len(data) % 16).encode()

def unpad(data):
    return data[:-data[-1]]

def encrypt_data(data):
    cipher = AES.new(ENCRYPTION_KEY, AES.MODE_ECB)
    padded = pad(data.encode())
    encrypted = cipher.encrypt(padded)
    return base64.b64encode(encrypted).decode()

def decrypt_data(encrypted_data):
    """رمزگشایی داده با AES"""
    cipher = AES.new(ENCRYPTION_KEY, AES.MODE_ECB)
    decoded = base64.b64decode(encrypted_data)
    decrypted = cipher.decrypt(decoded)
    return unpad(decrypted).decode()

def setup_master_password():
    if os.path.exists(MASTER_HASH_FILE):
        return
    print("🔐 First time setup. Enter your master password.")
    pwd1 = getpass.getpass("Enter password: ")
    pwd2 = getpass.getpass("Enter password again: ")
    if pwd1 != pwd2:
        print("❌ Passwords don't match! Try again.")
        return
    hashed = hashlib.sha256(pwd1.encode()).hexdigest()
    with open(MASTER_HASH_FILE, "w") as f:
        f.write(hashed)
    print("✅ Master password saved.")

def verify_master_password():  # درست شد
    if not os.path.exists(MASTER_HASH_FILE):
        setup_master_password()
    with open(MASTER_HASH_FILE, "r") as f:
        stored_hash = f.read().strip()
    pwd = getpass.getpass("Enter master password: ")
    entered_hash = hashlib.sha256(pwd.encode()).hexdigest()
    if entered_hash != stored_hash:
        print("❌ Password is incorrect.")
        return False
    return True

def load_passwords():
    if not os.path.exists(PASSWORD_FILE):
        return {}
    try:
        with open(PASSWORD_FILE, "r") as f:
            encrypted_data = f.read()
            decrypted_str = decrypt_data(encrypted_data)
            return json.loads(decrypted_str)
    except Exception as e:
        print("Error loading passwords:", e)
        return {}

def save_passwords(data):
    try:
        json_str = json.dumps(data, indent=4)
        encrypted_data = encrypt_data(json_str)
        with open(PASSWORD_FILE, "w") as f:
            f.write(encrypted_data)
        return True
    except Exception as e:
        print("Error saving passwords:", e)
        return False

def add_password(data):
    site = input("Site name (like github.com): ").strip()
    if not site:
        print("Site name cannot be empty!")
        return
    username = input("Email/username: ").strip()
    password = getpass.getpass("Password: ")
    
    data[site] = {"username": username, "password": password}
    if save_passwords(data):
        print(f"✅ Password for {site} saved.")

def view_passwords(data):
    if not data:
        print("No passwords have been saved.")
        return
    print("\n" + "=" * 50)
    for idx, (site, info) in enumerate(data.items(), 1):
        print(f"{idx}. {site} -> user: {info['username']}")
    print("=" * 50)
    choice = input("To view a site's password, type its number (Enter to go back): ")
    if choice.isdigit():
        choice_idx = int(choice) - 1
        sites = list(data.keys())
        if 0 <= choice_idx < len(sites):
            site = sites[choice_idx]
            if verify_master_password():
                print(f"🔑 Password for {site}: {data[site]['password']}")
            else:
                print("Access denied.")
        else:
            print("Invalid number.")
def delete_password(data):
    if not data:
        print("No passwords exist.")
        return
    view_passwords(data)
    site = input("Exact name of the site you want to delete: ").strip()
    if site in data:
        del data[site]
        save_passwords(data)
        print(f"✅ {site} deleted.")
    else:
        print("Site not found.")

def generate_password():
    import secrets
    import string
    len_input = input("Password length (default 12): ")
    length = int(len_input) if len_input.isdigit() else 12
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    pwd = ''.join(secrets.choice(alphabet) for _ in range(length))
    print(f"🔐 Suggested password: {pwd}")

def main():
    if not verify_master_password():
        return
    data = load_passwords()

    while True:
        print("\n" + "=" * 40)
        print("🔐 Password Manager CLI")
        print("1. Add new password")
        print("2. See passwords")
        print("3. Delete password")
        print("4. Make a strong password")
        print("5. Exit")
        choice = input("Choice: ")
        
        if choice == "1":
            add_password(data)
        elif choice == "2":
            view_passwords(data)
        elif choice == "3":
            delete_password(data)
        elif choice == "4":
            generate_password()  
        elif choice == "5":
            break
        else:
            print("Wrong number!")
        input("\nPress Enter...")

if __name__ == "__main__": 
    main()