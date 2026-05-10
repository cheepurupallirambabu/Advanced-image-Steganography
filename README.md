# 🔐 Steganography Tool with Email Verification

A secure web-based Steganography application that hides encrypted messages inside images using LSB (Least Significant Bit) substitution. The application verifies the sender using a hardcoded App Password and automatically emails the encrypted image and decryption key to the recipient.

## 🚀 Features

- **Image Steganography**: Hides encrypted text messages inside image pixels using LSB technique.
- **Cryptography**: Uses `Fernet` (symmetric encryption) to encrypt messages before embedding.
- **Email Automation**: Automatically sends the encoded image and decryption key to the receiver's email.
- **Password Verification**: Verifies the App Password before allowing encryption.
- **Web Interface**: Modern, responsive UI built with HTML/CSS and Flask.
- **Decryption Module**: Extracts and decrypts hidden messages from encoded images.

## 📋 Prerequisites

- Python 3.8 or higher
- Gmail account with App Password enabled (for sending emails)
- The App Password used in this project: `joow kljl blup xcbs`

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/steganography-tool.git
cd steganography-tool