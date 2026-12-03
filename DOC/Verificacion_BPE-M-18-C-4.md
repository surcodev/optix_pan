# Verificación de proceso — Receta BPE-M-18-C-4

Guía de lo que **debería** pasar en la app Optix al correr esta receta, para comparar contra el comportamiento real. Derivado de `SimuladorProceso.cs` y `RecetasDemo.cs`.

> **Nota de tiempos:** todos los tiempos son **minutos de proceso**. Si `VelocidadSim = 30` (modo demo), dividir el tiempo real entre 30 (ej. 5 min proceso → 10 s real). Si `VelocidadSim = 1` (modo real), es tiempo real. La limpieza VS1 siempre corre en tiempo real.

---

## Parámetros de la receta

| Parámetro | Valor | Significado |
|---|---|---|
| NombreReceta | "Mezcla con Manteca 18 min con Chopper 4 min" | — |
| Carga_HabilitarM2 | true | M2 ayuda en la carga |
| Carga_TiempoSeg | 15 s | M2 encendido los primeros 15 s del tamizado |
| Carga_ModoOperador | false | M2 por tiempo, no manual |
| Mezcla_TiempoTotalMin | 18 min | duración total del mezclado |
| NoTam_Categoria | 1 = **Manteca** | ingrediente no tamizado a cargar |
| NoTam_MinInicio | 4:00 | cuándo pedir la carga de manteca |
| NoTam_MinConfirmacion | 7:55 | límite para confirmar (si no, alarma) |
| NoTam_MinFinCronometro | 0:00 | 0 = el cronómetro NO se pausa |
| Chopper_MinEncendido | 8:00 | cuándo arrancan M3/M4 |
| Chopper_MinutosUso | 4:00 | cuánto corren los choppers |
| Descarga_TiempoMinMin | 2:00 | tiempo mínimo de descarga |

---

## Fase 0 — Reposo (inicio)

- [ ] EstadoTxt = **"En reposo"**
- [ ] Mensaje = "Listo. Pulse Tamizado para iniciar un batch."
- [ ] Nivel = 0, NivelIBC = 0
- [ ] Motores OFF: M1, M2, M3, M4, V1, VS1. SC1 OFF.
- [ ] Botón **Tamizado** habilitado (PuedeTamizar = true)
- [ ] CicloActivo = false
- [ ] Label de receta activa = **"BPE-M-18-C-4"** (RecetasDemo la reaplica al arranque)
- [ ] CategoriaTxt = "Manteca"
- [ ] Header: hora/fecha corriendo (~1 s)

---

## Fase 1 — Tamizado (pulsar **Tamizado**)

- [ ] EstadoTxt = **"Tamizado"**
- [ ] Mensaje = "Cargando ingredientes por el tamiz."
- [ ] **M1 ON** durante toda la fase
- [ ] **M2 ON los primeros 15 s**, luego OFF (Carga_TiempoSeg)
- [ ] Paleta anima mientras M2 ON
- [ ] Nivel sube **0 → 90 %** en **5 min**
- [ ] **SC1 pasa a ON** apenas nivel > 3
- [ ] Al llegar a 90 %: M1/M2 OFF → pasa solo a Carga completa
- [ ] CronoCicloTxt empieza a contar

---

## Fase 2 — Carga completa

- [ ] EstadoTxt = **"Carga completa"**
- [ ] Mensaje = "Carga completa. Pulse Mezclado para continuar."
- [ ] Botón **Mezclado** habilitado (PuedeMezclar = true)
- [ ] SC1 sigue ON (nivel 90)
- [ ] Espera acción del operador (no avanza solo)

---

## Fase 3 — Mezclado (pulsar **Mezclado**)

- [ ] EstadoTxt = **"Mezclado"**
- [ ] **M2 ON**, paleta anima
- [ ] CronoM2 cuenta **0 → 18:00**; Progreso 0 → 100 %
- [ ] ObjetivoMezclaTxt = "de 18:00"

### Carga no tamizada (Manteca)

- [ ] En **crono 4:00** → BalizaNaranja ON, PedirConfirmacion = true
- [ ] Mensaje = **"Cargue Manteca y confirme al terminar."**
- [ ] Confirmar con el botón (solo funciona crono ≥ 4:00) → baliza naranja OFF
- [ ] Si NO se confirma y minutosProceso llega a **7:55**:
  - [ ] BalizaRoja ON
  - [ ] Alarma **Alm_NoTamVencida** activa
  - [ ] Mensaje = "Confirme AHORA la carga no tamizada: Manteca."
- [ ] El cronómetro **NO se pausa** (NoTam_MinFinCronometro = 0)

### Choppers

- [ ] En **crono 8:00** → **M3 + M4 ON**
- [ ] Mensaje = "Mezclando con choppers M3 y M4."
- [ ] CronoM3 / CronoM4 cuentan **0 → 4:00**; ObjetivoChopperTxt = "de 04:00"
- [ ] En **crono ~12:00** (chopper cumplió 4 min) → M3/M4 OFF
- [ ] **VS1 ON** unos segundos (limpieza cámara, **tiempo real**, 2–10 s)

### Fin del mezclado

- [ ] crono llega a 18:00 y NoTam confirmada → M2/M3/M4 OFF → Mezcla terminada

### Caso de falla (opcional, si activas SimFallaM2)

- [ ] Proceso PAUSA
- [ ] EstadoTxt = "Falla M2", BalizaRoja ON, Alarma Alm_FallaM2
- [ ] Mensaje = "M2 sin confirmación de encendido. Revise el contacto auxiliar."

---

## Fase 4 — Mezcla terminada

- [ ] EstadoTxt = **"Mezcla terminada"**
- [ ] Botón **Descarga** habilitado (PuedeDescargar = true)
- [ ] Mensaje = "Mezcla terminada. Pulse Descarga." (si SI1 ON)
- [ ] Si SI1 OFF → Mensaje = "Conecte la manguera del IBC (SI1)."
- [ ] Pulsar Descarga sin SI1 → rechazo 10 s, Alarma Alm_BloqueoDescarga

---

## Fase 5 — Descarga (pulsar **Descarga**)

- [ ] EstadoTxt = **"Descarga"**
- [ ] Mensaje = "Descargando al IBC Matcon."
- [ ] **V1 ON**, **BalizaVerde ON**
- [ ] Nivel baja **90 → 0** en **2 min**; NivelIBC sube
- [ ] SC1 pasa a OFF cuando nivel < 3
- [ ] Si se pierde SI1 a mitad → V1 cierra, espera, Alarma Alm_BloqueoDescarga
- [ ] Nivel = 0 → V1 OFF → cierra batch → vuelve a **Reposo**

---

## Producción (al cerrar el batch)

- [ ] Orden activa = **Orden1** (primera con Pendientes > 0)
- [ ] Inicio: Orden1 Terminados = 2 / Pendientes = 4
- [ ] Tras 1 batch: **Orden1 Terminados 2 → 3, Pendientes 4 → 3**

---

## Transversal (todo el ciclo)

- [ ] **CronoCicloTxt**: cuenta total Tamizado → fin Descarga (~25 min proceso)
- [ ] **Tendencias** (vivo): 5 carriles abajo→arriba = T_SI1, T_V1, T_SC1, T_M2, T_M1; saltan con cada señal. Nivel/NivelIBC/cronos en trend analógico
- [ ] **Historial**: RegistroProceso loguea cada 1 s; intervalo recuperable hasta 24 h; export Excel/PDF
- [ ] **Alarmas**: AlarmasActivas / HayAlarmas suben con Alm_* activas; página Alarmas lista las activas
- [ ] **Header**: HoraTxt / FechaTxt refresco ~1 s; Usr / Turno según login
- [ ] CategoriaTxt = "Manteca" toda la corrida

---

## Casos de borde / seguridad (NO parte del ciclo feliz)

- **Bloqueo de Tamizado:** pulsar Tamizado con V1 abierta O SC1 con producto (nivel > 3) → NO arranca, Alm_BloqueoTamizado 10 s, Mensaje = "Tamizado bloqueado: V1 debe estar cerrada y SC1 sin producto." En corrida limpia desde Reposo con tanque vacío **no debería aparecer**.
- **Bloqueo de Descarga:** pulsar Descarga sin SI1 → NO arranca, Alm_BloqueoDescarga 10 s.

---

## Resumen de tiempos (minutos de proceso)

| Hito | Tiempo |
|---|---|
| Tamizado (total) | 5:00 |
| M2 en carga | primeros 0:15 |
| Mezclado (total) | 18:00 |
| → pide Manteca | crono 4:00 |
| → vence confirmación | 7:55 |
| → choppers M3/M4 ON | crono 8:00 |
| → choppers OFF + VS1 | crono ~12:00 |
| Descarga | 2:00 |
| **Ciclo total** | **~25:00** |
