import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from dataclasses import dataclass

@dataclass
class Empleado:
    nombre: str
    apellidos: str
    cargo: str
    genero: str
    salarioDia: float
    diasTrabajados: int
    otrosIngresos: float
    pagosSalud: float
    aportePensiones: float

    def calcularNomina(self):
        return self.salarioDia * self.diasTrabajados + self.otrosIngresos - self.pagosSalud - self.aportePensiones

class ListaEmpleados:
    def __init__(self):
        self.lista = []

    def agregarEmpleado(self, empleado):
        self.lista.append(empleado)

    def calcularTotalNomina(self):
        return sum(e.calcularNomina() for e in self.lista)

    def obtenerTexto(self):
        texto = []
        for e in self.lista:
            texto += [
                f"Nombre = {e.nombre}", f"Apellidos = {e.apellidos}",
                f"Cargo = {e.cargo}", f"Genero = {e.genero}",
                f"Salario por dia = ${e.salarioDia:.2f}",
                f"Dias trabajados = {e.diasTrabajados}",
                f"Otros ingresos = ${e.otrosIngresos:.2f}",
                f"Pagos por salud = ${e.pagosSalud:.2f}",
                f"Aporte pensiones = ${e.aportePensiones:.2f}",
                f"Salario mensual = ${e.calcularNomina():.2f}", ""
            ]
        texto.append(f"Total nomina = ${self.calcularTotalNomina():.2f}")
        return "\\n".join(texto)

class VentanaAgregarEmpleado:
    def __init__(self, padre, lista, actualizar):
        self.lista, self.actualizar = lista, actualizar
        self.ventana = tk.Toplevel(padre)
        self.ventana.title("Agregar empleado")
        self.ventana.geometry("420x500")
        self.campos = {}
        marco = ttk.Frame(self.ventana, padding=12)
        marco.pack(fill="both", expand=True)
        for i, (etiqueta, clave) in enumerate([
            ("Nombre", "nombre"), ("Apellidos", "apellidos"),
            ("Salario por día", "salarioDia"), ("Otros ingresos", "otrosIngresos"),
            ("Pagos por salud", "pagosSalud"), ("Aporte pensiones", "aportePensiones")
        ]):
            ttk.Label(marco, text=etiqueta + ":").grid(row=i, column=0, sticky="w", pady=5)
            campo = ttk.Entry(marco, width=25)
            campo.grid(row=i, column=1, pady=5)
            self.campos[clave] = campo
        ttk.Label(marco, text="Cargo:").grid(row=6, column=0, sticky="w", pady=5)
        self.cargo = ttk.Combobox(marco, values=["Directivo", "Estratégico", "Operativo"], state="readonly", width=22)
        self.cargo.current(0); self.cargo.grid(row=6, column=1)
        ttk.Label(marco, text="Género:").grid(row=7, column=0, sticky="w", pady=5)
        self.genero = ttk.Combobox(marco, values=["Masculino", "Femenino"], state="readonly", width=22)
        self.genero.current(0); self.genero.grid(row=7, column=1)
        ttk.Label(marco, text="Días trabajados (1 a 31):").grid(row=8, column=0, sticky="w", pady=5)
        self.dias = ttk.Spinbox(marco, from_=1, to=31, width=23)
        self.dias.set(30); self.dias.grid(row=8, column=1)
        ttk.Button(marco, text="Agregar", command=self.agregar).grid(row=9, column=0, pady=16)
        ttk.Button(marco, text="Cancelar", command=self.ventana.destroy).grid(row=9, column=1)

    def agregar(self):
        try:
            nombre = self.campos["nombre"].get().strip()
            apellidos = self.campos["apellidos"].get().strip()
            if not nombre or not apellidos:
                raise ValueError("Nombre y apellidos son obligatorios.")
            salario = float(self.campos["salarioDia"].get())
            otros = float(self.campos["otrosIngresos"].get() or 0)
            salud = float(self.campos["pagosSalud"].get() or 0)
            pension = float(self.campos["aportePensiones"].get() or 0)
            dias = int(self.dias.get())
            if min(salario, otros, salud, pension) < 0:
                raise ValueError("Los valores monetarios no pueden ser negativos.")
            if not 1 <= dias <= 31:
                raise ValueError("Los días deben estar entre 1 y 31.")
            empleado = Empleado(nombre, apellidos, self.cargo.get(), self.genero.get(),
                                salario, dias, otros, salud, pension)
            self.lista.agregarEmpleado(empleado)
            self.actualizar()
            messagebox.showinfo("Correcto", "Empleado agregado correctamente.")
            self.ventana.destroy()
        except ValueError as error:
            messagebox.showerror("Datos no válidos", str(error))

class VentanaNomina:
    def __init__(self, padre, lista):
        self.ventana = tk.Toplevel(padre)
        self.ventana.title("Nómina de empleados")
        self.ventana.geometry("650x390")
        marco = ttk.Frame(self.ventana, padding=12); marco.pack(fill="both", expand=True)
        ttk.Label(marco, text="NÓMINA DE EMPLEADOS", font=("Arial", 14, "bold")).pack(pady=8)
        tabla = ttk.Treeview(marco, columns=("nombre", "apellidos", "salario"), show="headings", height=11)
        for col, titulo, ancho in [("nombre", "Nombre", 160), ("apellidos", "Apellidos", 190), ("salario", "Salario mensual", 170)]:
            tabla.heading(col, text=titulo); tabla.column(col, width=ancho)
        tabla.pack(fill="both", expand=True)
        for e in lista.lista:
            tabla.insert("", "end", values=(e.nombre, e.apellidos, f"${e.calcularNomina():,.2f}"))
        ttk.Label(marco, text=f"Total nómina de la empresa: ${lista.calcularTotalNomina():,.2f}",
                  font=("Arial", 11, "bold")).pack(anchor="e", pady=12)

class VentanaPrincipal:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Nómina")
        self.ventana.geometry("430x300")
        self.ventana.resizable(False, False)
        self.empleados = ListaEmpleados()
        barra = tk.Menu(ventana); menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Agregar empleado", command=self.abrirAgregar)
        menu.add_command(label="Calcular nómina", command=self.abrirNomina)
        menu.add_separator()
        menu.add_command(label="Guardar archivo", command=self.guardarArchivo)
        barra.add_cascade(label="Menú", menu=menu); ventana.config(menu=barra)
        marco = ttk.Frame(ventana, padding=25); marco.pack(fill="both", expand=True)
        ttk.Label(marco, text="SISTEMA DE NÓMINA", font=("Arial", 16, "bold")).pack(pady=15)
        ttk.Label(marco, text="Use el menú para agregar empleados, calcular la nómina o guardar el archivo.",
                  wraplength=330, justify="center").pack(pady=10)
        ttk.Label(marco, text="Empleados registrados:").pack(pady=(12, 2))
        self.cantidad = ttk.Label(marco, text="0", font=("Arial", 13, "bold")); self.cantidad.pack()

    def actualizarCantidad(self):
        self.cantidad.config(text=str(len(self.empleados.lista)))

    def abrirAgregar(self):
        VentanaAgregarEmpleado(self.ventana, self.empleados, self.actualizarCantidad)

    def abrirNomina(self):
        if not self.empleados.lista:
            messagebox.showwarning("Sin empleados", "Primero agregue al menos un empleado.")
        else:
            VentanaNomina(self.ventana, self.empleados)

    def guardarArchivo(self):
        if not self.empleados.lista:
            messagebox.showwarning("Sin empleados", "No hay datos para guardar.")
            return
        ruta = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="Nomina.txt",
                                            filetypes=[("Archivos de texto", "*.txt")])
        if ruta:
            try:
                with open(ruta, "w", encoding="utf-8") as archivo:
                    archivo.write(self.empleados.obtenerTexto())
                messagebox.showinfo("Guardado", "La nómina se guardó correctamente.")
            except OSError as error:
                messagebox.showerror("Error", str(error))

class Principal:
    @staticmethod
    def main():
        ventana = tk.Tk()
        VentanaPrincipal(ventana)
        ventana.mainloop()

if __name__ == "__main__":
    Principal.main()
