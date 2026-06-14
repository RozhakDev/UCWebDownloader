from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.theme import Theme
from rich.table import Table
from rich.text import Text
from rich.align import Align
from rich.rule import Rule

custom_theme = Theme({
    "brand": "bold cyan",
    "info": "cyan",
    "warning": "bold yellow",
    "error": "bold red",
    "success": "bold green",
    "dim": "grey50",
    "accent": "bold magenta"
})

console = Console(theme=custom_theme)

class CLIFormatter:
    """
    Pemformat visual untuk antarmuka baris perintah.
    
    Kelas ini menangani lapisan presentasi, termasuk banner, 
    animasi, dan output metadata akhir.
    """

    @staticmethod
    def show_banner():
        """
        Menampilkan banner aplikasi utama.
        
        Membersihkan terminal dan mencetak panel header terpusat 
        untuk menyambut pengguna.
        """
        console.clear()
        banner_text = Text.assemble(
            ("UC", "brand"), ("WEB", "white"), " ", ("DOWNLOADER", "brand"), "\n",
            ("Link Extraction Utility", "dim")
        )
        
        console.print("\n")
        console.print(Align.center(Panel(
            Align.center(banner_text),
            border_style="brand",
            padding=(1, 5),
            title="[dim]v1.0.0[/dim]",
            title_align="right"
        )))
        console.print(Rule(style="brand"))
        console.print("\n")

    @staticmethod
    def show_info(message: str):
        """
        Menunjukkan pesan informasi kepada pengguna.
        
        Args:
            message (str): Deskripsi teks yang akan ditampilkan.
        """
        console.print(f"[info]»[/info] {message}")

    @staticmethod
    def show_error(message: str):
        """
        Memberitahu pengguna tentang adanya galat.
        
        Args:
            message (str): Detail galat yang akan ditampilkan.
        """
        console.print(f"\n[error]![/error] {message}")

    @staticmethod
    def show_success(message: str):
        """
        Menunjukkan notifikasi keberhasilan.
        
        Args:
            message (str): Pesan keberhasilan yang akan ditampilkan.
        """
        console.print(f"\n[success]✔[/success] {message}")

    @staticmethod
    def get_progress_animation():
        """
        Membuat pelacak progres untuk pemindaian file.
        
        Returns:
            Progress: Instans Rich Progress yang telah dikonfigurasi.
        """
        return Progress(
            SpinnerColumn(spinner_name="dots", style="brand"),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=None, style="dim", complete_style="brand"),
            TaskProgressColumn(),
            console=console,
            transient=True
        )

    @staticmethod
    def show_stats(summary: dict):
        """
        Menunjukkan ringkasan singkat dari sesi ekstraksi.
        
        Args:
            summary (dict): Data yang berisi total file yang ditemukan.
        """
        table = Table(box=None, show_header=False, padding=(0, 2))
        table.add_row("[dim]Total Video:[/dim]", f"[brand]{summary.get('total', 0)}[/brand]")
        table.add_row("[dim]Pemrosesan:[/dim]", "[success]Selesai[/success]")
        
        console.print(Panel(table, title="[dim]Ringkasan Sesi[/dim]", title_align="left", border_style="dim", expand=False))
        console.print("\n")

    @staticmethod
    def print_video_link(video: dict):
        """
        Mencetak tautan video dan metadata akhir.
        
        Args:
            video (dict): Kamus yang berisi properti video.
        """
        name = video.get("name", "tidak dikenal")
        size = video.get("size_mb", 0)
        url = video.get("download", {}).get("url", "")
        index = video.get("index", 0)
        created = video.get("created_at", "N/A")
        
        v_info = video.get("video_info", {})
        duration = v_info.get("duration_formatted", "N/A")
        res = v_info.get("resolution", {})
        resolution = f"{res.get('width', 0)}x{res.get('height', 0)} ({res.get('label', 'N/A')})"

        console.print(Rule(style="dim", characters="─"))
        
        print(f"[{index}] {name}")
        print(f"    Ukuran   : {size} MB")
        print(f"    Dibuat   : {created}")
        print(f"    Durasi   : {duration}")
        print(f"    Kualitas : {resolution}")
        print(f"    Unduh    : {url}")