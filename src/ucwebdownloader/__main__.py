"""
UCWebDownloader - Utilitas Ekstraksi Tautan.

Modul ini berfungsi sebagai titik masuk utama untuk meluncurkan 
aplikasi CLI.
"""

from .cli.app import UCWebCLI

def main():
    """Menginisialisasi dan mengeksekusi aplikasi CLI."""
    app = UCWebCLI()
    app.run()

if __name__ == "__main__":
    main()