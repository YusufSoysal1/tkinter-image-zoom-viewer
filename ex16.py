import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk


class Ex16Frame(tk.Frame):
    """
    Fare tekerleği ile imleç etrafında zoom yapma özelliği.
    """

    def __init__(self, master=None, *, viewport=(900, 600)):
        super().__init__(master)

        # ----- durum (state) -----
        self.base_im = None        # orijinal PIL görüntüsü
        self.view_w, self.view_h = viewport
        self.scale = 1.0
        self.min_scale = 0.1
        self.max_scale = 16.0
        self.offset = [0.0, 0.0]   # görüntünün ekrandaki sol üst koordinatı
        self.tk_view = None
        self.img_id = None

        # ----- arayüz -----
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        bar = tk.Frame(self, padx=8, pady=6)
        bar.grid(row=0, column=0, sticky="ew")

        tk.Button(bar, text="Resim Aç…", command=self.open_image).pack(side="left")
        tk.Button(bar, text="Görünümü Sıfırla", command=self.reset_view).pack(side="left", padx=(6, 0))
        tk.Label(bar, text="Fare tekerleği ile yakınlaştır / uzaklaştır", fg="#555").pack(side="right")

        self.canvas = tk.Canvas(self, bg="#111", highlightthickness=0,
                                 width=self.view_w, height=self.view_h)
        self.canvas.grid(row=1, column=0, sticky="n", padx=8, pady=(0, 8))

        # Fare tekerleği olayları
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind("<Button-4>", self.on_wheel_linux)
        self.canvas.bind("<Button-5>", self.on_wheel_linux)

    # -------------------- resim yükleme --------------------
    def open_image(self):
        path = filedialog.askopenfilename(
            title="Bir resim seç",
            filetypes=[("Resim dosyaları", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.tif;*.tiff")],
        )
        if not path:
            return
        im = Image.open(path).convert("RGB")
        self.base_im = im
        self.reset_view()

    def reset_view(self):
        if not self.base_im:
            self.canvas.delete("all")
            self.img_id = None
            return
        self.scale = 1.0
        w, h = self.base_im.size
        self.offset = [(self.view_w - w) / 2.0, (self.view_h - h) / 2.0]
        self.render()

    # -------------------- zoom işlemleri --------------------
    def on_mousewheel(self, e):  # Windows/macOS
        if not self.base_im:
            return
        factor = 1.2 if e.delta > 0 else 1 / 1.2
        self.zoom_at(e.x, e.y, factor)

    def on_wheel_linux(self, e):  # Linux desteği
        if not self.base_im:
            return
        factor = 1.2 if e.num == 4 else 1 / 1.2
        self.zoom_at(e.x, e.y, factor)

    def zoom_at(self, cx, cy, factor):
        old_scale = self.scale
        new_scale = max(self.min_scale, min(self.max_scale, old_scale * factor))
        if abs(new_scale - old_scale) < 1e-6:
            return

        # imlecin altındaki nokta sabit kalsın
        u = (cx - self.offset[0]) / old_scale
        v = (cy - self.offset[1]) / old_scale
        self.scale = new_scale
        self.offset[0] = cx - u * self.scale
        self.offset[1] = cy - v * self.scale
        self.render()

    # -------------------- görüntüleme --------------------
    def render(self):
        if not self.base_im:
            return

        vw, vh = self.view_w, self.view_h
        w, h = self.base_im.size

        # Görüntünün ekranda görünen kısmını hesapla
        u0 = (-self.offset[0]) / self.scale
        v0 = (-self.offset[1]) / self.scale
        u1 = (vw - self.offset[0]) / self.scale
        v1 = (vh - self.offset[1]) / self.scale

        left = max(0, int(u0))
        top = max(0, int(v0))
        right = min(w, int(u1))
        bottom = min(h, int(v1))

        # Koyu arka plan oluştur
        view = Image.new("RGB", (vw, vh), (17, 17, 17))

        if right > left and bottom > top:
            crop = self.base_im.crop((left, top, right, bottom))
            scaled_w = max(1, int((right - left) * self.scale))
            scaled_h = max(1, int((bottom - top) * self.scale))
            resized = crop.resize((scaled_w, scaled_h), Image.LANCZOS)

            dx = int(self.offset[0] + left * self.scale)
            dy = int(self.offset[1] + top * self.scale)
            view.paste(resized, (dx, dy))

        self.tk_view = ImageTk.PhotoImage(view)
        if self.img_id is None:
            self.img_id = self.canvas.create_image(0, 0, image=self.tk_view, anchor="nw")
        else:
            self.canvas.itemconfig(self.img_id, image=self.tk_view)
        self.canvas.image = self.tk_view


# -------------------- UYGULAMA BAŞLAT --------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Görsel Zoom Uygulaması")
    app = Ex16Frame(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
