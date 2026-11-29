"""Simulador interactivo de la razón reservas/depósitos de un banco."""

from __future__ import annotations

import math
import tkinter as tk
from tkinter import messagebox, ttk


MAX_RATIO_PERCENT = 1000.0
DEFAULT_GAIN = 0.35
HISTORY_LENGTH = 120
UPDATE_INTERVAL_MS = 600


class BankRatioSimulation:
    """Modelo discreto de primer orden con realimentación unitaria."""

    def __init__(
        self,
        reference: float,
        response: float,
        error_band: float,
    ) -> None:
        self.reference = reference
        self.response = response
        self.gain = DEFAULT_GAIN
        self.error_band = error_band
        self.day = 0
        self.history: list[tuple[int, float, float]] = [
            (self.day, self.response, self.reference)
        ]
        self.perturbations: list[tuple[int, float, str, float]] = []
        self.last_error = self.reference - self.response
        self.last_action = 0.0

    def apply_perturbation(self, delta: float, description: str) -> float:
        if not math.isfinite(delta) or abs(delta) > MAX_RATIO_PERCENT:
            raise ValueError(
                "La perturbación debe estar entre -1000 y 1000 puntos porcentuales."
            )

        previous_response = self.response
        self.response = max(0.0, self.response + delta)
        applied_delta = self.response - previous_response
        self.last_error = self.reference - self.response
        self.history.append((self.day, self.response, self.reference))
        self.perturbations.append(
            (self.day, self.response, description, applied_delta)
        )
        self._trim_history()
        return applied_delta

    def set_reference(self, reference: float) -> None:
        self.reference = reference
        self.last_error = self.reference - self.response
        day, response, _ = self.history[-1]
        self.history.append((day, response, reference))
        self._trim_history()

    def step(self) -> None:
        error = self.reference - self.response
        self.last_error = error
        self.last_action = 0.0 if abs(error) <= self.error_band else self.gain * error
        next_response = max(0.0, self.response + self.last_action)
        if not math.isfinite(next_response):
            raise OverflowError("La respuesta salió del rango numérico.")

        self.response = next_response
        self.day += 1
        self.last_error = self.reference - self.response
        self.history.append((self.day, self.response, self.reference))
        self._trim_history()

    def _trim_history(self) -> None:
        if len(self.history) > HISTORY_LENGTH:
            self.history = self.history[-HISTORY_LENGTH:]
        first_day = self.history[0][0]
        self.perturbations = [
            event for event in self.perturbations if event[0] >= first_day
        ]


class RatioChart(tk.Canvas):
    """Gráfico cartesiano en tiempo real, dibujado con Tkinter."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, background="white", highlightthickness=1,
                         highlightbackground="#d1d5db")
        self.bind("<Configure>", lambda _event: self.redraw())
        self.simulation: BankRatioSimulation | None = None

    def set_simulation(self, simulation: BankRatioSimulation) -> None:
        self.simulation = simulation
        self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        simulation = self.simulation
        if simulation is None or not simulation.history:
            return

        width = max(self.winfo_width(), 520)
        height = max(self.winfo_height(), 300)
        left, right, top, bottom = 78, width - 28, 28, height - 58
        plot_width, plot_height = right - left, bottom - top
        points = simulation.history

        low = min(
            0.0,
            min(ref - simulation.error_band for _, _, ref in points),
        )
        high = max(
            max(response for _, response, _ in points),
            max(ref + simulation.error_band for _, _, ref in points),
        )
        high = max(high * 1.12, 1.0)
        day_start, day_end = points[0][0], points[-1][0]
        if day_end == day_start:
            day_end += 1

        def x_at(day: int) -> float:
            return left + (day - day_start) / (day_end - day_start) * plot_width

        def y_at(value: float) -> float:
            return bottom - (value - low) / (high - low) * plot_height

        for index in range(6):
            value = low + (high - low) * index / 5
            y = y_at(value)
            self.create_line(left, y, right, y, fill="#e5e7eb")
            self.create_text(
                left - 10, y, text=f"{value:.2f}%", anchor="e",
                fill="#4b5563", font=("Segoe UI", 9),
            )

        day_ticks = min(5, max(1, day_end - day_start))
        for index in range(day_ticks + 1):
            day = round(day_start + (day_end - day_start) * index / day_ticks)
            x = x_at(day)
            self.create_line(x, top, x, bottom, fill="#f1f5f9")
            self.create_text(
                x, bottom + 19, text=str(day), fill="#4b5563",
                font=("Segoe UI", 9),
            )

        band_upper = [(x_at(day), y_at(ref + simulation.error_band))
                      for day, _, ref in points]
        band_lower = [(x_at(day), y_at(max(0.0, ref - simulation.error_band)))
                      for day, _, ref in points]
        if len(points) > 1:
            polygon = band_upper + list(reversed(band_lower))
            self.create_polygon(
                [coordinate for point in polygon for coordinate in point],
                fill="#dbeafe", outline="", stipple="gray25",
            )
        else:
            x = x_at(points[0][0])
            self.create_rectangle(
                x, band_upper[0][1], right, band_lower[0][1],
                fill="#dbeafe", outline="", stipple="gray25",
            )

        response_points = [
            (x_at(day), y_at(response)) for day, response, _ in points
        ]
        reference_points = [
            (x_at(day), y_at(reference)) for day, _, reference in points
        ]
        if len(points) > 1:
            self.create_line(
                *[coordinate for point in reference_points for coordinate in point],
                fill="#dc2626", width=2, dash=(7, 4),
            )
            self.create_line(
                *[coordinate for point in response_points for coordinate in point],
                fill="#2563eb", width=3,
            )
        else:
            self.create_line(left, reference_points[0][1], right,
                             reference_points[0][1], fill="#dc2626",
                             width=2, dash=(7, 4))
            self.create_oval(
                response_points[0][0] - 4, response_points[0][1] - 4,
                response_points[0][0] + 4, response_points[0][1] + 4,
                fill="#2563eb", outline="",
            )

        visible_perturbations = [
            event for event in simulation.perturbations
            if day_start <= event[0] <= points[-1][0]
        ]
        for day, response, description, delta in visible_perturbations:
            x, y = x_at(day), y_at(response)
            self.create_line(x, y, x, bottom, fill="#f97316", dash=(3, 3))
            self.create_oval(
                x - 5, y - 5, x + 5, y + 5,
                fill="#f97316", outline="white", width=1,
            )
        for day, response, description, delta in visible_perturbations[-3:]:
            self.create_text(
                x_at(day) + 7, y_at(response) - 9,
                text=f"{description} ({delta:+.2f} p.p.)",
                anchor="sw", fill="#c2410c", font=("Segoe UI", 8, "bold"),
            )

        self.create_line(left, top, left, bottom, fill="#374151", width=2)
        self.create_line(left, bottom, right, bottom, fill="#374151", width=2)
        self.create_text(
            (left + right) / 2, height - 17, text="Tiempo (días)",
            fill="#111827", font=("Segoe UI", 10, "bold"),
        )
        self.create_text(
            18, (top + bottom) / 2, text="Razón (%)", angle=90,
            fill="#111827", font=("Segoe UI", 10, "bold"),
        )
        self._draw_legend(left + 8, top + 8)

    def _draw_legend(self, x: int, y: int) -> None:
        self.create_line(x, y, x + 24, y, fill="#2563eb", width=3)
        self.create_text(x + 30, y, text="Respuesta R/D", anchor="w",
                         fill="#111827", font=("Segoe UI", 9))
        x += 150
        self.create_line(x, y, x + 24, y, fill="#dc2626", width=2, dash=(7, 4))
        self.create_text(x + 30, y, text="Referencia", anchor="w",
                         fill="#111827", font=("Segoe UI", 9))
        x += 115
        self.create_rectangle(x, y - 5, x + 22, y + 5, fill="#dbeafe",
                              outline="#93c5fd")
        self.create_text(x + 28, y, text="Banda de error", anchor="w",
                         fill="#111827", font=("Segoe UI", 9))
        x += 125
        self.create_oval(x, y - 5, x + 10, y + 5, fill="#f97316", outline="")
        self.create_text(x + 16, y, text="Perturbación", anchor="w",
                         fill="#111827", font=("Segoe UI", 9))


class BankControlApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Control de liquidez bancaria")
        self.root.geometry("1020x720")
        self.root.minsize(800, 600)
        self.frame: ttk.Frame | None = None
        self.simulation: BankRatioSimulation | None = None
        self.chart: RatioChart | None = None
        self.paused = False
        self.after_id: str | None = None
        self.show_menu()

    def _replace_frame(self) -> ttk.Frame:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        if self.frame is not None:
            self.frame.destroy()
        self.frame = ttk.Frame(self.root, padding=18)
        self.frame.pack(fill="both", expand=True)
        return self.frame

    def show_menu(self) -> None:
        self.simulation = None
        self.chart = None
        frame = self._replace_frame()
        ttk.Label(frame, text="Control de liquidez bancaria",
                  font=("Segoe UI", 22, "bold")).pack(pady=(28, 8))
        ttk.Label(
            frame,
            text="Simulación diaria de la razón entre reservas y depósitos.",
            font=("Segoe UI", 11),
        ).pack(pady=(0, 20))

        form = ttk.Frame(frame)
        form.pack()
        self.reference_entry = self._add_field(
            form, 0, "Valor de referencia R/D (%)", "10",
        )
        self.initial_entry = self._add_field(
            form, 1, "Respuesta inicial R/D (%)", "6",
        )
        self.band_entry = self._add_field(
            form, 2, "Banda de error (puntos porcentuales)", "0.5",
        )

        ttk.Label(
            frame,
            text=("La referencia y la respuesta son la razón reservas/depósitos. "
                  "La realimentación es unitaria y directa; no se modela un "
                  "elemento de medición separado."),
            wraplength=680, justify="center",
        ).pack(pady=18)
        buttons = ttk.Frame(frame)
        buttons.pack(pady=10)
        ttk.Button(buttons, text="Comenzar simulación",
                   command=self.start_simulation).grid(row=0, column=0, padx=8)
        ttk.Button(buttons, text="Salir", command=self.root.destroy).grid(
            row=0, column=1, padx=8,
        )

    @staticmethod
    def _add_field(
        parent: ttk.Frame,
        row: int,
        label: str,
        default: str,
    ) -> ttk.Entry:
        ttk.Label(parent, text=label).grid(
            row=row, column=0, sticky="e", padx=(0, 14), pady=7,
        )
        entry = ttk.Entry(parent, width=18)
        entry.insert(0, default)
        entry.grid(row=row, column=1, sticky="w", pady=7)
        return entry

    @staticmethod
    def _number(entry: ttk.Entry, name: str) -> float:
        try:
            value = float(entry.get().strip().replace(",", "."))
        except ValueError as error:
            raise ValueError(f"El campo «{name}» debe ser un número.") from error
        if not math.isfinite(value):
            raise ValueError(f"El campo «{name}» debe ser un número finito.")
        return value

    def start_simulation(self) -> None:
        try:
            reference = self._number(self.reference_entry, "referencia")
            response = self._number(self.initial_entry, "respuesta inicial")
            band = self._number(self.band_entry, "banda de error")
            if not 0 <= reference <= MAX_RATIO_PERCENT:
                raise ValueError("La referencia debe estar entre 0 y 1000%.")
            if not 0 <= response <= MAX_RATIO_PERCENT:
                raise ValueError("La respuesta inicial debe estar entre 0 y 1000%.")
            if not 0 <= band <= MAX_RATIO_PERCENT:
                raise ValueError("La banda debe estar entre 0 y 1000 puntos porcentuales.")
        except ValueError as error:
            messagebox.showerror("Valores no válidos", str(error), parent=self.root)
            return

        self.simulation = BankRatioSimulation(reference, response, band)
        self.paused = False
        self.show_simulation()

    def show_simulation(self) -> None:
        frame = self._replace_frame()
        assert self.simulation is not None
        ttk.Label(frame, text="Simulación en tiempo real",
                  font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(0, 8))
        controls = ttk.Frame(frame)
        controls.pack(fill="x", pady=(0, 10))

        ttk.Label(controls, text="Nueva referencia R/D (%):").pack(
            side="left", padx=(0, 6),
        )
        self.live_reference_entry = ttk.Entry(controls, width=10)
        self.live_reference_entry.insert(0, f"{self.simulation.reference:g}")
        self.live_reference_entry.pack(side="left", padx=(0, 6))
        ttk.Button(controls, text="Aplicar",
                   command=self.change_reference).pack(side="left", padx=(0, 14))
        ttk.Button(controls, text="Inyectar perturbación",
                   command=self.show_perturbation_dialog).pack(side="left", padx=4)
        self.pause_button = ttk.Button(
            controls, text="Pausar", command=self.toggle_pause,
        )
        self.pause_button.pack(side="left", padx=4)
        ttk.Button(controls, text="Menú principal",
                   command=self.show_menu).pack(side="left", padx=4)
        ttk.Button(controls, text="Salir",
                   command=self.root.destroy).pack(side="right", padx=4)

        self.status_label = ttk.Label(frame, font=("Segoe UI", 10))
        self.status_label.pack(anchor="w", pady=(0, 8))
        self.chart = RatioChart(frame)
        self.chart.pack(fill="both", expand=True)
        self.chart.set_simulation(self.simulation)
        ttk.Label(
            frame,
            text=("Las bandas muestran la tolerancia configurada alrededor de "
                  "la referencia; el controlador no actúa dentro de ellas. "
                  "Las perturbaciones se aplican como cambios instantáneos "
                  "en puntos porcentuales de R/D."),
            foreground="#4b5563",
        ).pack(anchor="w", pady=(8, 0))
        self._update_status()
        self._schedule_step()

    def change_reference(self) -> None:
        assert self.simulation is not None
        try:
            reference = self._number(self.live_reference_entry, "referencia")
            if not 0 <= reference <= MAX_RATIO_PERCENT:
                raise ValueError("La referencia debe estar entre 0 y 1000%.")
        except ValueError as error:
            messagebox.showerror("Valor no válido", str(error), parent=self.root)
            return
        self.simulation.set_reference(reference)
        self.chart.redraw()
        self._update_status()

    def show_perturbation_dialog(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Inyectar perturbación")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.grab_set()

        body = ttk.Frame(dialog, padding=16)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="Tipo de perturbación:").grid(
            row=0, column=0, sticky="w", pady=(0, 6),
        )
        disturbance_types = (
            "Corrida bancaria / retiro de reservas",
            "Ingreso de depósitos",
            "Aporte de reservas",
            "Ajuste personalizado (+/-)",
        )
        disturbance = ttk.Combobox(
            body, values=disturbance_types, state="readonly", width=36,
        )
        disturbance.current(0)
        disturbance.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        description = ttk.Label(body, wraplength=360, justify="left")
        description.grid(row=2, column=0, sticky="w", pady=(0, 10))
        ttk.Label(
            body, text="Magnitud (puntos porcentuales de R/D):",
        ).grid(row=3, column=0, sticky="w")
        magnitude = ttk.Entry(body, width=16)
        magnitude.insert(0, "3")
        magnitude.grid(row=4, column=0, sticky="w", pady=(4, 12))

        explanations = {
            disturbance_types[0]: (
                "Simula una salida de liquidez: reduce instantáneamente "
                "la razón reservas/depósitos."
            ),
            disturbance_types[1]: (
                "Simula depósitos que ingresan sin reservas adicionales: "
                "reduce instantáneamente la razón."
            ),
            disturbance_types[2]: (
                "Simula una operación que aumenta las reservas "
                "computables y eleva la razón."
            ),
            disturbance_types[3]: (
                "Permite aplicar un cambio firmado: use un valor negativo "
                "para reducir R/D o positivo para aumentarla."
            ),
        }

        def update_description(_event: object = None) -> None:
            description.configure(text=explanations[disturbance.get()])

        disturbance.bind("<<ComboboxSelected>>", update_description)
        update_description()

        def apply() -> None:
            try:
                value = self._number(magnitude, "magnitud")
                selected = disturbance.get()
                if selected == disturbance_types[3]:
                    delta = value
                else:
                    if value <= 0:
                        raise ValueError("La magnitud debe ser mayor que cero.")
                    delta = value if selected == disturbance_types[2] else -value
                if abs(delta) > MAX_RATIO_PERCENT:
                    raise ValueError(
                        "La magnitud no puede superar 1000 puntos porcentuales."
                    )
                applied_delta = self.simulation.apply_perturbation(
                    delta, selected.split(" /")[0],
                )
            except ValueError as error:
                messagebox.showerror(
                    "Valor no válido", str(error), parent=dialog,
                )
                return

            if applied_delta != delta:
                messagebox.showinfo(
                    "Perturbación limitada",
                    "La respuesta no puede bajar de 0%; se aplicó "
                    f"{applied_delta:+.3f} p.p.",
                    parent=dialog,
                )
            self.chart.redraw()
            self._update_status()
            dialog.destroy()

        buttons = ttk.Frame(body)
        buttons.grid(row=5, column=0, sticky="e")
        ttk.Button(buttons, text="Aplicar", command=apply).pack(
            side="left", padx=(0, 6),
        )
        ttk.Button(buttons, text="Cancelar", command=dialog.destroy).pack(
            side="left",
        )

    def toggle_pause(self) -> None:
        self.paused = not self.paused
        self.pause_button.configure(text="Continuar" if self.paused else "Pausar")
        if self.paused:
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
        else:
            self._schedule_step()

    def _schedule_step(self) -> None:
        if not self.paused:
            self.after_id = self.root.after(UPDATE_INTERVAL_MS, self._step)

    def _step(self) -> None:
        self.after_id = None
        assert self.simulation is not None
        try:
            self.simulation.step()
        except OverflowError as error:
            self.paused = True
            self.pause_button.configure(text="Continuar")
            messagebox.showerror("Simulación detenida", str(error), parent=self.root)
            return
        self.chart.redraw()
        self._update_status()
        self._schedule_step()

    def _update_status(self) -> None:
        assert self.simulation is not None
        simulation = self.simulation
        self.status_label.configure(
            text=(f"Día: {simulation.day}    "
                  f"Respuesta: {simulation.response:.3f}%    "
                  f"Referencia: {simulation.reference:.3f}%    "
                  f"Error: {simulation.last_error:+.3f} p.p.    "
                  f"Acción: {simulation.last_action:+.3f} p.p./día")
        )


def main() -> None:
    root = tk.Tk()
    BankControlApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
