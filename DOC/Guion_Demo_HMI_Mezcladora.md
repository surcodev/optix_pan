# Guion de Demostración — HMI Mezcladora Marion

> Documento de apoyo para presentar la aplicación HMI (FactoryTalk Optix) en reunión.
> Receta usada como ejemplo durante toda la demo: **BPE-M-18-C-4** (Mezcla con Manteca, 18 min, con Chopper 4 min).

---

## ⚠️ Antes de empezar (checklist técnico — no se dice en voz alta)

| Punto | Verificación |
|---|---|
| **Base de datos** | Para mostrar **SQL Server externo** se debe ejecutar desde la rama **`main`** (ODBC, DSN `FlexDSN`, base `optix`). La rama `sqlite-local` usa un archivo SQLite local y **no** conecta a servidor externo. |
| DSN ODBC | Confirmar que el DSN `FlexDSN` existe y apunta al servidor SQL Server correcto (y que el servidor está en línea). |
| Servidor arriba | Si SQL Server está caído, al iniciar aparece la pantalla roja **"Sin conexión"** que bloquea toda la UI (monitor cada 5 s). Útil mostrarlo a propósito, pero tenerlo controlado. |
| Datos de histórico | Tener la demo corriendo un rato antes para que `Tendencias` e `Historial` tengan curvas que mostrar. |
| Usuarios | `admin` / `admin` (Administradores) y `operario` / `operario` (Operarios). Se crean solos al arrancar. |
| Navegador | Tener a mano un navegador apuntando a `https://<IP-del-equipo>:8443` (HTTP en el puerto 8443). |
| Receta activa | `BPE-M-18-C-4` se reaplica como receta activa al arrancar. Verificar que esté seleccionada. |

**Duración estimada total:** 15–20 min.

---

## 0. Introducción (1 min)

**Qué decir:**
- Esta es la interfaz de operación (HMI) de la mezcladora Marion, desarrollada en FactoryTalk Optix.
- Objetivo: gestionar recetas de mezcla, operar el proceso, ver el estado en vivo, consultar el histórico y atender alarmas.
- Hoy veremos: **acceso web**, **conexión a base de datos SQL Server externa**, y todas las funcionalidades usando como ejemplo la receta **BPE-M-18-C-4**.

---

## 1. Acceso a la aplicación por la Web (2 min)

**Qué hacer:**
1. Abrir el navegador en `https://<IP>:8443`.
2. Mostrar que carga **la misma interfaz** que corre de forma nativa en el equipo (mismo `MainWindow`, 1280×800).
3. La aplicación arranca como **Anónimo**: aparece la pantalla de **Login** cubriendo toda la ventana.
4. Ingresar como **`admin` / `admin`**.
5. Señalar arriba a la derecha: el **nombre de usuario y el rol** (Turno) aparecen en la cabecera.

**Qué decir / puntos clave:**
- No requiere instalar nada en el cliente: solo un navegador. Mismo servidor sirve la versión nativa y la web.
- Existe también una variante para pantalla de **7"** (800×480) para paneles pequeños.
- **Roles:** el `admin` puede crear/editar/eliminar/importar recetas; el `operario` solo consulta y opera (se le ocultan los botones de edición). *(Opcional: cerrar sesión con el botón "Salir" del menú lateral e ingresar como `operario` para mostrar que los botones de recetas desaparecen; luego volver a `admin`.)*

---

## 2. Conexión con base de datos externa SQL Server (2 min)

**Qué hacer:**
1. Mientras la aplicación opera normalmente, explicar que **todas las recetas, tendencias, alarmas e historial se guardan en una base de datos SQL Server externa** (ODBC, DSN `FlexDSN`, base `optix`).
2. *(Opcional, demostración de robustez)* Detener el servicio SQL Server o desconectar la red un momento: a los pocos segundos aparece la pantalla roja **"Sin conexión"** que bloquea la UI. Reconectar y pulsar **"Reintentar"** → la aplicación se recupera sola.

**Qué decir / puntos clave:**
- Un **monitor de base de datos** verifica la conexión **cada 5 segundos** en segundo plano, sin bloquear la interfaz.
- Si el servidor cae, la aplicación lo detecta, avisa al operador y evita que se opere a ciegas.
- La base externa permite que **los datos sean compartidos y consultables** desde otros sistemas (la misma receta y los mismos históricos para todas las sesiones, nativa y web).

---

## 3. Sección Principal — operación del proceso (4–5 min)

> Aquí se "corre" la receta **BPE-M-18-C-4** sobre el simulador del proceso.

**Qué hacer:**
1. Ir a **Principal** en el menú lateral. Es el mímico (sinóptico) de la mezcladora.
2. Señalar que la receta activa es **BPE-M-18-C-4** y recordar sus características:
   - Mezcla total: **18 min** · Categoría: **Manteca**
   - Tamizado con **confirmación del operador** (NoTam)
   - **Chopper** encendido parte del ciclo
3. Ejecutar el ciclo paso a paso con los botones del mímico:

| Paso | Botón | Qué mostrar |
|---|---|---|
| Inicio | **Iniciar Tamizado** | El proceso pasa de *Reposo* a *Tamizado*. Señalar válvulas/señales animándose en el mímico. |
| Carga | **Confirmar Carga** | Aparece la **cuenta regresiva** y el botón de confirmación (solo mientras se pide confirmación). Al confirmar pasa a *Carga Completa*. |
| Mezcla | **Iniciar Mezclado** | Arranca la mezcla de 18 min. Mostrar el **Chopper** activándose en su tramo. |
| Fin mezcla | *(automático)* | Al terminar pasa a *Mezcla Fin*. |
| Descarga | **Iniciar Descarga** | Descarga del producto. |
| Reinicio | **Detener** / **Reiniciar Demo** | Devuelve el proceso a Reposo para repetir. |

**Qué decir / puntos clave:**
- El mímico refleja **en tiempo real** el estado del proceso: fase actual, válvulas, señales digitales, producción.
- En esta demo un **simulador** reproduce el ciclo; en planta real estos valores vendrían directamente del **PLC** (solo se cambia el simulador por los enlaces a tags del PLC).
- Para acelerar la demostración el tiempo va escalado (velocidad de demo), salvo las limpiezas que van en tiempo real.
- Se puede detener el proceso en cualquier momento.

---

## 4. Recetas — crear, editar, eliminar (4 min)

**Qué hacer:**
1. Ir a **Recetas** en el menú lateral. Mostrar la lista de recetas (vienen de la base de datos).
2. Seleccionar **BPE-M-18-C-4** y pulsar **Usar** → explicar que esa pasa a ser la receta activa del proceso.

**Crear:**
3. Pulsar **Crear**. Se abre el formulario.
4. Ingresar un código nuevo (ej. `DEMO-REUNION-1`), nombre y los parámetros (tiempos de carga, mezcla, tamizado, chopper, descarga).
5. Señalar que los campos numéricos son cajas de texto: acepta **coma o punto** decimal, valida rangos; valores fuera de rango se rechazan al guardar.
6. **Guardar** → la receta queda en la base de datos y aparece en la lista.

**Editar:**
7. Seleccionar una receta y pulsar **Editar**. Cambiar un parámetro (ej. subir el tiempo de mezcla).
8. *(Opcional, potente)* Cambiar el **código** de la receta → al guardar la **renombra**: crea la nueva, borra la antigua, y queda registrado en el historial.
9. **Guardar**.

**Eliminar:**
10. Seleccionar la receta de prueba y pulsar **Eliminar**. Señalar que pide **confirmación** (segundo clic confirma).

**Qué decir / puntos clave:**
- Cada acción sobre recetas (crear, editar, renombrar, eliminar, importar) queda registrada en un **Historial de Recetas**.
- *(Opcional)* **Importar recetas**: el `admin` puede importar un lote desde un archivo (Excel/CSV). En la vista web se sube un **CSV**; en el equipo nativo se elige un **Excel** desde el diálogo de Windows.
- El `operario` **no ve** estos botones: solo puede usar/consultar recetas.

---

## 5. Tendencias en vivo (2 min)

**Qué hacer:**
1. Ir a **Tendencias** en el menú lateral.
2. Mientras el proceso corre (volver a lanzar el ciclo en Principal si hace falta), mostrar cómo las curvas se **actualizan en vivo** siguiendo el proceso.

**Qué decir / puntos clave:**
- Vista **en tiempo real** (modo seguimiento): el gráfico avanza solo mostrando las señales del proceso.
- Dos grupos de señales: variables analógicas (ej. 0–30) y señales digitales/estado del equipo (0–5), separadas en carriles para leerlas mejor.
- Ideal para **ver el comportamiento del proceso en el momento**; para análisis posterior está el Historial.

---

## 6. Historial — consulta, descarga de datos y exportación de gráficas (3 min)

**Qué hacer:**
1. Ir a **Historial** en el menú lateral.
2. Abrir el **calendario** y elegir un **intervalo** (hasta 24 h) donde haya datos.
3. Mostrar que se cargan: **dos gráficas de tendencia** del periodo + una **tabla (grilla)** con los registros.
4. Pulsar **Exportar a Excel** → se genera un archivo `.xlsx` con los datos del intervalo.
   - En la web se **descarga** por el navegador; en el equipo nativo se guarda en la carpeta **Descargas** de Windows.
5. Pulsar **PDF** → genera un **PDF A4 de una página** con las dos gráficas, una sobre otra.

**Qué decir / puntos clave:**
- El histórico guarda hasta ~24 h de proceso (registro a 1 s).
- Permite **auditar y analizar** lotes pasados: qué pasó, cuándo, con qué receta.
- Exportación lista para **compartir o archivar**: Excel para datos crudos, PDF para reporte visual.
- Las horas mostradas son **hora local**.

---

## 7. Alarmas (2 min)

**Qué hacer:**
1. Ir a **Alarmas** en el menú lateral.
2. Mostrar la grilla de alarmas: descripción, estado y **fecha/hora local** de cada evento.
3. Si hay una alarma activa, señalar su indicador visual (ícono/color).

**Qué decir / puntos clave:**
- Las alarmas se registran en la base de datos (quedan en el histórico de alarmas).
- Permiten al operador **reaccionar a condiciones anómalas** del proceso.
- La hora se muestra en **hora local** para evitar confusiones de zona horaria.

---

## 8. Cierre (1 min)

**Resumen para la reunión:**
- ✅ Acceso **web** sin instalación, con **login y roles** (admin / operario).
- ✅ Datos centralizados en **SQL Server externo**, con **monitor de conexión** automático.
- ✅ Gestión completa de **recetas**: crear, editar, renombrar, eliminar, importar — con historial.
- ✅ **Operación** del proceso desde el mímico (Principal), lista para conectar al **PLC** real.
- ✅ **Tendencias en vivo** + **Historial** con exportación a **Excel y PDF**.
- ✅ **Alarmas** registradas y con marca de tiempo local.

**Frase de cierre sugerida:**
> "En resumen: una sola aplicación, accesible desde web o panel, que centraliza recetas, operación, histórico y alarmas sobre una base de datos SQL Server, lista para integrarse con el PLC de la mezcladora."

---

### Anexo — Parámetros de la receta de ejemplo BPE-M-18-C-4

| Parámetro | Valor |
|---|---|
| Nombre | Mezcla con Manteca 18 min con Chopper 4 min |
| Categoría | Manteca |
| Tiempo total de mezcla | 18 min |
| Tamizado (NoTam) — inicio | 4 min |
| Tamizado (NoTam) — confirmación | 7 min 55 s |
| Chopper — desde | 8 min |
| Chopper — tiempo de uso | 4 min |
| Descarga — tiempo mínimo | 2 min |
