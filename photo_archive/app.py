import os
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageTk, ImageOps

from .database import PhotoDatabase
from .scanner import scan_folder

APP_NAME = "Photo Archive"
IMAGE_SIZE = (760, 480)

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class PhotoArchiveApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1180x780")
        self.minsize(900, 620)

        self.root_folder = None
        self.database = None
        self.current_photo = None
        self.preview_image = None
        self.search_rows = []

        self._build_ui()
        self._load_saved_folder()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(header, text="PHOTO ARCHIVE",
                     font=ctk.CTkFont(size=23, weight="bold")).grid(
                         row=0, column=0, padx=22, pady=16)
        self.folder_label = ctk.CTkLabel(header, text="Nenhuma pasta selecionada",
                                         text_color="gray")
        self.folder_label.grid(row=0, column=1, sticky="w", padx=12)
        ctk.CTkButton(header, text="Selecionar pasta de fotos",
                      command=self.choose_folder).grid(row=0, column=2, padx=18, pady=12)

        tabs = ctk.CTkTabview(self)
        tabs.grid(row=1, column=0, sticky="nsew", padx=16, pady=16)
        self.tab_classify = tabs.add("Classificar")
        self.tab_search = tabs.add("Pesquisar")

        self._build_classify_tab()
        self._build_search_tab()

        self.status = ctk.CTkLabel(self, text="Selecione a pasta que contém as fotografias.",
                                   anchor="w", text_color="gray")
        self.status.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 12))

    def _build_classify_tab(self):
        tab = self.tab_classify
        tab.grid_columnconfigure(0, weight=3)
        tab.grid_columnconfigure(1, weight=2)
        tab.grid_rowconfigure(0, weight=1)

        self.preview_panel = ctk.CTkFrame(tab)
        self.preview_panel.grid(row=0, column=0, sticky="nsew", padx=(8, 12), pady=8)
        self.preview_panel.grid_rowconfigure(1, weight=1)
        self.preview_panel.grid_columnconfigure(0, weight=1)

        self.image_title = ctk.CTkLabel(self.preview_panel, text="Nenhuma fotografia carregada",
                                        font=ctk.CTkFont(size=16, weight="bold"))
        self.image_title.grid(row=0, column=0, padx=12, pady=12)
        self.image_view = ctk.CTkLabel(self.preview_panel, text="Selecione uma pasta e clique em\n“Próxima não classificada”.")
        self.image_view.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)

        self.photo_info = ctk.CTkLabel(self.preview_panel, text="", text_color="gray")
        self.photo_info.grid(row=2, column=0, padx=12, pady=(0, 12))

        form = ctk.CTkFrame(tab)
        form.grid(row=0, column=1, sticky="nsew", padx=(0, 8), pady=8)
        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(form, text="Classificação",
                     font=ctk.CTkFont(size=20, weight="bold")).grid(
                         row=0, column=0, sticky="w", padx=18, pady=(18, 12))

        ctk.CTkLabel(form, text="Data da fotografia (opcional)").grid(
            row=1, column=0, sticky="w", padx=18, pady=(8, 2))
        self.date_entry = ctk.CTkEntry(form, placeholder_text="AAAA-MM-DD")
        self.date_entry.grid(row=2, column=0, sticky="ew", padx=18)

        ctk.CTkLabel(form, text="Coloração").grid(
            row=3, column=0, sticky="w", padx=18, pady=(14, 2))
        self.color_var = tk.StringVar(value="Colorida")
        self.color_menu = ctk.CTkOptionMenu(
            form, variable=self.color_var,
            values=["Colorida", "Preto e branco", "Tonalizada", "Não identificada"])
        self.color_menu.grid(row=4, column=0, sticky="ew", padx=18)

        ctk.CTkLabel(form, text="Tipo").grid(
            row=5, column=0, sticky="w", padx=18, pady=(14, 2))
        self.type_var = tk.StringVar(value="Retrato")
        self.type_menu = ctk.CTkOptionMenu(
            form, variable=self.type_var,
            values=["Retrato", "Paisagem", "Evento", "Arquitetura",
                    "Produto", "Natureza", "Outro"])
        self.type_menu.grid(row=6, column=0, sticky="ew", padx=18)

        self.portfolio_var = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(form, text="Faz parte do portfólio",
                        variable=self.portfolio_var).grid(
                            row=7, column=0, sticky="w", padx=18, pady=(18, 4))
        self.blurry_var = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(form, text="Está desfocada",
                        variable=self.blurry_var).grid(
                            row=8, column=0, sticky="w", padx=18, pady=4)

        ctk.CTkLabel(form, text="Observações").grid(
            row=9, column=0, sticky="w", padx=18, pady=(14, 2))
        self.notes_entry = ctk.CTkTextbox(form, height=85)
        self.notes_entry.grid(row=10, column=0, sticky="ew", padx=18)

        ctk.CTkButton(form, text="Salvar classificação",
                      command=self.save_classification).grid(
                          row=11, column=0, sticky="ew", padx=18, pady=(18, 8))
        ctk.CTkButton(form, text="Próxima não classificada",
                      command=self.load_next_unclassified,
                      fg_color="transparent", border_width=1).grid(
                          row=12, column=0, sticky="ew", padx=18, pady=(0, 18))

    def _build_search_tab(self):
        tab = self.tab_search
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)

        filters = ctk.CTkFrame(tab)
        filters.grid(row=0, column=0, sticky="ew", padx=8, pady=8)
        filters.grid_columnconfigure(4, weight=1)

        self.search_color = tk.StringVar(value="Todos")
        self.search_type = tk.StringVar(value="Todos")
        self.search_portfolio = tk.StringVar(value="Todos")
        self.search_text = tk.StringVar()

        ctk.CTkLabel(filters, text="Coloração").grid(row=0, column=0, padx=8, pady=(10, 2))
        ctk.CTkOptionMenu(filters, variable=self.search_color,
                          values=["Todos", "Colorida", "Preto e branco",
                                  "Tonalizada", "Não identificada"]).grid(
                                      row=1, column=0, padx=8, pady=(0, 10))
        ctk.CTkLabel(filters, text="Tipo").grid(row=0, column=1, padx=8, pady=(10, 2))
        ctk.CTkOptionMenu(filters, variable=self.search_type,
                          values=["Todos", "Retrato", "Paisagem", "Evento",
                                  "Arquitetura", "Produto", "Natureza", "Outro"]).grid(
                                      row=1, column=1, padx=8, pady=(0, 10))
        ctk.CTkLabel(filters, text="Portfólio").grid(row=0, column=2, padx=8, pady=(10, 2))
        ctk.CTkOptionMenu(filters, variable=self.search_portfolio,
                          values=["Todos", "Sim", "Não"]).grid(
                              row=1, column=2, padx=8, pady=(0, 10))
        ctk.CTkEntry(filters, textvariable=self.search_text,
                     placeholder_text="Nome, pasta ou observação").grid(
                         row=1, column=4, sticky="ew", padx=8, pady=(0, 10))
        ctk.CTkButton(filters, text="Buscar", command=self.run_search).grid(
            row=1, column=5, padx=8, pady=(0, 10))

        self.results_label = ctk.CTkLabel(tab, text="Faça uma pesquisa para visualizar os resultados.",
                                          anchor="w")
        self.results_label.grid(row=1, column=0, sticky="ew", padx=12, pady=4)

        self.results = ctk.CTkScrollableFrame(tab)
        self.results.grid(row=2, column=0, sticky="nsew", padx=8, pady=8)
        self.results.grid_columnconfigure(0, weight=1)

    def _app_directory(self):
        # In a PyInstaller build, keep data next to the executable.
        if getattr(__import__("sys"), "frozen", False):
            return Path(__import__("sys").executable).resolve().parent
        return Path(__file__).resolve().parent.parent

    def _load_saved_folder(self):
        config = self._app_directory() / "settings.txt"
        if config.exists():
            saved = config.read_text(encoding="utf-8").strip()
            if saved and Path(saved).is_dir():
                self._set_root_folder(Path(saved))

    def choose_folder(self):
        selected = filedialog.askdirectory(title="Selecione a pasta principal das fotografias")
        if selected:
            self._set_root_folder(Path(selected))

    def _set_root_folder(self, folder: Path):
        self.root_folder = folder.resolve()
        app_dir = self._app_directory()
        self.database = PhotoDatabase(app_dir / "database.db")
        (app_dir / "settings.txt").write_text(str(self.root_folder), encoding="utf-8")
        self.folder_label.configure(text=str(self.root_folder))
        self.status.configure(text="Pasta selecionada. Clique em “Indexar fotografias” para começar.")
        if hasattr(self, "scan_button"):
            self.scan_button.destroy()
        self.scan_button = ctk.CTkButton(
            self.tab_classify, text="Indexar / atualizar biblioteca",
            command=self.index_photos)
        self.scan_button.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 8))

    def _ensure_ready(self):
        if not self.root_folder or not self.database:
            messagebox.showwarning("Pasta não selecionada",
                                   "Selecione primeiro a pasta do HD que contém as fotografias.")
            return False
        if not self.root_folder.exists():
            messagebox.showerror("HD não encontrado",
                                 "A pasta configurada não está disponível. Conecte o HD e selecione a pasta novamente.")
            return False
        return True

    def index_photos(self):
        if not self._ensure_ready():
            return
        self.status.configure(text="Indexando fotografias... aguarde.")
        self.update_idletasks()
        count = scan_folder(self.root_folder, self.database)
        self.status.configure(
            text=f"Indexação concluída: {count} imagens verificadas. "
                 f"{self.database.count_unclassified()} ainda não classificadas.")
        messagebox.showinfo("Indexação concluída",
                            f"{count} imagens foram verificadas e cadastradas/atualizadas.")

    def _absolute_path(self, relative_path):
        return self.root_folder / Path(relative_path)

    def load_next_unclassified(self):
        if not self._ensure_ready():
            return
        row = self.database.next_unclassified()
        if row is None:
            messagebox.showinfo("Tudo classificado",
                                "Não há fotografias pendentes de classificação.")
            return
        self.show_photo(row)

    def show_photo(self, row):
        path = self._absolute_path(row["relative_path"])
        if not path.exists():
            messagebox.showerror("Arquivo não encontrado",
                                 f"Não foi possível localizar:\n{path}")
            return
        self.current_photo = row
        self.image_title.configure(text=row["filename"])
        try:
            with Image.open(path) as img:
                preview = ImageOps.exif_transpose(img).convert("RGB")
                preview.thumbnail(IMAGE_SIZE)
                self.preview_image = ImageTk.PhotoImage(preview)
                self.image_view.configure(image=self.preview_image, text="")
        except Exception as exc:
            self.image_view.configure(image=None, text=f"Não foi possível abrir a imagem:\n{exc}")
        self.photo_info.configure(text=f"{row['relative_path']}  |  {row['file_size'] or 0:,} bytes")

        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, row["photo_date"] or "")
        self.color_var.set(row["color_mode"] or "Colorida")
        self.type_var.set(row["photo_type"] or "Retrato")
        self.portfolio_var.set(bool(row["portfolio"]))
        self.blurry_var.set(bool(row["blurry"]))
        self.notes_entry.delete("1.0", "end")
        self.notes_entry.insert("1.0", row["notes"] or "")

    def save_classification(self):
        if not self._ensure_ready():
            return
        if not self.current_photo:
            messagebox.showinfo("Nenhuma fotografia", "Carregue uma fotografia primeiro.")
            return
        date_value = self.date_entry.get().strip()
        if date_value and len(date_value) != 10:
            messagebox.showwarning("Data inválida", "Use o formato AAAA-MM-DD.")
            return
        notes = self.notes_entry.get("1.0", "end").strip()
        self.database.update_photo(
            self.current_photo["id"], date_value,
            self.color_var.get(), self.type_var.get(),
            self.portfolio_var.get(), self.blurry_var.get(), notes
        )
        self.status.configure(text=f"Classificação salva: {self.current_photo['filename']}")
        self.load_next_unclassified()

    def run_search(self):
        if not self._ensure_ready():
            return
        portfolio = None
        if self.search_portfolio.get() == "Sim":
            portfolio = True
        elif self.search_portfolio.get() == "Não":
            portfolio = False

        rows = self.database.search(
            color_mode=self.search_color.get(),
            photo_type=self.search_type.get(),
            portfolio=portfolio,
            text=self.search_text.get()
        )
        self.search_rows = rows
        for widget in self.results.winfo_children():
            widget.destroy()

        self.results_label.configure(
            text=f"{len(rows)} resultado(s) encontrado(s). Exibindo no máximo 500 por pesquisa.")
        if not rows:
            ctk.CTkLabel(self.results, text="Nenhuma fotografia encontrada.").grid(
                row=0, column=0, padx=12, pady=12)
            return

        for index, row in enumerate(rows):
            item = ctk.CTkFrame(self.results)
            item.grid(row=index, column=0, sticky="ew", padx=5, pady=4)
            item.grid_columnconfigure(1, weight=1)

            path = self._absolute_path(row["relative_path"])
            thumb_label = ctk.CTkLabel(item, text="Prévia indisponível", width=150, height=105)
            thumb_label.grid(row=0, column=0, rowspan=2, padx=8, pady=8)
            try:
                with Image.open(path) as img:
                    preview = ImageOps.exif_transpose(img).convert("RGB")
                    preview.thumbnail((150, 105))
                    photo = ImageTk.PhotoImage(preview)
                    thumb_label.configure(image=photo, text="")
                    thumb_label.image = photo
            except Exception:
                pass

            details = (
                f"{row['filename']}\n"
                f"{row['relative_path']}\n"
                f"Coloração: {row['color_mode'] or 'Não classificada'} | "
                f"Tipo: {row['photo_type'] or 'Não classificado'} | "
                f"Portfólio: {'Sim' if row['portfolio'] else 'Não'}"
            )
            ctk.CTkLabel(item, text=details, justify="left", anchor="w").grid(
                row=0, column=1, sticky="ew", padx=8, pady=8)
            ctk.CTkButton(item, text="Abrir foto",
                          command=lambda p=path: self.open_image(p)).grid(
                              row=0, column=2, padx=10, pady=10)

    @staticmethod
    def open_image(path: Path):
        if not path.exists():
            messagebox.showerror("Arquivo não encontrado", str(path))
            return
        try:
            os.startfile(str(path))
        except AttributeError:
            import subprocess, sys
            if sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])


def main():
    app = PhotoArchiveApp()
    app.mainloop()


if __name__ == "__main__":
    main()
