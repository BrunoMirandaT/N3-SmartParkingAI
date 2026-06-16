import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
from tkinter import messagebox

from core.agent import (
    ParkingAgent,
    CELL_EMPTY, CELL_FREE, CELL_OCCUPIED,
    CELL_BLOCKED, CELL_ENTRY, CELL_PATH, CELL_VEHICLE,
)
from core.parking_map import ParkingMap


#  Paleta de cores
COLORS = {
    CELL_EMPTY:    "#1e2a38",   # corredor
    CELL_FREE:     "#2d6a4f",   # vaga livre — verde
    CELL_OCCUPIED: "#c0392b",   # vaga ocupada — vermelho
    CELL_BLOCKED:  "#0d1117",   # parede
    CELL_ENTRY:    "#f39c12",   # entrada — laranja
    CELL_PATH:     "#3498db",   # caminho — azul claro
    CELL_VEHICLE:  "#f1c40f",   # veículo — amarelo
    "target":      "#9b59b6",   # destino — roxo
}

CELL_SIZE   = 52   # px por célula
ANIM_DELAY  = 180  # ms entre passos da animação



#  Janela principal
class SmartParkingApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("SmartParking AI — v0.1")
        self.geometry("1100x850")
        self.resizable(False, False)

        self.parking_map = ParkingMap()
        self.agent: ParkingAgent | None = None
        self._display_grid: list[list[str]] = []
        self._animating = False
        self._entry_move_mode = False
        self._last_path = []
        self._original_entry = self.parking_map.entry

        self._build_ui()
        self._init_display()

    # UI
    def _build_ui(self):
        # Cabeçalho 
        header = ctk.CTkFrame(self, fg_color="#0d1b2a", corner_radius=0)
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="🅿  SmartParking AI",
            font=ctk.CTkFont("Segoe UI", 22, "bold"),
            text_color="#f1c40f",
        ).pack(side="left", padx=20, pady=12)

        ctk.CTkLabel(
            header,
            text="v0.1 — A* Pathfinding · Distância Manhattan",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color="#7f8c8d",
        ).pack(side="right", padx=20)

        # Corpo
        body = ctk.CTkFrame(self, fg_color="#121c27")
        body.pack(fill="both", expand=True)

        # Canvas do grid
        rows = self.parking_map.rows
        cols = self.parking_map.cols
        canvas_w = cols * CELL_SIZE
        canvas_h = rows * CELL_SIZE

        self.canvas = ctk.CTkCanvas(
            body,
            width=canvas_w,
            height=canvas_h,
            bg="#0d1117",
            highlightthickness=0,
        )
        self.canvas.pack(side="left", padx=(16, 8), pady=16)
        self.canvas.bind("<Button-1>", self._on_left_click)
        self.canvas.bind("<Button-3>", self._on_right_click)

        # Painel lateral
        side = ctk.CTkFrame(body, fg_color="#1a2536", corner_radius=12, width=220)
        side.pack(side="right", padx=(8, 16), pady=16, fill="y")
        side.pack_propagate(False)

        self._build_side_panel(side)

    def _build_side_panel(self, parent):
        pad = {"padx": 14, "pady": 6}

        # Status 
        ctk.CTkLabel(
            parent,
            text="STATUS DO SISTEMA",
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color="#7f8c8d",
        ).pack(padx=14, anchor="w", pady=(18, 4))

        self.lbl_status = ctk.CTkLabel(
            parent,
            text="Aguardando...",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color="#3498db",
            wraplength=190,
            justify="left",
        )
        self.lbl_status.pack(**pad, anchor="w")

        # Estatísticas
        sep1 = ctk.CTkFrame(parent, height=1, fg_color="#2c3e50")
        sep1.pack(fill="x", padx=14, pady=10)

        ctk.CTkLabel(
            parent,
            text="VAGAS",
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color="#7f8c8d",
        ).pack(**pad, anchor="w")

        stats_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stats_frame.pack(**pad, anchor="w", fill="x")

        self.lbl_free = self._stat_label(stats_frame, "Livres", "0", "#2d6a4f")
        self.lbl_occ  = self._stat_label(stats_frame, "Ocupadas", "0", "#c0392b")
        self.lbl_path = self._stat_label(stats_frame, "Passos", "—", "#3498db")
        self.lbl_dist = self._stat_label(stats_frame, "Distância", "—", "#9b59b6")

        # Legenda
        sep2 = ctk.CTkFrame(parent, height=1, fg_color="#2c3e50")
        sep2.pack(fill="x", padx=14, pady=10)

        ctk.CTkLabel(
            parent,
            text="LEGENDA",
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color="#7f8c8d",
        ).pack(**pad, anchor="w")

        legend_items = [
            (COLORS[CELL_FREE],     "Vaga livre"),
            (COLORS[CELL_OCCUPIED], "Vaga ocupada"),
            (COLORS[CELL_PATH],     "Caminho A*"),
            (COLORS[CELL_VEHICLE],  "Veículo"),
            (COLORS["target"],      "Destino"),
            (COLORS[CELL_ENTRY],    "Entrada"),
            (COLORS[CELL_BLOCKED],  "Parede"),
        ]
        for color, label in legend_items:
            self._legend_row(parent, color, label)
        
        ctk.CTkLabel(
            parent,
            text="🖱Botão esquerdo: Livre/Ocupada\n🖱Botão direito: Corredor/Parede\n📍 Clique na entrada para mover",
            font=ctk.CTkFont("Segoe UI", 10),
            justify="left",
            text_color="#bdc3c7",
        ).pack(padx=14, pady=6, anchor="w")

        # Botões
        sep3 = ctk.CTkFrame(parent, height=1, fg_color="#2c3e50")
        sep3.pack(fill="x", padx=14, pady=10)

        self.btn_find = ctk.CTkButton(
            parent,
            text="▶  Encontrar Vaga",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            height=45,
            command=self._on_find,
        )
        self.btn_find.pack(padx=12, pady=(4, 6), fill="x")

        self.btn_reset = ctk.CTkButton(
            parent,
            text="↺  Reiniciar",
            font=ctk.CTkFont("Segoe UI", 12),
            fg_color="#374151",
            hover_color="#4b5563",
            height=38,
            command=self._on_reset,
        )
        self.btn_reset.pack(padx=14, pady=(0, 14), fill="x")

    def _stat_label(self, parent, title: str, value: str, color: str):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=2)
        ctk.CTkLabel(
            row,
            text=title + ":",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color="#95a5a6",
            width=70,
            anchor="w",
        ).pack(side="left")
        lbl = ctk.CTkLabel(
            row,
            text=value,
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color=color,
        )
        lbl.pack(side="left")
        return lbl

    def _legend_row(self, parent, color: str, label: str):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(padx=14, pady=2, anchor="w")
        dot = ctk.CTkFrame(row, width=14, height=14, fg_color=color, corner_radius=3)
        dot.pack(side="left")
        ctk.CTkLabel(
            row,
            text=label,
            font=ctk.CTkFont("Segoe UI", 11),
            text_color="#bdc3c7",
        ).pack(side="left", padx=(6, 0))

    # Inicialização do display
    def _init_display(self):
        self._display_grid = [row[:] for row in self.parking_map.grid]
        # Marca entrada no display
        er, ec = self.parking_map.entry
        self._display_grid[er][ec] = CELL_ENTRY
        self._draw_grid()
        self._update_stats()

    # Renderização do grid
    def _draw_grid(self):
        self.canvas.delete("all")
        rows = self.parking_map.rows
        cols = self.parking_map.cols

        for r in range(rows):
            for c in range(cols):
                cell = self._display_grid[r][c]
                x0 = c * CELL_SIZE
                y0 = r * CELL_SIZE
                x1 = x0 + CELL_SIZE
                y1 = y0 + CELL_SIZE

                bg = COLORS.get(cell, COLORS[CELL_EMPTY])
                self.canvas.create_rectangle(
                    x0, y0, x1, y1,
                    fill=bg,
                    outline="#0d1117",
                    width=2,
                )

                self._draw_cell_icon(cell, x0, y0, x1, y1)

    def _draw_cell_icon(self, cell: str, x0, y0, x1, y1):
        cx = (x0 + x1) // 2
        cy = (y0 + y1) // 2
        font_large = ("Segoe UI", 18)
        font_small = ("Segoe UI", 10, "bold")

        icons = {
            CELL_FREE:     ("P", "#a8d5b5", font_large),
            CELL_OCCUPIED: ("✖", "#e07070", font_large),
            CELL_ENTRY:    ("⬛", "#f39c12", font_large),
            CELL_VEHICLE:  ("🚗", "#f1c40f", ("Segoe UI", 20)),
            CELL_PATH:     ("·", "#5dade2", ("Segoe UI", 22, "bold")),
            "target":      ("★", "#d7bde2", ("Segoe UI", 20, "bold")),
        }
        if cell in icons:
            text, color, font = icons[cell]
            self.canvas.create_text(cx, cy, text=text, fill=color, font=font)

    # Atualiza estatísticas
    def _update_stats(self):
        free = self.parking_map.count_free()
        occ  = self.parking_map.count_occupied()
        self.lbl_free.configure(text=str(free))
        self.lbl_occ.configure(text=str(occ))

    # Lógica principal
    def _on_find(self):
        if self._animating:
            return
        
        self._last_path = []

        # Sincroniza o grid do mapa com o estado atual
        entry = self.parking_map.entry
        self.agent = ParkingAgent(self.parking_map.grid, entry)

        if not self.agent.plan():
            messagebox.showinfo(
                "SmartParking AI",
                "Nenhuma vaga disponível ou caminho não encontrado.",
            )
            self.lbl_status.configure(text="❌ Sem vagas!", text_color="#e74c3c")
            return

        path   = self.agent.path
        self._last_path = path[:]
        target = self.agent.target
        steps  = len(path) - 1

        self.lbl_path.configure(text=str(steps))
        self.lbl_dist.configure(text=f"{steps} células")
        self.lbl_status.configure(
            text=f"🔍 Vaga encontrada!\nDestino: {target}",
            text_color="#2ecc71",
        )
        self.btn_find.configure(state="disabled")

        # Prepara display com caminho destacado
        self._display_grid = [row[:] for row in self.parking_map.grid]
        er, ec = entry
        self._display_grid[er][ec] = CELL_ENTRY
        for pos in path[1:-1]:
            self._display_grid[pos[0]][pos[1]] = CELL_PATH
        if target:
            self._display_grid[target[0]][target[1]] = "target"
        self._draw_grid()

        # Inicia animação
        self._animating = True
        self._anim_step = 0
        self._anim_path = path
        self._anim_target = target
        self.after(ANIM_DELAY, self._animate)

    def _animate(self):
        # chegou ao destino
        if self._anim_step >= len(self._anim_path):

            self._animating = False
            self.btn_find.configure(state="normal")

            # marca a vaga como ocupada
            if self._anim_target:
                tr, tc = self._anim_target
                self.parking_map.set_cell(tr, tc, CELL_OCCUPIED)

            # recria o display
            self._display_grid = [row[:] for row in self.parking_map.grid]

            # mantém o caminho visível
            if hasattr(self, "_last_path"):
                for r, c in self._last_path[1:-1]:
                    if (r, c) != self.parking_map.entry:
                        self._display_grid[r][c] = CELL_PATH

            # redesenha entrada
            er, ec = self.parking_map.entry
            self._display_grid[er][ec] = CELL_ENTRY

            # redesenha vaga final
            if self._anim_target:
                tr, tc = self._anim_target
                self._display_grid[tr][tc] = CELL_OCCUPIED

            self._draw_grid()
            self._update_stats()

            self.lbl_status.configure(
                text=f"✅ Estacionado!\nVaga: {self._anim_target}",
                text_color="#2ecc71",
            )

            return

        # posição atual do veículo
        pos = self._anim_path[self._anim_step]

        # restaura posição anterior
        if self._anim_step > 0:

            pr, pc = self._anim_path[self._anim_step - 1]

            if (pr, pc) == self.parking_map.entry:
                self._display_grid[pr][pc] = CELL_ENTRY

            elif hasattr(self, "_last_path") and (pr, pc) in self._last_path:
                self._display_grid[pr][pc] = CELL_PATH

            else:
                self._display_grid[pr][pc] = self.parking_map.get_cell(pr, pc)

        # desenha veículo
        r, c = pos
        self._display_grid[r][c] = CELL_VEHICLE

        self._draw_grid()

        self._anim_step += 1

        self.after(ANIM_DELAY, self._animate)

    def _on_reset(self):
        if self._animating:
            return

        self.parking_map.reset()

        # restaura entrada original
        self.parking_map.entry = self._original_entry

        self._last_path = []

        self.agent = None
        self._animating = False

        self.lbl_status.configure(
            text="Aguardando...",
            text_color="#3498db"
        )

        self.lbl_path.configure(text="—")
        self.lbl_dist.configure(text="—")

        self.btn_find.configure(state="normal")

        self._init_display()
    
    def _on_left_click(self, event):
        if self._animating:
            return

        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE

        if not (
            0 <= row < self.parking_map.rows and
            0 <= col < self.parking_map.cols
        ):
            return

        # Se estiver em modo de mover entrada
        if self._entry_move_mode:
            self._move_entry(row, col)
            self._entry_move_mode = False

            self.lbl_status.configure(
                text=f"📍 Entrada movida para ({row}, {col})",
                text_color="#2ecc71"
            )
            return

        # Clicou na entrada → ativa modo mover entrada
        if (row, col) == self.parking_map.entry:
            self._entry_move_mode = True

            self.lbl_status.configure(
                text="📍 Clique em outro local para mover a entrada",
                text_color="#f39c12"
            )
            return

        cell = self.parking_map.get_cell(row, col)

        # Alterna vaga livre/ocupada
        if cell == CELL_OCCUPIED:
            self.parking_map.set_cell(row, col, CELL_FREE)
        else:
            self.parking_map.set_cell(row, col, CELL_OCCUPIED)

        self._display_grid = [r[:] for r in self.parking_map.grid]

        er, ec = self.parking_map.entry
        self._display_grid[er][ec] = CELL_ENTRY

        self._draw_grid()
        self._update_stats()
    
    def _on_right_click(self, event):
        if self._animating:
            return

        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE

        if not (
            0 <= row < self.parking_map.rows and
            0 <= col < self.parking_map.cols
        ):
            return

        # não permite transformar a entrada em parede
        if (row, col) == self.parking_map.entry:
            return

        cell = self.parking_map.get_cell(row, col)

        if cell == CELL_BLOCKED:
            self.parking_map.set_cell(row, col, CELL_EMPTY)
        else:
            self.parking_map.set_cell(row, col, CELL_BLOCKED)

        self._display_grid = [r[:] for r in self.parking_map.grid]

        er, ec = self.parking_map.entry
        self._display_grid[er][ec] = CELL_ENTRY

        self._draw_grid()
        self._update_stats()
    
    def _move_entry(self, row, col):
        old_r, old_c = self.parking_map.entry

        # restaura posição antiga para corredor
        self.parking_map.set_cell(old_r, old_c, CELL_EMPTY)

        # define nova entrada
        self.parking_map.entry = (row, col)

        # garante que a entrada não seja vaga ou parede
        self.parking_map.set_cell(row, col, CELL_EMPTY)

        self._display_grid = [r[:] for r in self.parking_map.grid]

        er, ec = self.parking_map.entry
        self._display_grid[er][ec] = CELL_ENTRY

        self._draw_grid()
        self._update_stats()