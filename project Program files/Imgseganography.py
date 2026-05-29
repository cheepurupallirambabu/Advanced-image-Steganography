import tkinter as tk
from tkinter import messagebox
from tkinter import filedialog
import os
import subprocess
import threading
from cryptography.fernet import Fernet, InvalidToken
from PIL import Image
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

# --- Global Variables / Constants ---
# IMPORTANT: For this code to work, you must enable "Less Secure App Access" 
# or use an App Password for the sender Gmail account.
SENDER_EMAIL = 'cheepurupallirambabu90@gmail.com'
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
# This is the App Password for the above email
SMTP_PASSWORD = 'txcn skjl pzfp nvvt' 

# Dummy root for messageboxes if main window is destroyed
root = tk.Tk()
root.withdraw()

# --- ENCRYPTION & IMAGE EMBEDDING FUNCTION ---
def encrypt_and_embed(image_path, message_entry, output_path="encoded_image.png"):
    try:
        key = Fernet.generate_key()
        f = Fernet(key)
        secret_message = f.encrypt(message_entry.encode())
        # Use a unique delimiter with non-Base64 characters (#)
        secret_message += b'###STEGA-EOF###'

        # Open the image
        image = Image.open(image_path)
        image = image.convert("RGB")
        width, height = image.size
        pixels = image.load()

        # Convert data to a binary string
        binary_secret = ''.join(format(byte, '08b') for byte in secret_message)

        # Check capacity
        max_bits = (width * height) * 3
        if len(binary_secret) > max_bits:
            raise ValueError("Secret message is too long to fit in the image.")

        # Embed the secret message
        index = 0
        for y in range(height):
            for x in range(width):
                if index < len(binary_secret):
                    r, g, b = pixels[x, y]
                    r_new, g_new, b_new = r, g, b

                    # Modify LSB of red channel
                    if index < len(binary_secret):
                        r_bin = format(r, '08b')
                        r_new = int(r_bin[:-1] + binary_secret[index], 2)
                        index += 1
                    # Modify LSB of green channel
                    if index < len(binary_secret):
                        g_bin = format(g, '08b')
                        g_new = int(g_bin[:-1] + binary_secret[index], 2)
                        index += 1
                    # Modify LSB of blue channel
                    if index < len(binary_secret):
                        b_bin = format(b, '08b')
                        b_new = int(b_bin[:-1] + binary_secret[index], 2)
                        index += 1
                    pixels[x, y] = (r_new, g_new, b_new)
                else:
                    break
            if index >= len(binary_secret):
                break

        # Save encoded image directly
        image.save(output_path)

        return key, output_path

    except Exception as e:
        messagebox.showerror("Error", f"Encryption/Embedding failed: {e}")
        return None, None

# --- EMAIL SENDING FUNCTION ---
def send_email(receiver_email, subject, message_body, image_path, loading_window):
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = receiver_email
        msg['Subject'] = subject

        # Attach the image
        with open(image_path, "rb") as f:
            part = MIMEApplication(f.read(), Name=os.path.basename(image_path))
        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(image_path)}"'
        msg.attach(part)

        # Attach text body
        msg.attach(MIMEText(message_body, 'plain'))

        # Connect to SMTP
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SMTP_PASSWORD)

        server.send_message(msg)
        server.quit()

        root.after(0, loading_window.destroy)
        root.after(0, lambda: messagebox.showinfo("Info", "Image encrypted and email sent successfully."))

    except smtplib.SMTPAuthenticationError:
        root.after(0, loading_window.destroy)
        root.after(0, lambda: messagebox.showerror("Error", "Email Authentication Failed. Please check your App Password."))
    except smtplib.SMTPRecipientsRefused:
        root.after(0, loading_window.destroy)
        root.after(0, lambda: messagebox.showerror("Error", "Invalid Email Address"))
    except Exception as e:
        root.after(0, loading_window.destroy)
        root.after(0, lambda: messagebox.showerror("Error", f"Email failed: {e}"))

# --- DECRYPTION & EXTRACTION FUNCTION ---
def decrypt_and_extract(file_path, password, loading_window):
    try:
        # The key is a string from user input, encode it to bytes for Fernet
        key = password.encode()

        encoded_image = Image.open(file_path)
        if encoded_image.mode != 'RGB':
            messagebox.showerror("Error", "Please select an encrypted RGB photo.")
            loading_window.destroy()
            return
            
        width, height = encoded_image.size
        pixels = encoded_image.load()

        # Extract LSBs as bits directly for performance and memory efficiency
        extracted_bits = []
        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]
                extracted_bits.append(r & 1)
                extracted_bits.append(g & 1)
                extracted_bits.append(b & 1)

        all_bytes = bytearray()
        for i in range(0, len(extracted_bits) - 7, 8):
            byte_val = (extracted_bits[i]<<7) | (extracted_bits[i+1]<<6) | (extracted_bits[i+2]<<5) | \
                       (extracted_bits[i+3]<<4) | (extracted_bits[i+4]<<3) | (extracted_bits[i+5]<<2) | \
                       (extracted_bits[i+6]<<1) | extracted_bits[i+7]
            all_bytes.append(byte_val)

        # Find the delimiter to extract the encrypted message
        delimiter = b'###STEGA-EOF###'
        delimiter_pos = all_bytes.find(delimiter)

        if delimiter_pos == -1:
            raise ValueError("Hidden message delimiter not found. The image may be corrupt or not contain a message.")

        message_bytes = bytes(all_bytes[:delimiter_pos])

        # Decrypt
        f = Fernet(key)
        original_message = f.decrypt(message_bytes).decode()

        loading_window.destroy()
        messagebox.showinfo("Info", f"The Hidden Text is\n{original_message}")
        print(original_message)

    except InvalidToken:
        messagebox.showerror("Error", "Invalid Key. Decryption failed")
        loading_window.destroy()
    except Exception as e:
        messagebox.showerror("Error", f"Decryption Error: {e}")
        loading_window.destroy()

# --- MOCK GUI HANDLERS ---
# Since the screenshots provided only show the logic functions, 
# I am creating a simple wrapper to run the logic.

def run_encryption_flow():
    # Simulate User Input
    print("--- STARTING ENCRYPTION ---")
    file_path = filedialog.askopenfilename(title="Select Image", filetypes=[("Image Files", "*.png *.jpg *.jpeg")])
    if not file_path:
        return

    # Use a fixed password for demonstration, or prompt user
    secret_text = "This is a secret message from Python."
    
    print("Embedding message...")
    key, output_path = encrypt_and_embed(file_path, secret_text)
    
    if key and output_path:
        print(f"Key: {key.decode()}")
        # Simulate loading window
        loading = tk.Toplevel()
        loading.title("Loading")
        tk.Label(loading, text="Sending Email...").pack()
        loading.update()
        
        # Use the logic from Img 4
        receiver_email = "testreceiver@example.com" # Replace with valid email for testing
        subject = "The Key and Encrypted Image"
        message_body = f"The Key for Encrypted Image is:\n{key.decode()}"

        # The global credentials are used directly in the send_email function
        threading.Thread(target=send_email, args=(receiver_email, subject, message_body, output_path, loading)).start()

def run_decryption_flow():
    print("--- STARTING DECRYPTION ---")
    file_path = filedialog.askopenfilename(title="Select Encoded Image", filetypes=[("PNG Files", "*.png")])
    if not file_path:
        return

    password = "gAAAAABmZ..." # Input logic simulated here. User would normally paste key.
    # For this strict reproduction, we assume the user provides the correct key.
    password = input("Paste the Fernet Key here: ") 
    
    loading = tk.Toplevel()
    loading.title("Loading")
    tk.Label(loading, text="Decrypting...").pack()
    loading.update()
    
    decrypt_and_extract(file_path, password, loading)

if __name__ == "__main__":
    print("Steganography Tool based on Screenshots")
    print("1. Encrypt and Embed")
    print("2. Decrypt and Extract")
    choice = input("Select Option (1/2): ")
    
    if choice == "1":
        run_encryption_flow()
    elif choice == "2":
        run_decryption_flow()
    else:
        print("Invalid choice")