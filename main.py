import customtkinter as ctk
from tkinter import messagebox
from tkinter import ttk
import logica
from tkinter import filedialog
from openpyxl import Workbook
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter

# Configuración global de customtkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# --- VENTANA PRINCIPAL ---
class VentanaPrincipal(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Asistencia - Registro")
        self.geometry("700x850")
        
        # Protocolo para cerrar toda la app al cerrar esta ventana
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        ctk.CTkLabel(self, text="Panel de Control", font=("Roboto", 24, "bold")).pack(pady=20)

        # Contenedor de Formulario
        self.form_frame = ctk.CTkFrame(self)
        self.form_frame.pack(pady=10, padx=20, fill="x")

        self.cedula_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Cédula", width=300)
        self.cedula_entry.pack(pady=10)

        self.nombre_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Nombre", width=300)
        self.nombre_entry.pack(pady=10)

        self.apellido_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Apellido", width=300)
        self.apellido_entry.pack(pady=10)

        self.asistencia_var = ctk.StringVar(value="si")
        self.switch = ctk.CTkSwitch(self.form_frame, text="¿Asistió el día de hoy?", 
                                    variable=self.asistencia_var, onvalue="si", offvalue="no")
        self.switch.pack(pady=20)

        self.btn_guardar = ctk.CTkButton(self.form_frame, text="Guardar Registro", command=self.guardar, fg_color="#2ecc71", hover_color="#27ae60")
        self.btn_guardar.pack(pady=10)
        
        # --- SECCIÓN DE LISTA INTERACTIVA ---
        self.lista_visible = False 
        self.btn_ver_lista = ctk.CTkButton(self, text="📋 Ver Lista de Estudiantes",
                                           command=self.toggle_lista,
                                           fg_color="#34495e")
        self.btn_ver_lista.pack(pady=20)

        # Frame desplegable (Contenedor de todo lo que se oculta/muestra)
        self.frame_lista_desplegable = ctk.CTkFrame(self)
        
        # 1. Título dentro del frame
        ctk.CTkLabel(self.frame_lista_desplegable, text="Estudiantes Registrados", font=("Roboto", 16, "bold")).pack(pady=(10, 5))

        # 2. La Tabla (IMPORTANTE: height=6 para asegurar espacio para los botones)
        self.tabla = ttk.Treeview(self.frame_lista_desplegable, columns=("Cedula", "Nombre", "Apellido","Fecha","asistio"), show="headings", height=6)
        self.tabla.heading("Cedula", text="Cédula")
        self.tabla.heading("Nombre", text="Nombre")
        self.tabla.heading("Apellido", text="Apellido")
        self.tabla.heading("Fecha", text="Fecha")
        self.tabla.heading("asistio", text="Asistió")
        # Usamos fill="x" para que no se estire verticalmente de más
        self.tabla.pack(pady=10, padx=20, fill="x")
        
  # --- 3. crear botones adentro de la lista ---
        self.frame_botones_lista = ctk.CTkFrame(self.frame_lista_desplegable, fg_color="transparent")
        self.frame_botones_lista.pack(pady=10)

        # Botón Actualizar (Ahora con side="left")
        self.btn_refrescar = ctk.CTkButton(self.frame_botones_lista, 
                                           text="Actualizar Lista", 
                                           command=self.cargar_datos_tabla,
                                           width=140)
        self.btn_refrescar.pack(side="left", padx=10)

        # Botón Cambiar Asistencia (Ahora con side="left")
        self.btn_cambiar = ctk.CTkButton(self.frame_botones_lista, 
                                         text="Cambiar Asistencia", 
                                         fg_color="#e67e22", 
                                         command=self.cambiar_asistencia_seleccionado,
                                         width=140)
        self.btn_cambiar.pack(side="left", padx=10)
        
        # Botón Exportar Excel
        self.btn_excel = ctk.CTkButton(
            self.frame_botones_lista,
            text="Exportar Excel",
            fg_color="#16a085",
            command=self.exportar_excel,
            width=140
        )
        self.btn_excel.pack(side="left", padx=10)

        # Cargar datos iniciales
        self.cargar_datos_tabla()

    def toggle_lista(self):
        if not self.lista_visible:
            self.frame_lista_desplegable.pack(pady=10, padx=20, fill="both", expand=True)
            self.btn_ver_lista.configure(text=" Ocultar Lista", fg_color="#2c3e50")
            self.cargar_datos_tabla()
            self.lista_visible = True
        else:
            self.frame_lista_desplegable.pack_forget()
            self.btn_ver_lista.configure(text=" Ver Lista de Estudiantes", fg_color="#34495e")
            self.lista_visible = False
    
    def cargar_datos_tabla(self):
        # 1. Limpiar la tabla por completo
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        
        datos = logica.obtener_lista_alumnos()
        
        for est in datos:
            # USAR est['nombre_alumno'] (sin comillas extra por fuera)
            estado = "Asistió" if est['asistio'] == 1 else "Faltó"

            if est['asistio'] is None:
                estado = "Sin registro"

            self.tabla.insert("", "end", values=(
                est['cedula'],
                est['nombre_alumno'],
                est['apellido_alumno'],
                est['fecha'],
                estado
            ))
            
    def cambiar_asistencia_seleccionado(self):
        # 1. Obtenemos el item seleccionado de la tabla
        selected_item = self.tabla.selection()
        
        # 2. Si no hay nada seleccionado, avisamos al usuario
        if not selected_item:
            messagebox.showwarning("Atención", "Por favor, selecciona un estudiante de la lista primero.")
            return

        # 3. Extraemos los valores de la fila (0=Cedula, 1=Nombre, 2=Apellido)
        valores = self.tabla.item(selected_item)['values']
        cedula = valores[0]
        nombre = valores[1]

        # 4. Ventana de confirmación para el nuevo estado
        # askyesno devuelve True para "Sí" y False para "No"
        respuesta = messagebox.askyesno("Cambiar Asistencia", f"¿Desea marcar asistente o inasistente a {nombre} con C.I. {cedula}? \n Para marcarlo asistente presione SI, para inasistente marcar NO")
        
        nuevo_estado = 1 if respuesta else 0

        # 5. Llamamos a la lógica para actualizar la DB
        if logica.registrar_o_actualizar_asistencia(cedula, nuevo_estado):
            estado_texto = "ASISTENTE" if nuevo_estado == 1 else "NO ASISTENTE"
            messagebox.showinfo("Éxito", f"Se actualizó correctamente a: {estado_texto}")
            # Opcional: puedes refrescar la tabla si tienes una columna que muestre el estado
        else:
            messagebox.showerror("Error", "No se pudo actualizar el estado en la base de datos.")
    
    #funcion exportar excel
    def exportar_excel(self):
        datos = logica.obtener_lista_alumnos()

        if not datos:
            messagebox.showwarning("Atención", "No hay datos para exportar")
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivos Excel", "*.xlsx")],
            title="Guardar archivo Excel"
        )

        if not ruta:
            return

        wb = Workbook()
        ws = wb.active
        ws.title = "Asistencia"

    # Encabezados
        encabezados = ["Cédula", "Nombre", "Apellido", "Fecha", "Estado"]
        ws.append(encabezados)

    # Datos
        for est in datos:

            if est['asistio'] == 1:
                estado = "Asistió"
            elif est['asistio'] == 0:
                estado = "Faltó"
            else:
                estado = "Sin registro"

            ws.append([
                est['cedula'],
                est['nombre_alumno'],
                est['apellido_alumno'],
                str(est['fecha']),
                estado
            ])

    # Ajustar tamaño columnas
        for column_cells in ws.columns:
            length = max(len(str(cell.value)) if cell.value else 0 for cell in column_cells)
            ws.column_dimensions[column_cells[0].column_letter].width = length + 5

            wb.save(ruta)

            messagebox.showinfo("Éxito", "Archivo Excel exportado correctamente")

    def guardar(self):
        c = self.cedula_entry.get()
        n = self.nombre_entry.get()
        a = self.apellido_entry.get()
        asistio = 1 if self.asistencia_var.get() == "si" else 0

        # Validación corregida: verifica que los tres campos tengan contenido
        if not (c and n and a):
            messagebox.showwarning("Atención", "Todos los campos son obligatorios")
            return

        status = logica.registrar_alumno(c, n, a)

        if status == "duplicado":
            messagebox.showerror("Cédula Duplicada", f"La cédula {c} ya existe.\nIngrese un número de identidad válido.")
            return
        elif status == "ok":
            if logica.registrar_o_actualizar_asistencia(c, asistio):
                messagebox.showinfo("Éxito", f"Registro de {n} completado con éxito")
                self.limpiar()
                if self.lista_visible:
                    self.cargar_datos_tabla()
        else:
            messagebox.showerror("Error", "Hubo un problema al conectar a la base de datos")

    def limpiar(self):
        self.cedula_entry.delete(0, 'end')
        self.nombre_entry.delete(0, 'end')
        self.apellido_entry.delete(0, 'end')
        
    def on_closing(self):
        self.master.destroy()

# --- VENTANA LOGIN ---
class LoginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Login - Sistema de Asistencia")
        self.geometry("400x450")

        self.frame = ctk.CTkFrame(self)
        self.frame.pack(pady=40, padx=40, fill="both", expand=True)

        ctk.CTkLabel(self.frame, text="Inicio de Sesión", font=("Roboto", 20, "bold")).pack(pady=20)

        self.user_entry = ctk.CTkEntry(self.frame, placeholder_text="Usuario")
        self.user_entry.pack(pady=10)

        self.pass_entry = ctk.CTkEntry(self.frame, placeholder_text="Contraseña", show="*")
        self.pass_entry.pack(pady=10)

        self.btn_login = ctk.CTkButton(self.frame, text="Entrar", command=self.intentar_login)
        self.btn_login.pack(pady=20)
        
        self.btn_registro = ctk.CTkButton(
            master=self.frame, 
            text="Registrar Nuevo Usuario", 
            fg_color="green",
            border_width=1,
            command=self.abrir_registro
        )
        self.btn_registro.pack(pady=10)
        
    def abrir_registro(self):
        VentanaRegistroUsuario()

    def intentar_login(self):
        usuario = self.user_entry.get()
        password = self.pass_entry.get()

        if logica.verificar_acceso(usuario, password):
            self.withdraw()
            VentanaPrincipal()
        else:
            messagebox.showerror("Error", "Contraseña o usuario incorrectos")

# --- VENTANA REGISTRO DE USUARIO DEL SISTEMA ---
class VentanaRegistroUsuario(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        self.title("Nuevo Usuario del Sistema")
        self.geometry("350x400")
        self.attributes("-topmost", True)

        ctk.CTkLabel(self, text="Registrar Administrador", font=("Roboto", 18, "bold")).pack(pady=20)

        self.nuevo_user = ctk.CTkEntry(self, placeholder_text="Nuevo Usuario", width=250)
        self.nuevo_user.pack(pady=10)

        self.nuevo_pass = ctk.CTkEntry(self, placeholder_text="Nueva Contraseña", show="*", width=250)
        self.nuevo_pass.pack(pady=10)

        self.btn_crear = ctk.CTkButton(self, text="Registrar", command=self.crear_usuario)
        self.btn_crear.pack(pady=20)

    def crear_usuario(self):
        usuario = self.nuevo_user.get()
        password = self.nuevo_pass.get()

        if usuario and password:
            if logica.registrar_usuario(usuario, password):
                messagebox.showinfo("Éxito", f"Usuario '{usuario}' creado correctamente")
                self.destroy()
            else:
                messagebox.showerror("Error", "No se pudo crear el usuario (tal vez ya existe)")
        else:
            messagebox.showwarning("Atención", "Llene todos los campos")

if __name__ == "__main__":
    app = LoginApp()
    app.mainloop()
