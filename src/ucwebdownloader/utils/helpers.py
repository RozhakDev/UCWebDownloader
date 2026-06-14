"""
Utilitas pembantu bersama untuk aplikasi.

Menyediakan fungsi kecil untuk memformat durasi dan 
ukuran file ke dalam format yang mudah dibaca manusia.
"""

def format_duration(seconds: int) -> str:
    """
    Mengonversi detik menjadi string stempel waktu.
    
    Args:
        seconds (int): Total detik yang akan diformat.
        
    Returns:
        str: Waktu terformat dalam HH:MM:SS.
    """
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"

def format_size(bytes_size: int) -> float:
    """
    Mengonversi byte menjadi Megabyte.
    
    Args:
        bytes_size (int): Ukuran dalam byte mentah.
        
    Returns:
        float: Ukuran dalam MB yang dibulatkan ke dua tempat desimal.
    """
    return round(bytes_size / 1024 / 1024, 2)