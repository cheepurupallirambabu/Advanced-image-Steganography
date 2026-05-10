import os
import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.application import MIMEApplication
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from cryptography.fernet import Fernet, InvalidToken
from PIL import Image
import ast

app = Flask(__name__)
app.secret_key = 'supersecretkey'
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- HARDCODED SENDER CREDENTIALS ---
SENDER_EMAIL = "doraemonmr00@gmail.com"
SENDER_APP_PASSWORD = "joow kljl blup xcbs"  # This is the App Password

# --- HELPER: SEND EMAIL FUNCTION ---
def send_email_with_attachment(receiver_email, subject, body, attachment_path, key):
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = receiver_email
        msg['Subject'] = subject

        # Attach text body
        msg.attach(MIMEText(body, 'plain'))

        # Attach the image file
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as f:
                part = MIMEApplication(f.read(), Name="encoded_image.png")
            part['Content-Disposition'] = f'attachment; filename="encoded_image.png"'
            msg.attach(part)

        # Connect to SMTP and send
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        return True, "Email sent successfully!"
    except Exception as e:
        return False, f"Email sending failed: {str(e)}"

# --- HELPER: ENCRYPT AND EMBED ---
def encrypt_and_embed(image_path, secret_text):
    try:
        key = Fernet.generate_key()
        f = Fernet(key)
        encrypted_msg = f.encrypt(secret_text.encode())
        
        img = Image.open(image_path)
        img = img.convert("RGB")
        pixels = list(img.getdata())
        width, height = img.size

        # Convert Message to Binary
        msg_str = str(encrypted_msg) + '\n'
        binary_secret = ''.join(format(ord(c), '08b') for c in msg_str)
        
        max_bits = width * height * 3
        if len(binary_secret) > max_bits:
            raise ValueError("Message too long for this image.")

        # Embed Logic
        index = 0
        new_pixels = []
        for pixel in pixels:
            r, g, b = pixel
            if index < len(binary_secret):
                if index + 2 < len(binary_secret):
                    r_bin = format(r, '08b')[:-1] + binary_secret[index]
                    g_bin = format(g, '08b')[:-1] + binary_secret[index + 1]
                    b_bin = format(b, '08b')[:-1] + binary_secret[index + 2]
                    new_pixels.append((int(r_bin, 2), int(g_bin, 2), int(b_bin, 2)))
                    index += 3
                else:
                    new_pixels.append(pixel)
            else:
                new_pixels.append(pixel)

        encoded_img = Image.new("RGB", (width, height))
        encoded_img.putdata(new_pixels)
        
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], 'encoded_image.png')
        encoded_img.save(output_path)
        
        return key.decode(), output_path
    except Exception as e:
        return None, str(e)

# --- HELPER: DECRYPT AND EXTRACT ---
def decrypt_and_extract(image_path, user_key):
    try:
        img = Image.open(image_path)
        pixels = list(img.getdata())

        binary_secret = ""
        for r, g, b in pixels:
            binary_secret += format(r, '08b')[-1]
            binary_secret += format(g, '08b')[-1]
            binary_secret += format(b, '08b')[-1]

        secret_msg = ""
        for i in range(0, len(binary_secret), 8):
            if i + 8 > len(binary_secret):
                break
            byte = binary_secret[i:i+8]
            try:
                char = chr(int(byte, 2))
                if char == '\n':
                    break
                secret_msg += char
            except ValueError:
                break
        
        clean_rep = secret_msg.strip()
        if clean_rep.startswith("b'") or clean_rep.startswith('b"'):
            encrypted_bytes = ast.literal_eval(clean_rep)
        else:
            clean_msg = secret_msg.replace("b'", "").replace("'", "").strip()
            encrypted_bytes = clean_msg.encode('utf-8')

        f = Fernet(user_key.encode())
        original_msg = f.decrypt(encrypted_bytes).decode()
        return original_msg, None

    except InvalidToken:
        return None, "Invalid Key provided."
    except Exception as e:
        return None, f"Decryption Error: {str(e)}"

# --- ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/encrypt', methods=['POST'])
def encrypt():
    if 'image' not in request.files:
        flash('No file selected')
        return redirect('/')
    
    file = request.files['image']
    secret = request.form.get('secret_message')
    receiver_email = request.form.get('receiver_email')
    entered_password = request.form.get('app_password')
    
    if file.filename == '' or not secret or not receiver_email or not entered_password:
        flash('Please fill all fields including receiver email and password')
        return redirect('/')

    # 1. VERIFY APP PASSWORD
    if entered_password.strip() != SENDER_APP_PASSWORD:
        flash('Incorrect App Password. Please use the correct password: "joow kljl blup xcbs"')
        return redirect('/')

    # 2. Process Encryption (Password is correct)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'original.jpg')
    file.save(filepath)

    key, result = encrypt_and_embed(filepath, secret)
    
    if not key:
        flash(f"Encryption Error: {result}")
        return redirect('/')

    # 3. Send Email with Key and Encoded Image
    subject = "Your Encrypted Image & Decryption Key"
    body = f"""
Hello,

Your image has been encrypted successfully using Steganography.

Here is your DECRYPTION KEY: {key}

Please keep this key safe. You will need it to extract the hidden message from the image.

Download the attached encoded image and use the Decrypt page to reveal the hidden text.

Regards,
Steganography Tool
"""

    email_success, email_msg = send_email_with_attachment(
        receiver_email, 
        subject, 
        body, 
        os.path.join(app.config['UPLOAD_FOLDER'], 'encoded_image.png'),
        key
    )
    
    if not email_success:
        flash(email_msg)
        # Still show success for encryption but with email warning
        return render_template('index.html', 
                               success=True, 
                               key=key, 
                               download_link='download_encoded',
                               email_warning=email_msg)
    
    return render_template('index.html', 
                           success=True, 
                           key=key, 
                           download_link='download_encoded',
                           email_sent=True,
                           recipient=receiver_email)

@app.route('/download_encoded')
def download_encoded():
    path = os.path.join(app.config['UPLOAD_FOLDER'], 'encoded_image.png')
    return send_file(path, as_attachment=True)

@app.route('/decrypt_page')
def decrypt_page():
    return render_template('decrypt.html')

@app.route('/decrypt', methods=['POST'])
def decrypt():
    file = request.files['encoded_image']
    key = request.form.get('key')
    
    if not file or not key:
        flash('Please select image and enter key')
        return redirect('/decrypt_page')
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'to_decode.png')
    file.save(filepath)

    message, error = decrypt_and_extract(filepath, key)
    
    if message:
        return render_template('decrypt.html', success=True, message=message)
    else:
        flash(f"Decryption Failed: {error}")
        return redirect('/decrypt_page')

if __name__ == '__main__':
    app.run(debug=True, port=5000)