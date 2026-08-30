import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import queue
import os
import shutil
import io
from pathlib import Path
from PIL import Image, ImageCms
import sys

if getattr(sys, 'frozen', False):
    ROOT_DIR = Path(sys.executable).parent
else:
    ROOT_DIR = Path(__file__).resolve().parent.parent

class AssetOrganizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Asset Organizer Pro")
        self.geometry("600x500")
        self.configure(bg="#2c3e50")
        self.ui_queue = queue.Queue()
        self.cancel_event = threading.Event()
        self.running = False
        self._setup_ui()
        self._pump_ui_queue()

    def _setup_ui(self):
        main_frame = tk.Frame(self, bg="#2c3e50", padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        lbl_title = tk.Label(main_frame, text="Smart Bulk Asset Organizer", font=("Segoe UI", 16, "bold"), bg="#2c3e50", fg="white")
        lbl_title.pack(pady=(0, 20))

        # Target Folder
        frame_in = tk.Frame(main_frame, bg="#2c3e50")
        frame_in.pack(fill="x", pady=10)
        lbl_in = tk.Label(frame_in, text="Target Directory:", bg="#2c3e50", fg="white", font=("Segoe UI", 10))
        lbl_in.pack(side="left")
        self.str_in = tk.StringVar(value="")
        entry_in = tk.Entry(frame_in, textvariable=self.str_in, font=("Segoe UI", 10), state="readonly", width=35)
        entry_in.pack(side="left", padx=10)
        btn_browse_in = tk.Button(frame_in, text="Browse", command=self.browse_in)
        btn_browse_in.pack(side="left")

        # Sort Mode
        frame_mode = tk.Frame(main_frame, bg="#2c3e50")
        frame_mode.pack(fill="x", pady=10)
        lbl_mode = tk.Label(frame_mode, text="Sort Criteria:", bg="#2c3e50", fg="white", font=("Segoe UI", 10))
        lbl_mode.pack(side="left")
        self.str_mode = tk.StringVar(value="Resolution")
        mode_dropdown = ttk.Combobox(frame_mode, textvariable=self.str_mode, values=["Extension", "Resolution", "Aspect Ratio", "Color Profile"], state="readonly", width=20)
        mode_dropdown.pack(side="left", padx=10)

        # Controls
        frame_ctrl = tk.Frame(main_frame, bg="#2c3e50")
        frame_ctrl.pack(fill="x", pady=15)
        self.btn_start = tk.Button(frame_ctrl, text="📂 ORGANIZE", font=("Segoe UI", 11, "bold"), bg="#2980b9", fg="white", command=self.start_org)
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.btn_cancel = tk.Button(frame_ctrl, text="■ STOP", font=("Segoe UI", 11, "bold"), bg="#c0392b", fg="white", state="disabled", command=self.stop_org)
        self.btn_cancel.pack(side="left", fill="x", expand=True, padx=(5, 0))

        # Progress and Log
        self.progress = ttk.Progressbar(main_frame, orient="horizontal", mode="determinate")
        self.progress.pack(fill="x", pady=(10, 5))
        self.log_box = tk.Text(main_frame, height=8, font=("Consolas", 9), bg="#1e272e", fg="#d2dae2")
        self.log_box.pack(fill="both", expand=True)

    def browse_in(self):
        folder = filedialog.askdirectory()
        if folder:
            self.str_in.set(folder)

    def log(self, message):
        self.ui_queue.put(("log", message))

    def _pump_ui_queue(self):
        try:
            while True:
                msg_type, data = self.ui_queue.get_nowait()
                if msg_type == "log":
                    self.log_box.insert(tk.END, data + "\n")
                    self.log_box.see(tk.END)
                elif msg_type == "progress":
                    self.progress["value"] = data
                elif msg_type == "progress_max":
                    self.progress["maximum"] = data
                elif msg_type == "finish":
                    self.btn_start.config(state="normal", text="📂 ORGANIZE", bg="#2980b9")
                    self.btn_cancel.config(state="disabled")
                    self.running = False
        except queue.Empty:
            pass
        finally:
            self.after(100, self._pump_ui_queue)

    def start_org(self):
        target_dir = self.str_in.get()
        if not target_dir or not os.path.isdir(target_dir):
            messagebox.showwarning("Warning", "Please select a valid directory.")
            return

        self.running = True
        self.cancel_event.clear()
        self.btn_start.config(state="disabled", text="Organizing...", bg="#7f8c8d")
        self.btn_cancel.config(state="normal")
        self.log_box.delete("1.0", tk.END)
        self.progress["value"] = 0

        mode = self.str_mode.get()
        threading.Thread(target=self._org_thread, args=(Path(target_dir), mode), daemon=True).start()

    def stop_org(self):
        if self.running:
            self.cancel_event.set()
            self.log("[!] Stop requested...")
            self.btn_cancel.config(state="disabled", text="Stopping...")

    def _get_resolution_category(self, width, height):
        if width >= 3840 or height >= 2160: return "4K_and_Above"
        elif width >= 1920 or height >= 1080: return "1080p_FHD"
        elif width >= 1280 or height >= 720: return "720p_HD"
        else: return "Low_Res"

    def _get_aspect_category(self, width, height):
        ratio = width / height if height else 1
        if ratio > 1.2: return "Landscape"
        elif ratio < 0.8: return "Portrait"
        else: return "Square"

    def _get_color_profile(self, img):
        if img.mode == 'CMYK': return "CMYK"
        elif img.mode == 'L': return "Grayscale"
        elif img.mode == 'RGBA': return "RGBA_Transparent"
        
        # Check ICC Profile
        icc = img.info.get('icc_profile')
        if icc:
            try:
                prof = ImageCms.ImageCmsProfile(io.BytesIO(icc))
                if 'Display P3' in prof.profile.profile_description:
                    return "Display_P3"
            except: pass
        return "sRGB"

    def _org_thread(self, target_dir, mode):
        try:
            valid_exts = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tiff", ".svg", ".eps", ".mp4"}
            files = []
            for p in target_dir.iterdir():
                if p.is_file() and p.suffix.lower() in valid_exts:
                    files.append(p)
            
            if not files:
                self.log("[-] No valid files to organize in root directory.")
                return

            self.ui_queue.put(("progress_max", len(files)))
            self.log(f"[*] Found {len(files)} files. Organizing by {mode}...")

            success_count = 0
            for idx, f in enumerate(files, 1):
                if self.cancel_event.is_set():
                    self.log("[!] Aborted.")
                    break

                category = "Unknown"
                if mode == "Extension":
                    category = f.suffix.lower().replace(".", "").upper() or "NO_EXT"
                elif mode in ["Resolution", "Aspect Ratio", "Color Profile"]:
                    try:
                        with Image.open(f) as img:
                            w, h = img.size
                            if mode == "Resolution": category = self._get_resolution_category(w, h)
                            elif mode == "Aspect Ratio": category = self._get_aspect_category(w, h)
                            elif mode == "Color Profile": category = self._get_color_profile(img)
                    except Exception:
                        category = "Unsupported_Or_Error"

                dest_dir = target_dir / category
                dest_dir.mkdir(exist_ok=True)
                dest_path = dest_dir / f.name

                # Avoid overwriting
                if dest_path.exists():
                    dest_path = dest_dir / f"{f.stem}_dup{f.suffix}"

                try:
                    shutil.move(str(f), str(dest_path))
                    success_count += 1
                except Exception as e:
                    self.log(f"[-] Failed to move {f.name}: {e}")

                if idx % 5 == 0:
                    self.ui_queue.put(("progress", idx))

            self.ui_queue.put(("progress", len(files)))
            self.log(f"\n[+] Organized {success_count}/{len(files)} files successfully!")
        except Exception as e:
            self.log(f"[-] Pipeline stopped: {e}")
        finally:
            self.ui_queue.put(("finish", None))
            self.log("[*] Task Completed.")

if __name__ == "__main__":
    app = AssetOrganizerApp()
    app.mainloop()
