import os, sys, json, threading, queue, time, socket
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import yt_dlp
except ImportError:
    yt_dlp = None

try:
    import imageio_ffmpeg
except ImportError:
    imageio_ffmpeg = None

APP_NAME = "JB DOWNLOAD MANAGER"
CONFIG_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "JBDownloadManager"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = CONFIG_DIR / "settings.json"


def load_config():
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"download_dir": str(Path.home() / "Downloads" / "JB Downloads"), "parallel": 3}


class DownloadJob:
    def __init__(self, url, quality, kind, folder, on_update, on_done):
        self.url, self.quality, self.kind, self.folder = url, quality, kind, folder
        self.on_update, self.on_done = on_update, on_done
        self.cancel = threading.Event()
        self.status = "Queued"
        self.percent = 0.0
        self.speed = "—"
        self.eta = "—"
        self.title = url
        self.thread = None

    def start(self):
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        if yt_dlp is None:
            self.status = "Error: yt-dlp is not installed"
            self.on_done(self)
            return
        Path(self.folder).mkdir(parents=True, exist_ok=True)
        self.status = "Downloading"
        def hook(d):
            if self.cancel.is_set():
                raise yt_dlp.utils.DownloadError("Paused by user")
            if d.get("status") == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                done = d.get("downloaded_bytes", 0)
                self.percent = (done / total * 100) if total else 0
                self.speed = d.get("_speed_str", "—").strip()
                self.eta = d.get("_eta_str", "—").strip()
                self.title = d.get("info_dict", {}).get("title", self.title)
                self.on_update(self)
            elif d.get("status") == "finished":
                self.percent = 100
                self.on_update(self)
        if self.kind == "mp3":
            fmt = "bestaudio/best"
            post = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": self.quality}]
        else:
            h = {"360p": 360, "480p": 480, "720p": 720, "1080p": 1080}.get(self.quality)
            fmt = f"bestvideo[height<={h}]+bestaudio/best[height<={h}]/best[height<={h}]" if h else "bestvideo+bestaudio/best"
            post = []
        ffmpeg_path = None
        if imageio_ffmpeg is not None:
            try:
                ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            except Exception:
                ffmpeg_path = None
        opts = {
            "format": fmt,
            "ffmpeg_location": ffmpeg_path,
            "outtmpl": str(Path(self.folder) / "%(title).180B [%(id)s].%(ext)s"),
            "noplaylist": True,
            "continuedl": True,
            "retries": 10,
            "fragment_retries": 10,
            "concurrent_fragment_downloads": 8,
            "socket_timeout": 30,
            "progress_hooks": [hook],
            "postprocessors": post,
            "windowsfilenames": True,
            "quiet": True,
            "no_warnings": True,
        }
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                if info:
                    self.title = info.get("title", self.title)
            self.status = "Completed"
            self.percent = 100
        except Exception as e:
            self.status = "Paused" if self.cancel.is_set() else f"Error: {str(e)[:110]}"
        self.on_done(self)


class ApiHandler(BaseHTTPRequestHandler):
    app = None
    def log_message(self, *_):
        pass
    def _headers(self, status=200):
        self.send_response(status)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Type", "application/json")
        self.end_headers()
    def do_OPTIONS(self):
        self._headers(204)
    def do_POST(self):
        if self.path != "/download":
            self._headers(404); self.wfile.write(b'{"ok":false}'); return
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            url = data.get("url", "")
            if not url.startswith(("http://", "https://")):
                raise ValueError("Invalid URL")
            self.app.add_download(url, data.get("quality", "Best"), data.get("kind", "video"))
            self._headers(); self.wfile.write(b'{"ok":true,"message":"Added to download queue"}')
        except Exception as e:
            self._headers(400); self.wfile.write(json.dumps({"ok":False,"error":str(e)}).encode())


class App:
    def __init__(self, root):
        self.root = root
        self.config = load_config()
        self.jobs = []
        self.events = queue.Queue()
        self.root.title(APP_NAME)
        self.root.geometry("1050x680")
        self.root.minsize(850, 560)
        self.root.configure(bg="#101827")
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview", background="#182438", foreground="#e8eef8", fieldbackground="#182438", rowheight=31)
        self.style.configure("Treeview.Heading", background="#24344d", foreground="white", font=("Segoe UI", 9, "bold"))
        self.style.configure("TCombobox", padding=5)
        self.build_ui()
        self.start_api()
        self.root.after(150, self.process_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def build_ui(self):
        top = tk.Frame(self.root, bg="#101827", padx=22, pady=16); top.pack(fill="x")
        tk.Label(top, text="JB DOWNLOAD MANAGER", bg="#101827", fg="white", font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Label(top, text="FAST  •  STABLE  •  SIMPLE", bg="#101827", fg="#55b8ff", font=("Segoe UI", 9, "bold")).pack(side="right", pady=9)
        panel = tk.Frame(self.root, bg="#1b2a40", padx=15, pady=13); panel.pack(fill="x", padx=20)
        tk.Label(panel, text="Video or media URL", bg="#1b2a40", fg="#dce7f5", font=("Segoe UI", 10, "bold")).grid(row=0,column=0,sticky="w")
        self.url_var = tk.StringVar()
        ent = tk.Entry(panel, textvariable=self.url_var, bg="#0e1929", fg="white", insertbackground="white", relief="flat", font=("Segoe UI", 10))
        ent.grid(row=1,column=0,columnspan=5,sticky="ew",ipady=9,pady=(5,10)); panel.grid_columnconfigure(0,weight=1)
        tk.Label(panel,text="Format",bg="#1b2a40",fg="#cbd5e1").grid(row=2,column=0,sticky="w")
        self.kind = tk.StringVar(value="Video")
        ttk.Combobox(panel,textvariable=self.kind,values=["Video","MP3 Audio"],state="readonly",width=14).grid(row=3,column=0,sticky="w",pady=5)
        tk.Label(panel,text="Quality",bg="#1b2a40",fg="#cbd5e1").grid(row=2,column=1,sticky="w",padx=10)
        self.quality = tk.StringVar(value="1080p")
        self.quality_box = ttk.Combobox(panel,textvariable=self.quality,values=["360p","480p","720p","1080p","Best Available"],state="readonly",width=16)
        self.quality_box.grid(row=3,column=1,sticky="w",padx=10,pady=5)
        self.kind.trace_add("write",self.update_quality_options)
        tk.Button(panel,text="ADD DOWNLOAD",command=self.add_from_ui,bg="#0879d1",fg="white",activebackground="#0b8de9",relief="flat",font=("Segoe UI",9,"bold"),padx=17,pady=8).grid(row=3,column=2,padx=12)
        tk.Button(panel,text="Choose Folder",command=self.choose_folder,bg="#33465f",fg="white",relief="flat",padx=12,pady=8).grid(row=3,column=3,padx=5)
        self.folder_label=tk.Label(panel,text=self.config["download_dir"],bg="#1b2a40",fg="#9fb2ca",font=("Segoe UI",8))
        self.folder_label.grid(row=4,column=0,columnspan=5,sticky="w",pady=(8,0))
        body=tk.Frame(self.root,bg="#101827",padx=20,pady=18); body.pack(fill="both",expand=True)
        tk.Label(body,text="DOWNLOAD QUEUE",bg="#101827",fg="white",font=("Segoe UI",11,"bold")).pack(anchor="w",pady=(0,9))
        cols=("name","quality","progress","speed","eta","status")
        self.tree=ttk.Treeview(body,columns=cols,show="headings")
        for c,t,w in [("name","File / Video",390),("quality","Quality",100),("progress","Progress",110),("speed","Speed",110),("eta","ETA",75),("status","Status",150)]:
            self.tree.heading(c,text=t); self.tree.column(c,width=w,anchor="w" if c=="name" else "center")
        self.tree.pack(fill="both",expand=True)
        actions=tk.Frame(body,bg="#101827"); actions.pack(fill="x",pady=12)
        for label,cmd in [("Pause / Stop",self.pause_selected),("Resume",self.resume_selected),("Remove",self.remove_selected),("Open Folder",self.open_folder)]:
            tk.Button(actions,text=label,command=cmd,bg="#263950",fg="white",relief="flat",padx=13,pady=7).pack(side="left",padx=(0,8))
        self.status=tk.Label(self.root,text="Ready  |  Browser integration: Chrome, Edge, Firefox and Tor (install extension)",bg="#0b1320",fg="#9fb2ca",anchor="w",padx=20,pady=8,font=("Segoe UI",8)); self.status.pack(fill="x",side="bottom")

    def update_quality_options(self,*_):
        if self.kind.get()=="MP3 Audio":
            self.quality_box.configure(values=["128 Kbps","192 Kbps","256 Kbps","320 Kbps"]); self.quality.set("320 Kbps")
        else:
            self.quality_box.configure(values=["360p","480p","720p","1080p","Best Available"]); self.quality.set("1080p")

    def choose_folder(self):
        d=filedialog.askdirectory(initialdir=self.config["download_dir"])
        if d:
            self.config["download_dir"]=d; CONFIG_FILE.write_text(json.dumps(self.config,indent=2),encoding="utf-8"); self.folder_label.config(text=d)

    def add_from_ui(self):
        self.add_download(self.url_var.get().strip(),self.quality.get(),"mp3" if self.kind.get()=="MP3 Audio" else "video")
        self.url_var.set("")

    def add_download(self,url,quality,kind):
        if not url.startswith(("http://","https://")):
            self.root.after(0,lambda:messagebox.showerror("Invalid URL","Enter a valid http or https URL.")); return
        if kind=="mp3": quality=quality.split()[0]
        job=DownloadJob(url,quality,kind,self.config["download_dir"],lambda j:self.events.put(("update",j)),lambda j:self.events.put(("done",j)))
        self.jobs.append(job)
        self.root.after(0,lambda:self.insert_job(job))
        job.start()

    def insert_job(self,j):
        j.iid=str(id(j)); self.tree.insert("","end",iid=j.iid,values=(j.title,j.quality,"0%",j.speed,j.eta,j.status))

    def process_events(self):
        try:
            while True:
                typ,j=self.events.get_nowait()
                if self.tree.exists(str(id(j))):
                    self.tree.item(str(id(j)),values=(j.title,j.quality,f"{j.percent:.1f}%",j.speed,j.eta,j.status))
                self.status.config(text=f"{j.status}  |  {j.title[:100]}")
        except queue.Empty: pass
        self.root.after(150,self.process_events)

    def selected_job(self):
        sel=self.tree.selection()
        if not sel:return None
        return next((j for j in self.jobs if str(id(j))==sel[0]),None)

    def pause_selected(self):
        j=self.selected_job()
        if j and j.status=="Downloading": j.cancel.set(); j.status="Pausing…"
    def resume_selected(self):
        j=self.selected_job()
        if j and j.status.startswith("Paused"):
            new=DownloadJob(j.url,j.quality,j.kind,j.folder,lambda x:self.events.put(("update",x)),lambda x:self.events.put(("done",x)))
            self.jobs.append(new); self.insert_job(new); new.start()
    def remove_selected(self):
        j=self.selected_job()
        if j:
            if j.status=="Downloading": j.cancel.set()
            self.tree.delete(str(id(j)))
    def open_folder(self):
        p=self.config["download_dir"]
        if sys.platform=="win32": os.startfile(p)
        elif sys.platform=="darwin": os.system(f'open "{p}"')
        else: os.system(f'xdg-open "{p}"')

    def start_api(self):
        ApiHandler.app=self
        self.server=ThreadingHTTPServer(("127.0.0.1",8765),ApiHandler)
        threading.Thread(target=self.server.serve_forever,daemon=True).start()

    def close(self):
        try:self.server.shutdown()
        except Exception:pass
        self.root.destroy()


if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
