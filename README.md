# Sistema Integral de Gestión — Software FJ

**Asignatura:** Programación Orientada a Objetos  
**Fase:** 4 — Manejo de Excepciones  
**Lenguaje:** Python 3.x + Tkinter  

## Descripción
Sistema de gestión de clientes, servicios y reservas para la empresa Software FJ.
Implementa herencia, polimorfismo, herencia múltiple y manejo avanzado de excepciones.

## Arquitectura
- `EntidadSistema` → clase abstracta base
- `Servicio` → clase abstracta intermedia  
- `ReservaSala`, `AlquilerEquipo`, `AsesoriaEspecializada` → herencia simple
- `ServicioVIP` → herencia múltiple (ReservaSala + Bonificable)
- `Reserva` → ciclo de vida completo con excepciones
- `GestorSistema` → orquestador central
- `InterfazSistemaFJ` → GUI con 4 pestañas en Tkinter

## Cómo ejecutar
```bash
python sistema_fj_final.py
```

## Excepciones implementadas
7 excepciones personalizadas + try/except/else/finally + encadenamiento con `raise from`

## Logs
Los eventos se registran automáticamente en `logs/sistema_fj.log`
