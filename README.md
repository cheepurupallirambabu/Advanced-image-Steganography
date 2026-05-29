# 🔐 Advanced Image Steganography Tool

A secure, modern steganography suite that allows you to encrypt secret messages and embed them directly inside the pixels of images using the **Least Significant Bit (LSB)** substitution technique. 

To maximize usability, the project includes both a **beautiful web interface** and a **lightweight Tkinter GUI/CLI application**, both of which have been packaged into standalone `.exe` executables for zero-setup execution.

---

## 🚀 Features

*   **Symmetric Cryptography**: Uses python's robust `cryptography` library (`Fernet`) to securely encrypt messages before embedding them in images.
*   **Pixel-Level LSB Steganography**: Embeds the encrypted bytes directly within the red, green, and blue channels of your images with zero visible alteration to the image quality.
*   **Automatic Email Dispatch**: Integrates Gmail SMTP server to send the newly generated stego-image (encoded image) and its decryption key directly to the recipient's email address.
*   **Two Execution Interfaces**:
    1.  **Web Interface**: Built with Python + Flask + CSS. Clean, responsive dark-theme design.
    2.  **Desktop Tkinter App**: Fast desktop application for instant command-line selection combined with interactive Tkinter file dialogues.
*   **Zero-Dependency Executables**: Pre-compiled standalone `.exe` binaries are ready to run on Windows without needing Python or pip installed.

---

## 📦 Run Standalone (No Installation Required)

For Windows users, you can launch the application immediately using the pre-compiled executables found in the root directory:

### 1. Web Application (`Steganography_Web_App.exe`)
*   Double-click [Steganography_Web_App.exe](file:///d:/image-Steganography/Steganography_Web_App.exe).
*   A console window will open, launching a local web server, and your default web browser will automatically open [http://127.0.0.1:5000/](http://127.0.0.1:5000/).
*   *To shut down the application, simply close the console window.*

### 2. Desktop Tkinter/CLI Tool (`Steganography_Tk_App.exe`)
*   Double-click [Steganography_Tk_App.exe](file:///d:/image-Steganography/Steganography_Tk_App.exe).
*   It will open a console prompt asking you to choose between:
    *   `1. Encrypt and Embed`
    *   `2. Decrypt and Extract`
*   Interactive file selector windows will guide you through picking target images and location outputs.

---

## 🛠️ Run from Source (For Developers)

If you wish to run, modify, or rebuild the application from the python code:

### Prerequisites
*   Python 3.8 or higher installed on your system.

### 1. Install Dependencies
Navigate to the root directory and install requirements:
```bash
pip install -r requirements.txt
```

### 2. Start the Applications

*   **To run the Flask Web Application**:
    ```bash
    python "project Program files/app.py"
    ```
    Open your browser to `http://127.0.0.1:5000/`.

*   **To run the Tkinter/CLI Application**:
    ```bash
    python "project Program files/Imgseganography.py"
    ```

---

## 🕹️ Step-by-Step Usage Guide

### 🔒 Encrypt and Hide a Message
1.  **Receiver Email**: Enter the recipient's email address.
2.  **App Password**: Input the verified Gmail App Password (default configured password: `joow kljl blup xcbs`).
3.  **Select Image**: Choose a high-quality carrier image (supports `.png`, `.jpg`, `.jpeg`).
4.  **Secret Message**: Type the message you want to hide.
5.  **Submit**: Click **Encrypt & Send via Email** (or follow console instructions in the desktop app).
6.  **Results**:
    *   The recipient will receive an email containing a secure **Decryption Key** and the encoded image (`encoded_image.png`) as an attachment.
    *   You will also get a download link on the page to save the output image locally.

### 🔓 Extract and Decrypt a Message
1.  Navigate to the **Decrypt Page** (on the web app or select option `2` in the Tkinter app).
2.  **Select Encoded Image**: Upload the pixel-modified `encoded_image.png`.
3.  **Decryption Key**: Paste the exact Fernet key received via email or generated during the encryption step.
4.  **Extract**: Click **Decrypt** to reveal the secret text message.

---

## ⚙️ SMTP Email Configuration

The application is pre-configured to send emails via a testing Gmail account. If you want to use your own email account to dispatch messages:

1.  Open the source files: [project Program files/app.py](file:///d:/image-Steganography/project%20Program%20files/app.py) and [project Program files/Imgseganography.py](file:///d:/image-Steganography/project%20Program%20files/Imgseganography.py).
2.  Locate the following constants near the top:
    ```python
    SENDER_EMAIL = "your-gmail@gmail.com"
    SENDER_APP_PASSWORD = "your-app-password" # App Passwords are generated in your Google Account settings
    ```
3.  Replace them with your own details.
4.  *(Optional)* Recompile the executable using PyInstaller:
    ```bash
    pyinstaller --name="Steganography_Web_App" --add-data "templates;templates" --onefile app.py
    ```

---

## 📁 Project Structure

```
image-Steganography/
│
├── Steganography_Web_App.exe     # Pre-compiled Flask Web App
├── Steganography_Tk_App.exe      # Pre-compiled Tkinter CLI/GUI App
├── requirements.txt              # Project Python dependencies
├── README.md                     # Documentation
│
└── project Program files/        # Source directory
    ├── app.py                    # Flask server & web app entrypoint
    ├── Imgseganography.py        # Desktop interface entrypoint
    ├── requirements.txt          # Source requirements with credentials
    └── templates/                # Web UI views
        ├── index.html            # Encryption UI page
        └── decrypt.html          # Decryption UI page
```

---

## ⚠️ Security Notice
This application is designed for demonstration and educational purposes. Storing passwords and App Passwords directly in the source code or plaintext configuration files is not recommended for production applications. Keep your personal app passwords secure!