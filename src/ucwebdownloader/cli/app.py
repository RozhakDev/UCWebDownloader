import sys
from rich.rule import Rule
from .formatter import CLIFormatter, console
from ..core.engine import UCWebDownloader

class UCWebCLI:
    """
    Kelas manajemen untuk alur aplikasi CLI.
    
    Kelas ini menangani input pengguna dan mengoordinasikan tugas 
    antara mesin inti dan pemformat visual.
    """

    def __init__(self):
        """Menginisialisasi komponen mesin inti dan pemformat UI."""
        self.downloader = UCWebDownloader()
        self.formatter = CLIFormatter()

    def run(self):
        """
        Memulai eksekusi aplikasi utama.
        
        Menampilkan banner, meminta tautan, dan mengelola 
        proses ekstraksi hingga selesai.
        """
        self.formatter.show_banner()

        try:
            link = console.input("\n[highlight]Masukkan tautan berbagi UCWeb:[/highlight] ").strip()
            if not link:
                self.formatter.show_error("Tautan sumber diperlukan")
                return

            with self.formatter.get_progress_animation() as progress:
                task = progress.add_task("[cyan]Memproses folder...", total=None)
                
                def update_progress(current, total, name):
                    """Memperbarui tugas progres Rich dengan detail file."""
                    progress.update(task, description=f"[cyan]Mengambil: {name[:30]}...", completed=current, total=total)

                result = self.downloader.process_folder(link, on_progress=update_progress)

            if result.get("status") == "success":
                videos = result.get("videos", [])
                successful_videos = [v for v in videos if v.get("status") == "success"]
                
                self.formatter.show_success(f"Berhasil memproses {len(successful_videos)} video")
                self.formatter.show_stats({"total": len(successful_videos)})
                
                for video in videos:
                    if video.get("status") == "success":
                        self.formatter.print_video_link(video)
                console.print(Rule(style="dim", characters="-"))
                console.print("\n[dim]Semua tautan telah diproses dan siap diambil.[/dim]\n")

        except KeyboardInterrupt:
            print("\n")
            self.formatter.show_info("Operasi dibatalkan oleh pengguna")
            sys.exit(0)
        except Exception as e:
            self.formatter.show_error(f"Terjadi galat tidak terduga: {str(e)}")
            sys.exit(1)