# =============================================================================
# SISTEMA INTEGRAL DE GESTIÓN DE CLIENTES, SERVICIOS Y RESERVAS
# Empresa: Software FJ
# Fase 4: Manejo avanzado de excepciones en Programación Orientada a Objetos
# =============================================================================
# Arquitectura del sistema:
#   - Clase abstracta base: EntidadSistema
#   - Clase abstracta intermedia: Servicio (hereda de EntidadSistema)
#   - Clases concretas de servicio: ReservaSala, AlquilerEquipo, AsesoriaEspecializada
#   - Herencia múltiple: ServicioVIP (hereda de ReservaSala y Bonificable)
#   - Clase Cliente con encapsulación completa
#   - Clase Reserva con ciclo de vida completo
#   - Clase GestorSistema como orquestador central
#   - Interfaz gráfica con Tkinter: múltiples pestañas y componentes
#   - 7 excepciones personalizadas
#   - Logs persistentes en archivo externo
# =============================================================================

import os
import logging
import tkinter as tk
from tkinter import ttk, messagebox
from abc import ABC, abstractmethod
from datetime import datetime

# =============================================================================
# CONFIGURACIÓN DEL SISTEMA DE LOGS
# Registro de todos los eventos y errores en un archivo externo
# =============================================================================

# Creo la carpeta de logs si aún no existe
os.makedirs("logs", exist_ok=True)

# Configuro el logger para que escriba en archivo y en consola simultáneamente
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/sistema_fj.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("SistemaFJ")


# =============================================================================
# EXCEPCIONES PERSONALIZADAS
# Defino mis propios tipos de error para cada situación específica del sistema
# =============================================================================

class ErrorSistemaFJ(Exception):
    """Excepción base del sistema. Todas las demás heredan de esta."""
    pass

class ErrorClienteInvalido(ErrorSistemaFJ):
    """Se lanza cuando los datos de un cliente no son válidos."""
    pass

class ErrorServicioNoDisponible(ErrorSistemaFJ):
    """Se lanza cuando un servicio no está disponible o no existe."""
    pass

class ErrorReservaInvalida(ErrorSistemaFJ):
    """Se lanza cuando una reserva no puede procesarse correctamente."""
    pass

class ErrorDuracionInvalida(ErrorSistemaFJ):
    """Se lanza cuando la duración de un servicio es incorrecta."""
    pass

class ErrorParametroFaltante(ErrorSistemaFJ):
    """Se lanza cuando falta un parámetro obligatorio."""
    pass

class ErrorOperacionNoPermitida(ErrorSistemaFJ):
    """Se lanza cuando se intenta una operación que no está permitida."""
    pass

class ErrorCalculoInconsistente(ErrorSistemaFJ):
    """Se lanza cuando un cálculo de costo produce un resultado incoherente."""
    pass


# =============================================================================
# CLASE ABSTRACTA BASE: EntidadSistema
# Define la estructura mínima que deben tener todas las entidades del sistema
# =============================================================================

class EntidadSistema(ABC):
    """
    Clase abstracta base del sistema.
    Toda entidad debe tener un identificador único y poder describirse.
    Aplica el principio de abstracción: define el contrato que todas
    las clases hijas deben cumplir.
    """

    def __init__(self, id_entidad):
        # Valido que el ID no esté vacío antes de asignarlo
        if not id_entidad or not str(id_entidad).strip():
            raise ErrorParametroFaltante("El ID de la entidad no puede estar vacío.")
        self._id = str(id_entidad).strip()  # Atributo protegido: encapsulación

    @property
    def id(self):
        """Propiedad de solo lectura para el ID de la entidad."""
        return self._id

    @abstractmethod
    def describir(self):
        """
        Método abstracto: toda clase hija debe implementar su propia descripción.
        Esto garantiza el principio de polimorfismo.
        """
        pass

    def __str__(self):
        # Delego en describir() para que el polimorfismo actúe automáticamente
        return self.describir()


# =============================================================================
# CLASE: Cliente
# Encapsula los datos personales del cliente con validaciones estrictas
# =============================================================================

class Cliente(EntidadSistema):
    """
    Representa a un cliente de Software FJ.
    Implementa encapsulación completa con atributos protegidos,
    propiedades de solo lectura y un setter con validación.
    """

    def __init__(self, nombre, id_cliente, email, telefono):
        try:
            # Inicializo la clase base para asignar el ID
            super().__init__(id_cliente)

            # Valido y guardo el nombre del cliente
            if not nombre or not str(nombre).strip():
                raise ErrorClienteInvalido("El nombre del cliente no puede estar vacío.")
            self._nombre = str(nombre).strip()

            # Valido el formato básico del email
            if not email or "@" not in str(email) or "." not in str(email):
                raise ErrorClienteInvalido(f"El email '{email}' no tiene un formato válido.")
            self._email = str(email).strip().lower()

            # Valido que el teléfono sea numérico y de longitud razonable
            tel = str(telefono).strip().replace(" ", "").replace("-", "")
            if not tel.isdigit() or len(tel) < 7:
                raise ErrorClienteInvalido(f"El teléfono '{telefono}' no es válido.")
            self._telefono = tel

            logger.info(f"Cliente creado: {self._nombre} (ID: {self._id})")

        except ErrorClienteInvalido as e:
            # Registro el error y lo propago para que el sistema lo maneje
            logger.error(f"Error al crear cliente '{id_cliente}': {e}")
            raise

    # ── Propiedades encapsuladas: solo se pueden leer desde fuera ────────────

    @property
    def nombre(self):
        """Retorna el nombre del cliente (solo lectura)."""
        return self._nombre

    @property
    def email(self):
        """Retorna el email del cliente."""
        return self._email

    @property
    def telefono(self):
        """Retorna el teléfono del cliente (solo lectura)."""
        return self._telefono

    @email.setter
    def email(self, nuevo_email):
        """
        Setter con validación: permite actualizar el email de forma segura.
        Si el nuevo email no es válido, lanza ErrorClienteInvalido.
        """
        try:
            if not nuevo_email or "@" not in str(nuevo_email):
                raise ErrorClienteInvalido(f"El email '{nuevo_email}' no es válido.")
            self._email = str(nuevo_email).strip().lower()
            logger.info(f"Email actualizado para '{self._nombre}': {self._email}")
        except ErrorClienteInvalido as e:
            logger.error(f"Error al actualizar email: {e}")
            raise

    def describir(self):
        """Implementación del método abstracto de EntidadSistema."""
        return (f"[{self._id}] {self._nombre} | "
                f"Email: {self._email} | Tel: {self._telefono}")


# =============================================================================
# CLASE ABSTRACTA: Servicio
# Base para todos los servicios ofrecidos por Software FJ
# Define el contrato que deben cumplir los tres servicios especializados
# =============================================================================

class Servicio(EntidadSistema, ABC):
    """
    Clase abstracta que representa un servicio de Software FJ.
    Hereda de EntidadSistema y define dos métodos abstractos adicionales:
      - calcular_costo(): cada servicio tiene su propia fórmula
      - validar_parametros(): cada servicio tiene sus propias reglas
    """

    def __init__(self, id_servicio, nombre, precio_base, disponible=True):
        try:
            super().__init__(id_servicio)

            if not nombre or not str(nombre).strip():
                raise ErrorParametroFaltante("El nombre del servicio no puede estar vacío.")
            self._nombre = str(nombre).strip()

            # Valido que el precio base sea un número positivo
            precio = float(precio_base)
            if precio <= 0:
                raise ErrorServicioNoDisponible(
                    f"El precio base debe ser positivo. Se recibió: {precio_base}")
            self._precio_base = precio
            self._disponible  = bool(disponible)

            logger.info(f"Servicio creado: {self._nombre} | Precio base: ${self._precio_base:,.2f}")

        except (ErrorParametroFaltante, ErrorServicioNoDisponible) as e:
            logger.error(f"Error al crear servicio: {e}")
            raise
        except ValueError:
            error = ErrorServicioNoDisponible(
                f"El precio '{precio_base}' no es un número válido.")
            logger.error(str(error))
            raise error

    # ── Propiedades de solo lectura ──────────────────────────────────────────

    @property
    def nombre(self):
        return self._nombre

    @property
    def precio_base(self):
        return self._precio_base

    @property
    def disponible(self):
        return self._disponible

    def activar(self):
        """Activa el servicio para que pueda ser reservado."""
        self._disponible = True
        logger.info(f"Servicio '{self._nombre}' activado.")

    def desactivar(self):
        """Desactiva el servicio impidiendo nuevas reservas."""
        self._disponible = False
        logger.info(f"Servicio '{self._nombre}' desactivado.")

    def verificar_disponibilidad(self):
        """Lanza ErrorServicioNoDisponible si el servicio está inactivo."""
        if not self._disponible:
            raise ErrorServicioNoDisponible(
                f"El servicio '{self._nombre}' no está disponible actualmente.")

    @abstractmethod
    def calcular_costo(self, duracion_horas, **kwargs):
        """
        Método abstracto que implementa el polimorfismo del sistema.
        Cada servicio define su propia fórmula de cálculo de costo.
        **kwargs permite parámetros opcionales (sobrecarga simulada).
        """
        pass

    @abstractmethod
    def validar_parametros(self, duracion_horas):
        """Valida que los parámetros específicos del servicio sean correctos."""
        pass


# =============================================================================
# MIXIN: Bonificable
# Clase auxiliar para herencia múltiple. Agrega capacidad de bonificaciones.
# =============================================================================

class Bonificable:
    """
    Clase Mixin que agrega capacidad de bonificaciones a cualquier servicio.
    No hereda de ninguna clase de dominio, lo que la hace reutilizable.
    Se combina con ReservaSala mediante herencia múltiple en ServicioVIP.
    """

    def __init__(self):
        # Inicializo la lista de bonificaciones vacía
        self._bonificaciones = []

    def agregar_bonificacion(self, descripcion, monto):
        """Agrega una bonificación con descripción y monto."""
        if monto <= 0:
            raise ErrorCalculoInconsistente("El monto de la bonificación debe ser positivo.")
        self._bonificaciones.append({"descripcion": descripcion, "monto": monto})
        logger.info(f"Bonificación agregada: {descripcion} = ${monto:,.2f}")

    def obtener_total_bonificaciones(self):
        """Retorna la suma de todas las bonificaciones registradas."""
        return sum(b["monto"] for b in self._bonificaciones)

    def listar_bonificaciones(self):
        """Retorna la lista de bonificaciones para mostrar en reportes."""
        return self._bonificaciones


# =============================================================================
# SERVICIO 1: ReservaSala
# Alquiler de salas de reuniones por horas
# Hereda directamente de Servicio
# =============================================================================

class ReservaSala(Servicio):
    """
    Servicio de reserva de salas de reunión.
    Sobreescribe calcular_costo() con su propia fórmula:
      Costo = precio_base × horas × (1.20 si con_equipos) × (1 - descuento)
    """

    DURACION_MIN = 1    # Mínimo 1 hora de reserva
    DURACION_MAX = 12   # Máximo 12 horas por reserva

    def __init__(self, id_servicio, nombre, precio_base, capacidad_maxima):
        super().__init__(id_servicio, nombre, precio_base)
        try:
            cap = int(capacidad_maxima)
            if cap <= 0:
                raise ErrorServicioNoDisponible("La capacidad debe ser un número positivo.")
            self._capacidad_maxima = cap
        except ValueError:
            raise ErrorServicioNoDisponible(
                f"La capacidad '{capacidad_maxima}' no es un entero válido.")

    def validar_parametros(self, duracion_horas):
        """Valida que la duración esté dentro del rango permitido para salas."""
        try:
            horas = float(duracion_horas)
            if horas < self.DURACION_MIN or horas > self.DURACION_MAX:
                raise ErrorDuracionInvalida(
                    f"Duración para sala debe estar entre {self.DURACION_MIN} "
                    f"y {self.DURACION_MAX} horas. Se recibió: {horas}")
            return horas
        except ValueError:
            raise ErrorDuracionInvalida(
                f"La duración '{duracion_horas}' no es un número válido.")

    def calcular_costo(self, duracion_horas, asistentes=1, con_equipos=False, descuento=0.0):
        """
        Calcula el costo de la reserva de sala.
        Polimorfismo: sobreescribe calcular_costo() de Servicio.
        Sobrecarga simulada mediante parámetros opcionales:
          - asistentes:  número de personas (no puede superar la capacidad)
          - con_equipos: incluye proyector y equipos (+20%)
          - descuento:   porcentaje de descuento (0.0 a 1.0)
        """
        try:
            horas = self.validar_parametros(duracion_horas)
            self.verificar_disponibilidad()

            # Verifico que los asistentes no superen la capacidad máxima
            if int(asistentes) > self._capacidad_maxima:
                raise ErrorReservaInvalida(
                    f"Asistentes ({asistentes}) superan la capacidad "
                    f"máxima ({self._capacidad_maxima}).")

            costo = self._precio_base * horas

            # Aplico el recargo por equipos adicionales
            if con_equipos:
                costo *= 1.20

            # Valido y aplico el descuento
            if not (0.0 <= float(descuento) <= 1.0):
                raise ErrorCalculoInconsistente(
                    f"Descuento debe estar entre 0 y 1. Se recibió: {descuento}")
            costo *= (1 - float(descuento))

            if costo < 0:
                raise ErrorCalculoInconsistente("El costo calculado resultó negativo.")

            logger.info(f"Costo sala '{self._nombre}': ${costo:,.2f} "
                        f"({horas}h, {asistentes} asistentes, equipos={con_equipos})")
            return round(costo, 2)

        except (ErrorDuracionInvalida, ErrorReservaInvalida,
                ErrorCalculoInconsistente, ErrorServicioNoDisponible) as e:
            logger.error(f"Error calculando costo de sala: {e}")
            raise

    def describir(self):
        estado = "Disponible" if self._disponible else "No disponible"
        return (f"[Sala] {self._nombre} (ID: {self._id}) | "
                f"${self._precio_base:,.2f}/h | "
                f"Cap: {self._capacidad_maxima} personas | {estado}")


# =============================================================================
# SERVICIO 2: AlquilerEquipo
# Alquiler de equipos tecnológicos por horas
# Hereda directamente de Servicio
# =============================================================================

class AlquilerEquipo(Servicio):
    """
    Servicio de alquiler de equipos tecnológicos.
    Sobreescribe calcular_costo() con su propia fórmula:
      Costo = precio_base × horas × cantidad × (1.15 si seguro) × (1 - descuento)
    """

    DURACION_MIN = 2    # Mínimo 2 horas de alquiler
    DURACION_MAX = 72   # Máximo 3 días (72 horas)

    def __init__(self, id_servicio, nombre, precio_base, tipo_equipo, stock):
        super().__init__(id_servicio, nombre, precio_base)
        self._tipo_equipo = str(tipo_equipo).strip()
        try:
            stock_int = int(stock)
            if stock_int < 0:
                raise ErrorServicioNoDisponible("El stock no puede ser negativo.")
            self._stock = stock_int
        except ValueError:
            raise ErrorServicioNoDisponible(f"El stock '{stock}' no es un número válido.")

    def validar_parametros(self, duracion_horas):
        """Valida que la duración esté dentro del rango permitido para equipos."""
        try:
            horas = float(duracion_horas)
            if horas < self.DURACION_MIN or horas > self.DURACION_MAX:
                raise ErrorDuracionInvalida(
                    f"Duración para equipo debe estar entre {self.DURACION_MIN} "
                    f"y {self.DURACION_MAX} horas. Se recibió: {horas}")
            return horas
        except ValueError:
            raise ErrorDuracionInvalida(f"'{duracion_horas}' no es una duración válida.")

    def calcular_costo(self, duracion_horas, cantidad=1, seguro=False, descuento=0.0):
        """
        Calcula el costo del alquiler de equipo.
        Polimorfismo: sobreescribe calcular_costo() de Servicio.
        Sobrecarga simulada mediante parámetros opcionales:
          - cantidad:  número de equipos a alquilar
          - seguro:    incluye seguro contra daños (+15%)
          - descuento: porcentaje de descuento (0.0 a 1.0)
        """
        try:
            horas    = self.validar_parametros(duracion_horas)
            cantidad = int(cantidad)
            self.verificar_disponibilidad()

            if cantidad <= 0:
                raise ErrorReservaInvalida("La cantidad de equipos debe ser mayor a cero.")
            if cantidad > self._stock:
                raise ErrorReservaInvalida(
                    f"Stock insuficiente. Solicitado: {cantidad}, Disponible: {self._stock}")

            costo = self._precio_base * horas * cantidad

            if seguro:
                costo *= 1.15

            if not (0.0 <= float(descuento) <= 1.0):
                raise ErrorCalculoInconsistente(
                    f"Descuento debe estar entre 0 y 1. Se recibió: {descuento}")
            costo *= (1 - float(descuento))

            if costo < 0:
                raise ErrorCalculoInconsistente("El costo calculado resultó negativo.")

            logger.info(f"Costo equipo '{self._nombre}': ${costo:,.2f} "
                        f"({horas}h, {cantidad} ud., seguro={seguro})")
            return round(costo, 2)

        except (ErrorDuracionInvalida, ErrorReservaInvalida,
                ErrorCalculoInconsistente, ErrorServicioNoDisponible) as e:
            logger.error(f"Error calculando costo de equipo: {e}")
            raise

    def describir(self):
        estado = "Disponible" if self._disponible else "No disponible"
        return (f"[Equipo] {self._nombre} (ID: {self._id}) | "
                f"Tipo: {self._tipo_equipo} | "
                f"${self._precio_base:,.2f}/h | Stock: {self._stock} | {estado}")


# =============================================================================
# SERVICIO 3: AsesoriaEspecializada
# Asesorías técnicas y de consultoría por horas
# Hereda directamente de Servicio
# =============================================================================

class AsesoriaEspecializada(Servicio):
    """
    Servicio de asesoría especializada en temas tecnológicos.
    El costo varía según el nivel del asesor (junior/senior/experto).
    Sobreescribe calcular_costo() con su propia fórmula:
      Costo = precio_base × factor_nivel × horas × extras × (1 - descuento)
    """

    DURACION_MIN    = 1   # Mínimo 1 hora de asesoría
    DURACION_MAX    = 8   # Máximo 8 horas por sesión
    NIVELES_VALIDOS = ["junior", "senior", "experto"]

    def __init__(self, id_servicio, nombre, precio_base, especialidad, nivel):
        super().__init__(id_servicio, nombre, precio_base)
        self._especialidad = str(especialidad).strip()

        # Valido que el nivel sea uno de los permitidos
        nivel_lower = str(nivel).strip().lower()
        if nivel_lower not in self.NIVELES_VALIDOS:
            raise ErrorServicioNoDisponible(
                f"Nivel '{nivel}' no válido. Opciones: {self.NIVELES_VALIDOS}")
        self._nivel = nivel_lower

        # Factor multiplicador según el nivel de experiencia del asesor
        self._factor_nivel = {"junior": 1.0, "senior": 1.5, "experto": 2.0}[self._nivel]

    def validar_parametros(self, duracion_horas):
        """Valida que la duración esté dentro del rango permitido para asesorías."""
        try:
            horas = float(duracion_horas)
            if horas < self.DURACION_MIN or horas > self.DURACION_MAX:
                raise ErrorDuracionInvalida(
                    f"Duración de asesoría debe estar entre {self.DURACION_MIN} "
                    f"y {self.DURACION_MAX} horas. Se recibió: {horas}")
            return horas
        except ValueError:
            raise ErrorDuracionInvalida(f"'{duracion_horas}' no es una duración válida.")

    def calcular_costo(self, duracion_horas, con_informe=False, urgente=False, descuento=0.0):
        """
        Calcula el costo de la asesoría.
        Polimorfismo: sobreescribe calcular_costo() de Servicio.
        Sobrecarga simulada mediante parámetros opcionales:
          - con_informe: incluye entrega de informe escrito (+25%)
          - urgente:     asesoría fuera de horario (+30%)
          - descuento:   porcentaje de descuento (0.0 a 1.0)
        """
        try:
            horas = self.validar_parametros(duracion_horas)
            self.verificar_disponibilidad()

            # El precio se multiplica por el factor del nivel del asesor
            costo = self._precio_base * self._factor_nivel * horas

            if con_informe:
                costo *= 1.25
            if urgente:
                costo *= 1.30

            if not (0.0 <= float(descuento) <= 1.0):
                raise ErrorCalculoInconsistente(
                    f"Descuento debe estar entre 0 y 1. Se recibió: {descuento}")
            costo *= (1 - float(descuento))

            if costo < 0:
                raise ErrorCalculoInconsistente("El costo calculado resultó negativo.")

            logger.info(f"Costo asesoría '{self._nombre}': ${costo:,.2f} "
                        f"({horas}h, nivel={self._nivel}, informe={con_informe})")
            return round(costo, 2)

        except (ErrorDuracionInvalida, ErrorCalculoInconsistente,
                ErrorServicioNoDisponible) as e:
            logger.error(f"Error calculando costo de asesoría: {e}")
            raise

    def describir(self):
        estado = "Disponible" if self._disponible else "No disponible"
        return (f"[Asesoria] {self._nombre} (ID: {self._id}) | "
                f"Especialidad: {self._especialidad} | "
                f"Nivel: {self._nivel} | "
                f"${self._precio_base:,.2f}/h base | {estado}")


# =============================================================================
# HERENCIA MÚLTIPLE: ServicioVIP
# Combina ReservaSala + Bonificable para salas con beneficios especiales
# Demuestra herencia múltiple limpia mediante el patrón Mixin
# =============================================================================

class ServicioVIP(ReservaSala, Bonificable):
    """
    Sala VIP con bonificaciones especiales para clientes premium.
    Demuestra herencia múltiple:
      - De ReservaSala: toda la lógica de reserva de sala
      - De Bonificable (Mixin): capacidad de agregar bonificaciones extra
    El costo final = costo de sala - total de bonificaciones acumuladas.
    """

    def __init__(self, id_servicio, nombre, precio_base, capacidad_maxima):
        # Inicializo explícitamente ambas clases padre
        ReservaSala.__init__(self, id_servicio, nombre, precio_base, capacidad_maxima)
        Bonificable.__init__(self)
        logger.info(f"Servicio VIP creado: {self._nombre}")

    def calcular_costo(self, duracion_horas, asistentes=1, con_equipos=False, descuento=0.0):
        """
        Sobreescribe calcular_costo() de ReservaSala.
        Al costo base le resta las bonificaciones acumuladas del Mixin.
        Polimorfismo: mismo método, comportamiento diferente.
        """
        # Obtengo el costo base de la sala usando el método del padre
        costo_base = ReservaSala.calcular_costo(
            self, duracion_horas, asistentes, con_equipos, descuento)

        # Le resto las bonificaciones especiales del Mixin
        total_bonificaciones = self.obtener_total_bonificaciones()
        costo_final = max(0, costo_base - total_bonificaciones)

        logger.info(f"Costo VIP '{self._nombre}': ${costo_final:,.2f} "
                    f"(base=${costo_base:,.2f}, bonificaciones=${total_bonificaciones:,.2f})")
        return round(costo_final, 2)

    def describir(self):
        estado = "Disponible" if self._disponible else "No disponible"
        bonif  = self.obtener_total_bonificaciones()
        return (f"[VIP] {self._nombre} (ID: {self._id}) | "
                f"${self._precio_base:,.2f}/h | "
                f"Cap: {self._capacidad_maxima} | "
                f"Bonificaciones: ${bonif:,.2f} | {estado}")


# =============================================================================
# CLASE: Reserva
# Integra cliente, servicio y duración con ciclo de vida completo
# Implementa los tres patrones de manejo de excepciones requeridos
# =============================================================================

class Reserva(EntidadSistema):
    """
    Representa una reserva de servicio hecha por un cliente.
    Gestiona los estados: pendiente → confirmada → procesada / cancelada.
    Implementa:
      - try/except en la creación
      - try/except/else/finally en confirmar()
      - Encadenamiento de excepciones con 'raise ... from ...'
    """

    ESTADOS_VALIDOS = ["pendiente", "confirmada", "cancelada", "procesada"]

    def __init__(self, id_reserva, cliente, servicio, duracion_horas, **kwargs):
        """
        Crea una nueva reserva.
        **kwargs permite pasar parámetros adicionales al servicio
        simulando sobrecarga de métodos.
        """
        try:
            super().__init__(id_reserva)

            # Valido que sean instancias de las clases correctas
            if not isinstance(cliente, Cliente):
                raise ErrorReservaInvalida("El cliente proporcionado no es válido.")
            if not isinstance(servicio, Servicio):
                raise ErrorReservaInvalida("El servicio proporcionado no es válido.")

            self._cliente        = cliente
            self._servicio       = servicio
            self._duracion_horas = duracion_horas
            self._kwargs         = kwargs
            self._estado         = "pendiente"
            self._costo          = None
            self._fecha_creacion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            logger.info(
                f"Reserva '{self._id}' creada | "
                f"Cliente: {self._cliente.nombre} | "
                f"Servicio: {self._servicio.nombre} | "
                f"Duración: {duracion_horas}h")

        except ErrorReservaInvalida as e:
            logger.error(f"Error al crear reserva '{id_reserva}': {e}")
            raise

    @property
    def estado(self):
        return self._estado

    @property
    def costo(self):
        return self._costo

    @property
    def cliente(self):
        return self._cliente

    @property
    def servicio(self):
        return self._servicio

    def confirmar(self):
        """
        Confirma la reserva y calcula el costo final.
        Implementa el patrón completo try/except/else/finally:
          - try:     intenta verificar y calcular
          - except:  captura y encadena errores específicos
          - else:    confirma el estado solo si no hubo error
          - finally: registra el resultado siempre
        """
        try:
            # Verifico que la reserva esté en estado correcto
            if self._estado != "pendiente":
                raise ErrorOperacionNoPermitida(
                    f"Solo se confirman reservas pendientes. Estado: '{self._estado}'")

            # Verifico disponibilidad antes de calcular
            self._servicio.verificar_disponibilidad()

            # Calculo el costo usando polimorfismo: Python llama la versión correcta
            self._costo = self._servicio.calcular_costo(
                self._duracion_horas, **self._kwargs)

        except ErrorServicioNoDisponible as e:
            # Encadenamiento de excepciones: preservo la causa original
            logger.error(f"Reserva '{self._id}' fallida - servicio no disponible: {e}")
            raise ErrorReservaInvalida(
                "No se pudo confirmar: el servicio no está disponible.") from e

        except ErrorDuracionInvalida as e:
            # Encadeno la excepción de duración como causa de la falla de reserva
            logger.error(f"Reserva '{self._id}' fallida - duración inválida: {e}")
            raise ErrorReservaInvalida(str(e)) from e

        except (ErrorCalculoInconsistente,
                ErrorOperacionNoPermitida, ErrorReservaInvalida) as e:
            logger.error(f"Reserva '{self._id}' fallida: {e}")
            raise

        else:
            # Solo se ejecuta si NO hubo ninguna excepción
            self._estado = "confirmada"
            logger.info(
                f"Reserva '{self._id}' CONFIRMADA | Costo: ${self._costo:,.2f}")

        finally:
            # Se ejecuta SIEMPRE, haya error o no
            logger.info(
                f"Proceso confirmar() finalizado | "
                f"Reserva: '{self._id}' | Estado: {self._estado}")

    def cancelar(self, motivo="Sin motivo especificado"):
        """Cancela la reserva si está en estado pendiente o confirmada."""
        try:
            if self._estado == "procesada":
                raise ErrorOperacionNoPermitida(
                    "No se puede cancelar una reserva ya procesada.")
            if self._estado == "cancelada":
                raise ErrorOperacionNoPermitida("La reserva ya está cancelada.")

            self._estado = "cancelada"
            logger.info(f"Reserva '{self._id}' CANCELADA | Motivo: {motivo}")

        except ErrorOperacionNoPermitida as e:
            logger.error(f"Error al cancelar reserva '{self._id}': {e}")
            raise

    def procesar(self):
        """Marca la reserva como procesada (servicio ejecutado al cliente)."""
        try:
            if self._estado != "confirmada":
                raise ErrorOperacionNoPermitida(
                    f"Solo se procesan reservas confirmadas. Estado: '{self._estado}'")

            self._estado = "procesada"
            logger.info(
                f"Reserva '{self._id}' PROCESADA | Costo final: ${self._costo:,.2f}")

        except ErrorOperacionNoPermitida as e:
            logger.error(f"Error al procesar reserva '{self._id}': {e}")
            raise

    def describir(self):
        """Implementación del método abstracto de EntidadSistema."""
        costo_str = f"${self._costo:,.2f}" if self._costo else "Pendiente"
        return (
            f"Reserva [{self._id}] | {self._fecha_creacion}\n"
            f"  Cliente:  {self._cliente.nombre} ({self._cliente.email})\n"
            f"  Servicio: {self._servicio.nombre}\n"
            f"  Duración: {self._duracion_horas} hora(s)\n"
            f"  Costo:    {costo_str}\n"
            f"  Estado:   {self._estado.upper()}"
        )


# =============================================================================
# CLASE: GestorSistema
# Orquestador central: administra clientes, servicios y reservas
# =============================================================================

class GestorSistema:
    """
    Clase principal del sistema. Gestiona todas las entidades y operaciones.
    No hereda de EntidadSistema porque es el gestor, no una entidad del dominio.
    """

    def __init__(self, nombre_empresa):
        self._nombre_empresa = nombre_empresa
        self._clientes  = {}   # id -> Cliente
        self._servicios = {}   # id -> Servicio
        self._reservas  = {}   # id -> Reserva
        logger.info(f"Sistema '{self._nombre_empresa}' iniciado.")

    # ── Gestión de clientes ───────────────────────────────────────────────────

    def registrar_cliente(self, nombre, id_cliente, email, telefono):
        """Registra un cliente. Si hay error retorna None y el sistema sigue."""
        try:
            if id_cliente in self._clientes:
                raise ErrorClienteInvalido(
                    f"Ya existe un cliente con el ID '{id_cliente}'.")
            cliente = Cliente(nombre, id_cliente, email, telefono)
            self._clientes[id_cliente] = cliente
            return cliente
        except ErrorClienteInvalido as e:
            logger.error(f"No se pudo registrar cliente: {e}")
            return None

    def obtener_cliente(self, id_cliente):
        """Retorna el cliente o lanza excepción si no existe."""
        if id_cliente not in self._clientes:
            raise ErrorClienteInvalido(
                f"No existe cliente con ID '{id_cliente}'.")
        return self._clientes[id_cliente]

    def listar_clientes(self):
        """Retorna la lista de todos los clientes registrados."""
        return list(self._clientes.values())

    # ── Gestión de servicios ──────────────────────────────────────────────────

    def registrar_servicio(self, servicio):
        """Registra un servicio. Si hay error retorna None y el sistema sigue."""
        try:
            if not isinstance(servicio, Servicio):
                raise ErrorServicioNoDisponible("El objeto no es un servicio válido.")
            if servicio.id in self._servicios:
                raise ErrorServicioNoDisponible(
                    f"Ya existe un servicio con el ID '{servicio.id}'.")
            self._servicios[servicio.id] = servicio
            logger.info(f"Servicio '{servicio.nombre}' registrado.")
            return servicio
        except ErrorServicioNoDisponible as e:
            logger.error(f"No se pudo registrar servicio: {e}")
            return None

    def obtener_servicio(self, id_servicio):
        """Retorna el servicio o lanza excepción si no existe."""
        if id_servicio not in self._servicios:
            raise ErrorServicioNoDisponible(
                f"No existe servicio con ID '{id_servicio}'.")
        return self._servicios[id_servicio]

    def listar_servicios(self):
        """Retorna la lista de todos los servicios registrados."""
        return list(self._servicios.values())

    # ── Gestión de reservas ───────────────────────────────────────────────────

    def crear_reserva(self, id_reserva, id_cliente, id_servicio,
                      duracion_horas, **kwargs):
        """Crea una reserva. Si hay error retorna None y el sistema sigue."""
        try:
            if id_reserva in self._reservas:
                raise ErrorReservaInvalida(
                    f"Ya existe una reserva con el ID '{id_reserva}'.")
            cliente  = self.obtener_cliente(id_cliente)
            servicio = self.obtener_servicio(id_servicio)
            reserva  = Reserva(id_reserva, cliente, servicio, duracion_horas, **kwargs)
            self._reservas[id_reserva] = reserva
            return reserva
        except (ErrorReservaInvalida, ErrorClienteInvalido,
                ErrorServicioNoDisponible) as e:
            logger.error(f"No se pudo crear reserva '{id_reserva}': {e}")
            return None

    def listar_reservas(self):
        """Retorna la lista de todas las reservas registradas."""
        return list(self._reservas.values())


# =============================================================================
# INTERFAZ GRÁFICA CON TKINTER
# Múltiples componentes: pestañas, tablas, formularios y panel de logs
# Los textos visibles en la interfaz están en inglés según los requisitos
# =============================================================================

class InterfazSistemaFJ:
    """
    Interfaz gráfica completa del sistema.
    Componentes implementados:
      - Pestaña Clients:  registro y listado de clientes
      - Pestaña Services: registro y listado de servicios
      - Pestaña Reservations: creación, confirmación, cancelación y procesamiento
      - Pestaña Logs: visualización en tiempo real del archivo de logs
    """

    # Paleta de colores del sistema
    C_DARK   = "#1a1a2e"
    C_BLUE   = "#1f4e79"
    C_MID    = "#2e75b6"
    C_LIGHT  = "#ebf3fb"
    C_WHITE  = "#ffffff"
    C_GREEN  = "#1e7145"
    C_RED    = "#c00000"
    C_GRAY   = "#f2f2f2"

    def __init__(self, raiz):
        # Guardo la referencia a la ventana principal
        self.raiz   = raiz
        self.gestor = GestorSistema("Software FJ")

        # Configuro la ventana principal
        self.raiz.title("Software FJ — Sistema Integral de Gestión")
        self.raiz.geometry("1050x680")
        self.raiz.configure(bg=self.C_DARK)
        self.raiz.resizable(True, True)

        self._construir_interfaz()
        self._cargar_datos_demo()

    def _construir_interfaz(self):
        """Construye todos los componentes visuales de la interfaz."""

        # ── Barra de título ────────────────────────────────────────────────
        titulo = tk.Frame(self.raiz, bg=self.C_BLUE, pady=10)
        titulo.pack(fill="x")
        tk.Label(titulo, text="SOFTWARE FJ", font=("Arial", 20, "bold"),
                 bg=self.C_BLUE, fg=self.C_WHITE).pack(side="left", padx=20)
        tk.Label(titulo, text="Sistema Integral de Gestión de Clientes, Servicios y Reservas",
                 font=("Arial", 11), bg=self.C_BLUE, fg="#9dc3e6").pack(side="left")

        # ── Contenedor de pestañas ─────────────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook",       background=self.C_DARK,   borderwidth=0)
        style.configure("TNotebook.Tab",   background=self.C_BLUE,   foreground=self.C_WHITE,
                        padding=[14, 6],   font=("Arial", 10, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", self.C_MID)],
                  foreground=[("selected", self.C_WHITE)])

        self.notebook = ttk.Notebook(self.raiz)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=8)

        # Creo las cuatro pestañas del sistema
        self._crear_pestana_clientes()
        self._crear_pestana_servicios()
        self._crear_pestana_reservas()
        self._crear_pestana_logs()

    # ── PESTAÑA 1: CLIENTES ───────────────────────────────────────────────────

    def _crear_pestana_clientes(self):
        """Construye la pestaña de gestión de clientes."""
        frame = tk.Frame(self.notebook, bg=self.C_GRAY)
        self.notebook.add(frame, text="  👤 Clients  ")

        # Panel izquierdo: formulario de registro
        izq = tk.LabelFrame(frame, text="Register New Client",
                            bg=self.C_WHITE, font=("Arial", 10, "bold"),
                            fg=self.C_BLUE, padx=12, pady=10)
        izq.pack(side="left", fill="y", padx=(10, 5), pady=10)

        # Campos del formulario
        self.c_id     = self._campo(izq, "Client ID *", 0)
        self.c_nombre = self._campo(izq, "Full Name *",  1)
        self.c_email  = self._campo(izq, "Email *",      2)
        self.c_tel    = self._campo(izq, "Phone *",      3)

        tk.Button(izq, text="Register Client", command=self._registrar_cliente,
                  bg=self.C_BLUE, fg=self.C_WHITE, font=("Arial", 10, "bold"),
                  relief="flat", pady=6, cursor="hand2").grid(
                  row=4, column=0, columnspan=2, sticky="ew", pady=12)

        # Panel derecho: tabla de clientes
        der = tk.LabelFrame(frame, text="Registered Clients",
                            bg=self.C_WHITE, font=("Arial", 10, "bold"), fg=self.C_BLUE)
        der.pack(side="right", fill="both", expand=True, padx=(5, 10), pady=10)

        cols = ("ID", "Name", "Email", "Phone")
        self.tabla_clientes = self._crear_tabla(der, cols, (80, 160, 200, 120))

    def _registrar_cliente(self):
        """Lee el formulario y registra el cliente en el sistema."""
        try:
            nombre = self.c_nombre.get().strip()
            id_c   = self.c_id.get().strip()
            email  = self.c_email.get().strip()
            tel    = self.c_tel.get().strip()

            # Valido que ningún campo esté vacío
            if not all([nombre, id_c, email, tel]):
                raise ErrorParametroFaltante("All fields are required.")

            cliente = self.gestor.registrar_cliente(nombre, id_c, email, tel)
            if cliente:
                # Agrego la fila a la tabla si el registro fue exitoso
                self.tabla_clientes.insert("", "end",
                    values=(cliente.id, cliente.nombre, cliente.email, cliente.telefono))
                self._limpiar([self.c_id, self.c_nombre, self.c_email, self.c_tel])
                messagebox.showinfo("Success", f"Client '{nombre}' registered successfully.")
            else:
                messagebox.showerror("Error", f"Could not register client. Check the logs.")

        except ErrorParametroFaltante as e:
            messagebox.showerror("Missing Data", str(e))

    # ── PESTAÑA 2: SERVICIOS ──────────────────────────────────────────────────

    def _crear_pestana_servicios(self):
        """Construye la pestaña de gestión de servicios."""
        frame = tk.Frame(self.notebook, bg=self.C_GRAY)
        self.notebook.add(frame, text="  🏢 Services  ")

        # Panel izquierdo: formulario de registro
        izq = tk.LabelFrame(frame, text="Register New Service",
                            bg=self.C_WHITE, font=("Arial", 10, "bold"),
                            fg=self.C_BLUE, padx=12, pady=10)
        izq.pack(side="left", fill="y", padx=(10, 5), pady=10)

        self.s_id     = self._campo(izq, "Service ID *",   0)
        self.s_nombre = self._campo(izq, "Name *",         1)
        self.s_precio = self._campo(izq, "Base Price/h *", 2)

        # Selector de tipo de servicio
        tk.Label(izq, text="Service Type *", bg=self.C_WHITE,
                 font=("Arial", 10)).grid(row=3, column=0, sticky="w", pady=4)
        self.s_tipo = tk.StringVar(value="Room")
        tipo_menu = ttk.Combobox(izq, textvariable=self.s_tipo, width=18,
                                 state="readonly",
                                 values=["Room", "Equipment", "Advisory", "VIP Room"])
        tipo_menu.grid(row=3, column=1, pady=4, padx=8)
        tipo_menu.bind("<<ComboboxSelected>>", self._alternar_campos_servicio)

        # Campos adicionales según el tipo
        self.s_extra1_lbl = tk.Label(izq, text="Capacity / Stock / Specialty",
                                     bg=self.C_WHITE, font=("Arial", 10))
        self.s_extra1_lbl.grid(row=4, column=0, sticky="w", pady=4)
        self.s_extra1 = tk.Entry(izq, width=20, font=("Arial", 10), relief="solid", bd=1)
        self.s_extra1.grid(row=4, column=1, pady=4, padx=8)

        self.s_extra2_lbl = tk.Label(izq, text="Level (junior/senior/experto)",
                                     bg=self.C_WHITE, font=("Arial", 10))
        self.s_extra2 = tk.Entry(izq, width=20, font=("Arial", 10), relief="solid", bd=1)

        tk.Button(izq, text="Register Service", command=self._registrar_servicio,
                  bg=self.C_BLUE, fg=self.C_WHITE, font=("Arial", 10, "bold"),
                  relief="flat", pady=6, cursor="hand2").grid(
                  row=6, column=0, columnspan=2, sticky="ew", pady=12)

        # Panel derecho: tabla de servicios
        der = tk.LabelFrame(frame, text="Registered Services",
                            bg=self.C_WHITE, font=("Arial", 10, "bold"), fg=self.C_BLUE)
        der.pack(side="right", fill="both", expand=True, padx=(5, 10), pady=10)

        cols = ("ID", "Type", "Name", "Price/h", "Status")
        self.tabla_servicios = self._crear_tabla(der, cols, (60, 80, 180, 90, 90))

    def _alternar_campos_servicio(self, evento=None):
        """Muestra u oculta campos según el tipo de servicio seleccionado."""
        tipo = self.s_tipo.get()
        if tipo == "Advisory":
            # Para asesoría necesito especialidad y nivel
            self.s_extra1_lbl.config(text="Specialty *")
            self.s_extra2_lbl.grid(row=5, column=0, sticky="w", pady=4)
            self.s_extra2.grid(row=5, column=1, pady=4, padx=8)
        else:
            # Para sala y equipo solo necesito capacidad o stock
            self.s_extra1_lbl.config(
                text="Capacity *" if tipo in ["Room", "VIP Room"] else "Stock *")
            self.s_extra2_lbl.grid_remove()
            self.s_extra2.grid_remove()

    def _registrar_servicio(self):
        """Lee el formulario y registra el servicio en el sistema."""
        try:
            id_s   = self.s_id.get().strip()
            nombre = self.s_nombre.get().strip()
            precio = self.s_precio.get().strip()
            tipo   = self.s_tipo.get()
            extra1 = self.s_extra1.get().strip()

            if not all([id_s, nombre, precio, extra1]):
                raise ErrorParametroFaltante("All fields are required.")

            precio_f = float(precio)

            # Creo el tipo de servicio correspondiente
            if tipo == "Room":
                srv = ReservaSala(id_s, nombre, precio_f, extra1)
            elif tipo == "Equipment":
                srv = AlquilerEquipo(id_s, nombre, precio_f, "Equipment", extra1)
            elif tipo == "Advisory":
                nivel = self.s_extra2.get().strip()
                if not nivel:
                    raise ErrorParametroFaltante("Level is required for Advisory.")
                srv = AsesoriaEspecializada(id_s, nombre, precio_f, extra1, nivel)
            elif tipo == "VIP Room":
                srv = ServicioVIP(id_s, nombre, precio_f, extra1)

            resultado = self.gestor.registrar_servicio(srv)
            if resultado:
                estado = "Available" if srv.disponible else "Unavailable"
                self.tabla_servicios.insert("", "end",
                    values=(srv.id, tipo, srv.nombre,
                            f"${srv.precio_base:,.0f}", estado))
                self._limpiar([self.s_id, self.s_nombre, self.s_precio,
                               self.s_extra1, self.s_extra2])
                messagebox.showinfo("Success", f"Service '{nombre}' registered.")
            else:
                messagebox.showerror("Error", "Could not register service. Check logs.")

        except ErrorParametroFaltante as e:
            messagebox.showerror("Missing Data", str(e))
        except (ErrorServicioNoDisponible, ValueError) as e:
            messagebox.showerror("Invalid Data", str(e))

    # ── PESTAÑA 3: RESERVAS ───────────────────────────────────────────────────

    def _crear_pestana_reservas(self):
        """Construye la pestaña de gestión de reservas."""
        frame = tk.Frame(self.notebook, bg=self.C_GRAY)
        self.notebook.add(frame, text="  📋 Reservations  ")

        # Panel superior: formulario de nueva reserva
        sup = tk.LabelFrame(frame, text="New Reservation",
                            bg=self.C_WHITE, font=("Arial", 10, "bold"),
                            fg=self.C_BLUE, padx=12, pady=8)
        sup.pack(fill="x", padx=10, pady=(10, 4))

        # Fila de campos
        campos = [
            ("Reservation ID *", "r_id"),
            ("Client ID *", "r_cliente"),
            ("Service ID *", "r_servicio"),
            ("Hours *", "r_horas"),
        ]
        self.r_entradas = {}
        for i, (label, key) in enumerate(campos):
            tk.Label(sup, text=label, bg=self.C_WHITE,
                     font=("Arial", 9)).grid(row=0, column=i*2, sticky="w", padx=6)
            e = tk.Entry(sup, width=14, font=("Arial", 10), relief="solid", bd=1)
            e.grid(row=1, column=i*2, padx=6, pady=4)
            self.r_entradas[key] = e

        # Botones de acción
        btns = [
            ("Create",  self._crear_reserva,    self.C_BLUE),
            ("Confirm", self._confirmar_reserva, self.C_GREEN),
            ("Cancel",  self._cancelar_reserva,  self.C_RED),
            ("Process", self._procesar_reserva,  "#7030a0"),
        ]
        for i, (texto, cmd, color) in enumerate(btns):
            tk.Button(sup, text=texto, command=cmd, bg=color, fg=self.C_WHITE,
                      font=("Arial", 9, "bold"), relief="flat", padx=10,
                      cursor="hand2").grid(row=1, column=8+i, padx=4, pady=4)

        # Panel inferior: tabla de reservas
        inf = tk.LabelFrame(frame, text="Reservations List",
                            bg=self.C_WHITE, font=("Arial", 10, "bold"), fg=self.C_BLUE)
        inf.pack(fill="both", expand=True, padx=10, pady=(4, 10))

        cols = ("ID", "Client", "Service", "Hours", "Cost", "Status")
        self.tabla_reservas = self._crear_tabla(inf, cols, (70, 150, 160, 60, 90, 100))

    def _crear_reserva(self):
        """Crea una nueva reserva con los datos del formulario."""
        try:
            id_r     = self.r_entradas["r_id"].get().strip()
            id_c     = self.r_entradas["r_cliente"].get().strip()
            id_s     = self.r_entradas["r_servicio"].get().strip()
            horas    = self.r_entradas["r_horas"].get().strip()

            if not all([id_r, id_c, id_s, horas]):
                raise ErrorParametroFaltante("All fields are required.")

            reserva = self.gestor.crear_reserva(id_r, id_c, id_s, float(horas))
            if reserva:
                self.tabla_reservas.insert("", "end",
                    values=(reserva.id, reserva.cliente.nombre,
                            reserva.servicio.nombre,
                            horas, "Pending", "PENDING"))
                for e in self.r_entradas.values():
                    e.delete(0, "end")
                messagebox.showinfo("Success", f"Reservation '{id_r}' created.")
            else:
                messagebox.showerror("Error", "Could not create reservation. Check logs.")

        except ErrorParametroFaltante as e:
            messagebox.showerror("Missing Data", str(e))
        except ValueError:
            messagebox.showerror("Invalid Data", "Hours must be a number.")

    def _accion_reserva(self, accion):
        """
        Método auxiliar que ejecuta una acción sobre la reserva seleccionada.
        Evita duplicar código para confirmar, cancelar y procesar.
        """
        seleccion = self.tabla_reservas.selection()
        if not seleccion:
            messagebox.showwarning("Warning", "Please select a reservation first.")
            return
        item = self.tabla_reservas.item(seleccion[0])
        return item["values"][0], seleccion[0]

    def _confirmar_reserva(self):
        """Confirma la reserva seleccionada en la tabla."""
        resultado = self._accion_reserva("confirm")
        if not resultado:
            return
        id_r, item_id = resultado
        try:
            reserva = self.gestor.obtener_servicio.__self__._reservas.get(str(id_r))
            if not reserva:
                reserva = next((r for r in self.gestor.listar_reservas()
                                if r.id == str(id_r)), None)
            if reserva:
                reserva.confirmar()
                self.tabla_reservas.item(item_id, values=(
                    reserva.id, reserva.cliente.nombre, reserva.servicio.nombre,
                    reserva._duracion_horas,
                    f"${reserva.costo:,.2f}", "CONFIRMED"))
                messagebox.showinfo("Confirmed",
                    f"Reservation '{id_r}' confirmed. Cost: ${reserva.costo:,.2f}")
        except ErrorReservaInvalida as e:
            messagebox.showerror("Error", str(e))
        except ErrorOperacionNoPermitida as e:
            messagebox.showerror("Not Allowed", str(e))

    def _cancelar_reserva(self):
        """Cancela la reserva seleccionada en la tabla."""
        resultado = self._accion_reserva("cancel")
        if not resultado:
            return
        id_r, item_id = resultado
        try:
            reserva = next((r for r in self.gestor.listar_reservas()
                            if r.id == str(id_r)), None)
            if reserva:
                reserva.cancelar("Cancelled from interface")
                vals = list(self.tabla_reservas.item(item_id)["values"])
                vals[5] = "CANCELLED"
                self.tabla_reservas.item(item_id, values=vals)
                messagebox.showinfo("Cancelled", f"Reservation '{id_r}' cancelled.")
        except ErrorOperacionNoPermitida as e:
            messagebox.showerror("Not Allowed", str(e))

    def _procesar_reserva(self):
        """Procesa (marca como ejecutada) la reserva seleccionada."""
        resultado = self._accion_reserva("process")
        if not resultado:
            return
        id_r, item_id = resultado
        try:
            reserva = next((r for r in self.gestor.listar_reservas()
                            if r.id == str(id_r)), None)
            if reserva:
                reserva.procesar()
                vals = list(self.tabla_reservas.item(item_id)["values"])
                vals[5] = "PROCESSED"
                self.tabla_reservas.item(item_id, values=vals)
                messagebox.showinfo("Processed", f"Reservation '{id_r}' processed.")
        except ErrorOperacionNoPermitida as e:
            messagebox.showerror("Not Allowed", str(e))

    # ── PESTAÑA 4: LOGS ────────────────────────────────────────────────────────

    def _crear_pestana_logs(self):
        """Construye la pestaña de visualización de logs en tiempo real."""
        frame = tk.Frame(self.notebook, bg=self.C_GRAY)
        self.notebook.add(frame, text="  📄 Logs  ")

        # Barra de botones
        barra = tk.Frame(frame, bg=self.C_GRAY)
        barra.pack(fill="x", padx=10, pady=(8, 4))
        tk.Button(barra, text="🔄 Refresh Logs", command=self._cargar_logs,
                  bg=self.C_MID, fg=self.C_WHITE, font=("Arial", 9, "bold"),
                  relief="flat", padx=10, pady=4, cursor="hand2").pack(side="left")
        tk.Button(barra, text="🗑 Clear View", command=self._limpiar_logs,
                  bg=self.C_RED, fg=self.C_WHITE, font=("Arial", 9, "bold"),
                  relief="flat", padx=10, pady=4, cursor="hand2").pack(side="left", padx=8)
        tk.Label(barra, text="Real-time log viewer  |  logs/sistema_fj.log",
                 bg=self.C_GRAY, font=("Arial", 9), fg=self.C_BLUE).pack(side="right")

        # Área de texto con scrollbar para mostrar los logs
        contenedor = tk.Frame(frame, bg=self.C_DARK)
        contenedor.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        scrollbar = tk.Scrollbar(contenedor)
        scrollbar.pack(side="right", fill="y")

        self.txt_logs = tk.Text(contenedor, font=("Courier New", 9),
                                bg="#0d1117", fg="#c9d1d9",
                                yscrollcommand=scrollbar.set,
                                state="disabled", padx=10, pady=8)
        self.txt_logs.pack(fill="both", expand=True)
        scrollbar.config(command=self.txt_logs.yview)

        # Configuro colores para diferentes niveles de log
        self.txt_logs.tag_config("INFO",    foreground="#58a6ff")
        self.txt_logs.tag_config("ERROR",   foreground="#f85149")
        self.txt_logs.tag_config("WARNING", foreground="#e3b341")

        self._cargar_logs()

    def _cargar_logs(self):
        """Lee el archivo de logs y lo muestra en la pestaña."""
        self.txt_logs.config(state="normal")
        self.txt_logs.delete("1.0", "end")
        try:
            with open("logs/sistema_fj.log", "r", encoding="utf-8") as f:
                for linea in f.readlines():
                    # Coloreo cada línea según su nivel
                    if "[ERROR]" in linea:
                        self.txt_logs.insert("end", linea, "ERROR")
                    elif "[WARNING]" in linea:
                        self.txt_logs.insert("end", linea, "WARNING")
                    else:
                        self.txt_logs.insert("end", linea, "INFO")
            # Desplazo automáticamente hasta el final
            self.txt_logs.see("end")
        except FileNotFoundError:
            self.txt_logs.insert("end", "Log file not found yet.\n", "WARNING")
        self.txt_logs.config(state="disabled")

    def _limpiar_logs(self):
        """Limpia la vista del log (no borra el archivo)."""
        self.txt_logs.config(state="normal")
        self.txt_logs.delete("1.0", "end")
        self.txt_logs.config(state="disabled")

    # ── Helpers de interfaz ───────────────────────────────────────────────────

    def _campo(self, parent, label, fila):
        """Crea un par etiqueta + campo de texto en el grid."""
        tk.Label(parent, text=label, bg=self.C_WHITE,
                 font=("Arial", 10), anchor="w").grid(
                 row=fila*2, column=0, columnspan=2, sticky="w", pady=(6, 0))
        e = tk.Entry(parent, width=22, font=("Arial", 10), relief="solid", bd=1)
        e.grid(row=fila*2+1, column=0, columnspan=2, sticky="ew", pady=(0, 2))
        return e

    def _crear_tabla(self, parent, columnas, anchos):
        """Crea un Treeview estilizado con scrollbar."""
        contenedor = tk.Frame(parent, bg=self.C_WHITE)
        contenedor.pack(fill="both", expand=True, padx=8, pady=8)

        style = ttk.Style()
        style.configure("Treeview",
                        background=self.C_WHITE, fieldbackground=self.C_WHITE,
                        rowheight=26, font=("Arial", 9))
        style.configure("Treeview.Heading",
                        background=self.C_BLUE, foreground=self.C_WHITE,
                        font=("Arial", 9, "bold"))
        style.map("Treeview", background=[("selected", self.C_MID)])

        sb = ttk.Scrollbar(contenedor, orient="vertical")
        sb.pack(side="right", fill="y")

        tabla = ttk.Treeview(contenedor, columns=columnas, show="headings",
                             yscrollcommand=sb.set)
        for col, ancho in zip(columnas, anchos):
            tabla.heading(col, text=col)
            tabla.column(col, width=ancho, anchor="center")
        tabla.pack(fill="both", expand=True)
        sb.config(command=tabla.yview)
        return tabla

    def _limpiar(self, campos):
        """Vacía una lista de campos de entrada."""
        for campo in campos:
            campo.delete(0, "end")

    def _cargar_datos_demo(self):
        """
        Carga datos de demostración al iniciar la interfaz.
        Simula las 10 operaciones requeridas por el ejercicio.
        """
        logger.info("="*60)
        logger.info("INICIANDO SIMULACIÓN DE 10 OPERACIONES")
        logger.info("="*60)

        # ── Operación 1: Clientes válidos ─────────────────────────────────
        clientes_validos = [
            ("Ana Torres",   "C001", "ana.torres@softwarefj.com",   "3001234567"),
            ("Luis Pérez",   "C002", "luis.perez@softwarefj.com",   "3107654321"),
            ("María García", "C003", "maria.garcia@softwarefj.com", "3209876543"),
        ]
        for datos in clientes_validos:
            c = self.gestor.registrar_cliente(*datos)
            if c:
                self.tabla_clientes.insert("", "end",
                    values=(c.id, c.nombre, c.email, c.telefono))

        # ── Operación 2: Clientes con datos inválidos ─────────────────────
        self.gestor.registrar_cliente("Pedro Mal",  "C004", "email_sin_arroba", "123")
        self.gestor.registrar_cliente("",           "C005", "vacio@email.com",  "3001111111")

        # ── Operación 3: Servicios válidos ────────────────────────────────
        servicios = [
            ReservaSala("S001", "Sala Innovación",    80_000, 20),
            AlquilerEquipo("S002", "Laptop HP Pro",   15_000, "Laptop", 10),
            AsesoriaEspecializada("S003", "Cloud FJ", 120_000, "Cloud", "senior"),
            ServicioVIP("S004", "Sala VIP Premium",   150_000, 8),
            AlquilerEquipo("S005", "Cámara Sony 4K",  30_000, "Camera", 3),
        ]
        tipos = ["Room", "Equipment", "Advisory", "VIP Room", "Equipment"]
        for srv, tipo in zip(servicios, tipos):
            resultado = self.gestor.registrar_servicio(srv)
            if resultado:
                estado = "Available" if srv.disponible else "Unavailable"
                self.tabla_servicios.insert("", "end",
                    values=(srv.id, tipo, srv.nombre,
                            f"${srv.precio_base:,.0f}", estado))

        # Agrego bonificación a la sala VIP para demostrar la herencia múltiple
        servicios[3].agregar_bonificacion("VIP Client Discount", 50_000)

        # ── Operación 4: Servicio con parámetros inválidos ────────────────
        try:
            ReservaSala("S999", "Inválida", -500, 10)
        except ErrorServicioNoDisponible:
            pass
        try:
            AsesoriaEspecializada("S998", "Mala", 100_000, "TI", "dios")
        except ErrorServicioNoDisponible:
            pass

        # ── Operación 5: Reservas válidas y confirmadas ───────────────────
        reservas_demo = [
            ("R001", "C001", "S001", 3, {"asistentes": 10, "con_equipos": True}),
            ("R002", "C002", "S002", 8, {"cantidad": 2, "seguro": True}),
            ("R003", "C003", "S003", 2, {"con_informe": True}),
            ("R004", "C001", "S004", 4, {}),
        ]
        for id_r, id_c, id_s, horas, kwargs in reservas_demo:
            r = self.gestor.crear_reserva(id_r, id_c, id_s, horas, **kwargs)
            if r:
                try:
                    r.confirmar()
                    self.tabla_reservas.insert("", "end",
                        values=(r.id, r.cliente.nombre, r.servicio.nombre,
                                horas, f"${r.costo:,.2f}", "CONFIRMED"))
                except ErrorReservaInvalida:
                    self.tabla_reservas.insert("", "end",
                        values=(r.id, r.cliente.nombre, r.servicio.nombre,
                                horas, "Error", "FAILED"))

        # ── Operación 6: Reserva con duración inválida ────────────────────
        r6 = self.gestor.crear_reserva("R005", "C001", "S001", 99)
        if r6:
            try:
                r6.confirmar()
            except ErrorReservaInvalida:
                self.tabla_reservas.insert("", "end",
                    values=("R005", "Ana Torres", "Sala Innovación",
                            99, "Invalid", "FAILED"))

        # ── Operación 7: Servicio desactivado (encadenamiento) ────────────
        servicios[0].desactivar()
        r7 = self.gestor.crear_reserva("R006", "C002", "S001", 2)
        if r7:
            try:
                r7.confirmar()
            except ErrorReservaInvalida as e:
                logger.info(f"Encadenamiento demostrado: {e} | Causa: {e.__cause__}")
                self.tabla_reservas.insert("", "end",
                    values=("R006", "Luis Pérez", "Sala Innovación",
                            2, "Unavailable", "FAILED"))
        servicios[0].activar()

        # ── Operación 8: Cancelación válida e intento de doble cancelación
        r_cancel = self.gestor.crear_reserva("R007", "C003", "S002", 4)
        if r_cancel:
            r_cancel.confirmar()
            r_cancel.cancelar("Client request")
            try:
                r_cancel.cancelar("Second attempt")
            except ErrorOperacionNoPermitida:
                pass
            self.tabla_reservas.insert("", "end",
                values=("R007", "María García", "Laptop HP Pro",
                        4, f"${r_cancel.costo:,.2f}", "CANCELLED"))

        # ── Operación 9: Procesamiento exitoso ────────────────────────────
        r_proc = self.gestor.crear_reserva("R008", "C001", "S003", 3,
                                           con_informe=True, urgente=True)
        if r_proc:
            r_proc.confirmar()
            r_proc.procesar()
            self.tabla_reservas.insert("", "end",
                values=("R008", "Ana Torres", "Cloud FJ",
                        3, f"${r_proc.costo:,.2f}", "PROCESSED"))

        # ── Operación 10: IDs inexistentes ────────────────────────────────
        self.gestor.crear_reserva("R009", "C999", "S001", 2)  # Cliente no existe
        self.gestor.crear_reserva("R010", "C001", "S999", 2)  # Servicio no existe

        logger.info("="*60)
        logger.info("SIMULACIÓN DE 10 OPERACIONES COMPLETADA")
        logger.info("="*60)

        # Actualizo la pestaña de logs con todos los eventos generados
        self._cargar_logs()


# =============================================================================
# PUNTO DE ENTRADA DEL PROGRAMA
# =============================================================================

if __name__ == "__main__":
    raiz = tk.Tk()
    app  = InterfazSistemaFJ(raiz)
    raiz.mainloop()
