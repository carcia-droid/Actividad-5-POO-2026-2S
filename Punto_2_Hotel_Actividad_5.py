import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class Huesped:
    def __init__(self, nombres, apellidos, documentoIdentidad):
        self.nombres = nombres
        self.apellidos = apellidos
        self.documentoIdentidad = documentoIdentidad
        self.fechaIngreso = None
        self.fechaSalida = None

    def setFechaIngreso(self, fecha):
        self.fechaIngreso = fecha

    def setFechaSalida(self, fecha):
        self.fechaSalida = fecha

    def obtenerDiasAlojamiento(self):
        return (self.fechaSalida - self.fechaIngreso).days


class Habitacion:
    def __init__(self, numeroHabitacion, disponible, precioDia):
        self.numeroHabitacion = numeroHabitacion
        self.disponible = disponible
        self.precioDia = precioDia
        self.huesped = None

    def getNumeroHabitacion(self):
        return self.numeroHabitacion

    def getDisponible(self):
        return self.disponible

    def getPrecioDia(self):
        return self.precioDia

    def getHuesped(self):
        return self.huesped

    def setHuesped(self, huesped):
        self.huesped = huesped

    def setDisponible(self, disponible):
        self.disponible = disponible


class Hotel:
    def __init__(self):
        self.listaHabitaciones = []
        for numero in range(1, 11):
            precio = 120000 if numero <= 5 else 160000
            self.listaHabitaciones.append(Habitacion(numero, True, precio))

    def buscarHabitacion(self, numero):
        for habitacion in self.listaHabitaciones:
            if habitacion.getNumeroHabitacion() == numero:
                return habitacion
        return None

    def buscarHabitacionOcupada(self, numero):
        habitacion = self.buscarHabitacion(numero)
        return habitacion is not None and not habitacion.getDisponible()


class VentanaIngreso:
    def __init__(self, padre, hotel, actualizar):
        self.hotel, self.actualizar = hotel, actualizar
        self.ventana = tk.Toplevel(padre)
        self.ventana.title("Ingreso de huésped")
        self.ventana.geometry("390x350")
        marco = ttk.Frame(self.ventana, padding=15)
        marco.pack(fill="both", expand=True)

        self.campos = {}
        for fila, (etiqueta, clave) in enumerate([
            ("Número de habitación (1-10)", "numero"),
            ("Nombres", "nombres"),
            ("Apellidos", "apellidos"),
            ("Documento de identidad", "documento"),
            ("Fecha de ingreso (AAAA-MM-DD)", "fecha")
        ]):
            ttk.Label(marco, text=etiqueta + ":").grid(row=fila, column=0, sticky="w", pady=7)
            entrada = ttk.Entry(marco, width=24)
            entrada.grid(row=fila, column=1, pady=7)
            self.campos[clave] = entrada

        ttk.Button(marco, text="Registrar ingreso", command=self.registrar).grid(
            row=5, column=0, columnspan=2, pady=18
        )

    def registrar(self):
        try:
            numero = int(self.campos["numero"].get())
            habitacion = self.hotel.buscarHabitacion(numero)
            if habitacion is None:
                raise ValueError("El número de habitación debe estar entre 1 y 10.")
            if not habitacion.getDisponible():
                raise ValueError("La habitación seleccionada no está disponible.")

            nombres = self.campos["nombres"].get().strip()
            apellidos = self.campos["apellidos"].get().strip()
            documento = self.campos["documento"].get().strip()
            if not nombres or not apellidos or not documento:
                raise ValueError("Todos los datos del huésped son obligatorios.")

            fecha = datetime.strptime(self.campos["fecha"].get().strip(), "%Y-%m-%d").date()
            huesped = Huesped(nombres, apellidos, documento)
            huesped.setFechaIngreso(fecha)
            habitacion.setHuesped(huesped)
            habitacion.setDisponible(False)
            self.actualizar()
            messagebox.showinfo("Ingreso registrado", "El huésped fue registrado correctamente.")
            self.ventana.destroy()
        except ValueError as error:
            messagebox.showerror("Dato no válido", str(error))


class VentanaSalida:
    def __init__(self, padre, hotel, actualizar):
        self.hotel, self.actualizar = hotel, actualizar
        self.ventana = tk.Toplevel(padre)
        self.ventana.title("Salida de huésped")
        self.ventana.geometry("430x330")
        marco = ttk.Frame(self.ventana, padding=15)
        marco.pack(fill="both", expand=True)

        ttk.Label(marco, text="Número de habitación:").grid(row=0, column=0, sticky="w", pady=8)
        self.numero = ttk.Entry(marco, width=25)
        self.numero.grid(row=0, column=1, pady=8)
        ttk.Label(marco, text="Fecha de salida (AAAA-MM-DD):").grid(row=1, column=0, sticky="w", pady=8)
        self.fecha = ttk.Entry(marco, width=25)
        self.fecha.grid(row=1, column=1, pady=8)
        ttk.Button(marco, text="Calcular total", command=self.calcular).grid(
            row=2, column=0, columnspan=2, pady=15
        )
        self.resultado = ttk.Label(marco, text="", font=("Arial", 11, "bold"))
        self.resultado.grid(row=3, column=0, columnspan=2, pady=8)
        ttk.Button(marco, text="Registrar salida", command=self.registrarSalida).grid(
            row=4, column=0, columnspan=2, pady=8
        )
        self.habitacion = None
        self.total = None

    def calcular(self):
        try:
            numero = int(self.numero.get())
            self.habitacion = self.hotel.buscarHabitacion(numero)
            if self.habitacion is None:
                raise ValueError("El número de habitación debe estar entre 1 y 10.")
            if self.habitacion.getDisponible():
                raise ValueError("La habitación seleccionada no está ocupada.")

            fechaSalida = datetime.strptime(self.fecha.get().strip(), "%Y-%m-%d").date()
            huesped = self.habitacion.getHuesped()
            dias = (fechaSalida - huesped.fechaIngreso).days
            if dias <= 0:
                raise ValueError("La fecha de salida debe ser posterior a la fecha de ingreso.")
            self.habitacion.getHuesped().setFechaSalida(fechaSalida)
            self.total = dias * self.habitacion.getPrecioDia()
            self.resultado.config(
                text=f"Días: {dias}   Total a pagar: ${self.total:,.0f}"
            )
        except ValueError as error:
            self.total = None
            messagebox.showerror("Dato no válido", str(error))

    def registrarSalida(self):
        if self.total is None or self.habitacion is None:
            messagebox.showwarning("Falta calcular", "Primero calcule el total del alojamiento.")
            return
        self.habitacion.setHuesped(None)
        self.habitacion.setDisponible(True)
        self.actualizar()
        messagebox.showinfo("Salida registrada", "La habitación quedó disponible nuevamente.")
        self.ventana.destroy()


class VentanaHabitaciones:
    def __init__(self, padre, hotel):
        self.ventana = tk.Toplevel(padre)
        self.ventana.title("Consultar habitaciones")
        self.ventana.geometry("540x390")
        marco = ttk.Frame(self.ventana, padding=12)
        marco.pack(fill="both", expand=True)
        ttk.Label(marco, text="ESTADO DE LAS HABITACIONES",
                  font=("Arial", 14, "bold")).pack(pady=8)
        tabla = ttk.Treeview(marco, columns=("numero", "estado", "precio"), show="headings", height=12)
        tabla.heading("numero", text="Habitación")
        tabla.heading("estado", text="Estado")
        tabla.heading("precio", text="Precio por día")
        tabla.column("numero", width=110, anchor="center")
        tabla.column("estado", width=150, anchor="center")
        tabla.column("precio", width=170, anchor="e")
        tabla.pack(fill="both", expand=True)
        for h in hotel.listaHabitaciones:
            estado = "Disponible" if h.getDisponible() else "No disponible"
            tabla.insert("", "end", values=(
                h.getNumeroHabitacion(), estado, f"${h.getPrecioDia():,.0f}"
            ))


class VentanaPrincipal:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Hotel")
        self.ventana.geometry("430x300")
        self.ventana.resizable(False, False)
        self.hotel = Hotel()

        barra = tk.Menu(ventana)
        menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Consultar habitaciones", command=self.consultar)
        menu.add_command(label="Ingreso de huéspedes", command=self.ingreso)
        menu.add_command(label="Salida de huéspedes", command=self.salida)
        barra.add_cascade(label="Opciones", menu=menu)
        ventana.config(menu=barra)

        marco = ttk.Frame(ventana, padding=25)
        marco.pack(fill="both", expand=True)
        ttk.Label(marco, text="SISTEMA DE HOTEL",
                  font=("Arial", 16, "bold")).pack(pady=15)
        ttk.Label(marco, text="Gestione el ingreso y salida de huéspedes\n"
                  "y consulte la disponibilidad de las 10 habitaciones.",
                  justify="center").pack(pady=10)
        ttk.Label(marco, text="Habitaciones disponibles:").pack(pady=(12, 2))
        self.disponibles = ttk.Label(marco, text="10", font=("Arial", 13, "bold"))
        self.disponibles.pack()

    def actualizar(self):
        cantidad = sum(1 for h in self.hotel.listaHabitaciones if h.getDisponible())
        self.disponibles.config(text=str(cantidad))

    def consultar(self):
        VentanaHabitaciones(self.ventana, self.hotel)

    def ingreso(self):
        VentanaIngreso(self.ventana, self.hotel, self.actualizar)

    def salida(self):
        VentanaSalida(self.ventana, self.hotel, self.actualizar)


class Principal:
    @staticmethod
    def main():
        ventana = tk.Tk()
        VentanaPrincipal(ventana)
        ventana.mainloop()


if __name__ == "__main__":
    Principal.main()
