# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A FactoryTalk Optix HMI project (Studio 1.8.1.27, `temp1.optix`) for managing the recipes of a mixer ("batidora"). It is an OPC UA information model serialized as YAML under `Nodes/`, plus C# NetLogic (.NET 8) under `ProjectFiles/NetSolution/`. Node names, UI text and custom code comments are in Spanish. There are no automated tests or linter. Process requirements come from `DOC/PROYECTO.xlsx`; the target look is in the `DOC/*.png` images; user-facing documentation is `DOC/Documentacion_HMI_Mezcladora_Marion.docx`.

## Build, run, logs

There is no system-wide .NET SDK; use the one bundled with Studio. Compile-check NetLogic from PowerShell at the project root:

```powershell
& "C:\Program Files\Rockwell Automation\FactoryTalk Optix\Studio 1.8.1.27\Tools\DotNetSdk\dotnet.exe" build ProjectFiles\NetSolution\temp1.csproj
```

This only checks and builds the C# (output in `NetSolution/bin`). It does not validate the YAML. There is no `.gitignore`: `bin/`, `obj/` and `.vs/` are tracked, so every build shows them as modified in git. Running the application means launching it from Studio's emulator, which copies the project to its own folder:

- Deployed copy: `%LOCALAPPDATA%\Rockwell Automation\FactoryTalk Optix\Emulator\Projects\temp1` (never edit; runtime data lives in its `ApplicationFiles/`)
- Runtime log (includes `Log.Info/Warning/Error` from NetLogic): `%LOCALAPPDATA%\Rockwell Automation\FactoryTalk Optix\Emulator\Log\temp1\FTOptixRuntime.0.log`
- Studio log: `%LOCALAPPDATA%\Rockwell Automation\FactoryTalk Optix\FTOptixStudio\Log\FTOptixStudio.0.log`

## Editing rules

- **Studio owns `Nodes/*.yaml`.** It keeps the model in memory and rewrites the files on save. Have the user save and close the project in Studio before editing YAML, then reopen it. Check with `tasklist | grep -i FTOptixStudio`. C# files can be edited while Studio is open.
- Do not edit generated files: `NetSolution/Private/*`, `temp1.csproj`, `temp1.references` and `ProjectFiles/UserDefinedModule.xml`. The type GUIDs in them mirror the `Id: g=...` of UI types in the YAML (`MainWindow` and the screens).
- Keep existing `Id: g=...` values. The `ns=N` indexes in YAML (e.g. `ns=15` = Recipe, `ns=11` = Store, `ns=18` = SQLiteStore) refer to the dependency list in `temp1.optix`.
- A `Type: NetLogic` node in YAML binds to the C# class **by node name**: class name, file name and node name must match. A public `[ExportMethod]` also needs a matching `Class: Method` node with its `InputArguments`; event handlers call it through `MethodsToCall` using the method name as a string. Studio regenerates these method nodes when the C# is edited and built there.
- Files use CRLF line endings.

## Architecture

### Recipe data flow

```
DataStores/DB (SQLite table "SchemaBatidora")
      ^  SaveToDB   |  SelectFromDB / ComboBox selection
      |             v
Recipes/SchemaBatidora/EditModel  <-- editable controls, via alias {SchemaBatidora}/...
      ^  LoadFromPLC |  ApplyFromEditModel
      |              v
Model/Receta (schema TargetNode)  <-- "current value" labels, direct absolute paths
```

`ApplyFromDB` copies from the DB straight to `Model/Receta`, bypassing `EditModel`. `Model/Receta` is the stand-in for the PLC: "LoadFromPLC" reads those plain model variables, as no communication driver is configured (`CommDrivers` is empty).

- The project-level `SchemaBatidora` alias (end of `Nodes/temp1.yaml`) points to `Recipes/SchemaBatidora/EditModel`. The generated editor controls rely on it, and its name must equal the schema name.
- **Branch `sqlite-local`:** all recipes, trends, alarms and recipe history live in `DataStores/DB` (SQLite, a local file the runtime creates on first start; no server needed). `RegistroProceso` has `RecordLimit` 100000 (~27 h at 1 s) so `Historial` can cover 24 h. `DataStores/DB_SQLSERVER` (ODBC, DSN `FlexDSN`, SQL Server database `optix`; DDL in `DOC/SQLServer_MixerMarion.sql`) is kept but unused here; branch `main` uses it. To switch stores, change every `/Objects/temp1/DataStores/...` pointer in `Nodes/` and the `Get<Store>(...)` paths in `RecetasDemo.cs`, `HistorialProceso.cs` and `MonitorBaseDatos.cs`. Retentivity covers only `Security` and `Alarms`, so `Model/Receta` and `Model/Proceso` are not persisted; `RecetasDemo` reapplies `BPE-M-18-C-4` at start.
- Table columns are `Name` (the recipe key) plus one `/`-prefixed column per parameter, e.g. `"/NombreReceta"`. They must be quoted in SQL.

### Adding or renaming a recipe parameter

The twelve parameters are duplicated across several places that must stay in sync: `Model/Receta/Receta.yaml`; `Root` **and** `EditModel` in `Recipes/Recipes.yaml`; the table columns in `DataStores/DataStores.yaml`; the generated controls in `LegacyRecipesEditor` (`UI/Screens/Screens.yaml`); the translation keys in `Translations/Translations.yaml` (the `Dimensions` row count must match); the rows of the `Recetas` page editor; and, if shown in the list, the query and columns of its `GridRecetas`. Parameters are matched by browse name between schema and target. Prefix conventions mark the process phase: `Carga_`, `Mezcla_`, `NoTam_`, `Chopper_`, `Descarga_`; `Seg`/`Min` suffixes give the time unit.

Preferred route: change the model and schema in Studio, then run `RecipesEditorLegacyUISetup.Setup()` (design time), which **deletes and rebuilds every control** in `ScrollView/ColumnLayout`, resets the ComboBox query and adds translation keys. Hand-made edits inside that container are lost.

### UI

`MainWindow` (`UI/UI.yaml`, 1280x800) has a header, a left menu (`MenuLateral`) and `MainPanelLoader`. Each menu entry calls `ChangePanel` and compares `MainPanelLoader/CurrentPanel@BrowseName` with its page name to draw the active state, so renaming a page breaks its highlight. Pages in `UI/Screens/Screens.yaml`: `Principal` (mimic), `Recetas`, `Tendencias` (live), `Historial`, `Alarmas`. `LegacyRecipesEditor` and `ListaRecetas` are the earlier screens, kept but not referenced. Graphics are SVGs in `ProjectFiles/HMI`.

A 7" variant (800x480) lives in `Nodes/UI/Pantalla7/Pantalla7.yaml`: `MainWindow7` and `Principal7`, `Recetas7`, `Tendencias7`, `Historial7`, `Alarmas7`, generated from the 10" design by `DOC/generar_7pulgadas.py` (geometry x0.625/x0.6, fonts x0.68, min 9; menu targets and highlight names get the `7` suffix; Ids are kept on rerun). Do not edit it by hand: change the 10" design, then rerun the script with Studio closed. Each presentation engine's `StartWindow` picks the size.

The same `MainWindow` is served natively and by `WebPresentationEngine` on port 8443 (HTTP).

In YAML, a property that carries a `DynamicLink` or converter child must **not** have `ModellingRule: Optional`; with it the runtime loads without errors but the binding is ignored. In `DataGrid` image columns, use `ValueMapConverter` and set `OrderBy`; an earlier version with `ConditionalConverter` and no `OrderBy` crashed the runtime when opening `Alarmas` (cause not isolated). In `Loggers/RegistroAlarmas`, `LocalTime` is an expression `LocalTime + Time`, so the `Time` event field and argument must stay; without them `LocalTime` is logged as 1753-01-01. The `Alarmas` grid shows `LocalTime` through a StringFormatter `{0:F}`. Values read back from the ODBC store are shown without a time zone shift, so a `Time` (UTC) column displays 5 h ahead in Peru; show `LocalTime` instead. DataGrid date columns bound directly to a value use a fixed default format.

### Demo simulation

`NetLogic/SimuladorProceso` runs the cycle (Reposo, Tamizado, CargaCompleta, Mezclado, MezclaFin, Descarga) every 200 ms. It reads the active recipe from `Model/Receta` and writes `Model/Proceso` and `Model/Produccion`; screens only read those. `VelocidadSim` scales time except the VS1 cleaning, which is real time (`VelocidadReal` = 1, `VelocidadDemo` = 30). Buttons on `Principal` call its commands: `IniciarTamizado` (only from Reposo; refused for 10 s while `V1` or `SC1` is on; the demo switch `SimV1Abierta` holds `V1` open in Reposo to test this), `ConfirmarCarga` (button and the countdown label `Restante`, `ConfirmarRestanteTxt`, visible only while `PedirConfirmacion`), `IniciarMezclado` (from CargaCompleta), `IniciarDescarga` (from MezclaFin; refused for 10 s without `SI1`), `Detener`, `ReiniciarDemo`. `Loggers/RegistroProceso`, `Loggers/RegistroAlarmas` and the `Alarms` nodes read `Model/Proceso`. `T_*` variables are lane-offset copies of the digital signals for the trend. To connect a PLC, replace the simulator with tag links to `Model/Proceso`.

`NetLogic/RecetasDemo` implements the recipe page: `Crear`, `Editar`, `Eliminar` (second press confirms), `Usar` (store to `TargetNode`), `Guardar` (validates, then clears and closes the form; when editing, a changed code renames the recipe: creates the new one, deletes the old one, keeps `RecetaCodigo` in sync and logs `Renombrar a <código>`), `Cancelar`, `Categoria`. Form state lives in `Model/Proceso` (`EditCodigo`, `EditNueva`, `EditActivo`, `EditTitulo`) and is shared by all sessions. `ImportarExcel(ruta)` (admin only, button `BtnImportar` through `RecetasLista.Importar`) imports the file picked in the Windows "Open" dialog (`DialogoArchivo.cs`, comdlg32 on an STA thread) in the native runtime; in the web view `RecetasLista` calls `UISession.UploadFile` with an existing folder under ProjectFiles (`Subidas`, created at runtime; a file path is rejected with "output path is not a directory path"); the uploaded file keeps its name. The result was `Forbidden` while `AllowedLocalSources` of `WebPresentationEngine` lacked `*.xlsx`/`Subidas`/`Subidas/*` (now in `UI.yaml`); that list is read only at startup, so changing it at runtime has no effect. The web upload also sniffs content: `PK` (ZIP) is accepted only as `.zip`/`.jar`, so a `.xlsx` gets `ContentExtensionMismatch`; in the browser recipes are imported from `.csv` (Excel "CSV UTF-8"; `;` or `,`, UTF-8 or ANSI), which `ImportadorRecetas` also reads. `*.csv` must be in `AllowedLocalSources`. The native dialog runs in a `LongRunningTask`, imports on `UploadFileCompleted` and deletes the upload (needs a signed-in user unless `AllowUnauthenticatedFileUpload`). An empty path falls back to the newest `Recetas*.xlsx` in the Downloads folder or `ProjectFiles/Importar` (sample: `Recetas_ejemplo.xlsx`). It parses the file with `ImportadorRecetas.cs` (no library; row 1 must hold exactly the 13 template headers, any order, matched ignoring case/accents or by parameter name, otherwise nothing is imported), runs each row through the form's `Validar` via `EditModel`, creates or overwrites recipes and logs `Importar` in `HistorialRecetas`; it refuses while the form is open. `RecetasLista`, inside the page, reads the selected grid row (rows exist only in the UI session) and calls `RecetasDemo`. It writes `HistorialRecetas` and seeds the five recipes when none of them exists. `7.55` and `13.05` in the spreadsheet are min:sec and are stored as decimal minutes. Text boxes need `ValueChangeBehaviour: 1`, or typed text is lost unless Enter is pressed; SpinBoxes always need Enter (clicking elsewhere restores the old value), so the form has none: its eight numeric fields are TextBoxes bound to String variables `Model/Proceso/Campo_<parameter>`. `RecetasDemo` parses them into `EditModel` on each keystroke (comma or dot, empty = 0, range and integer checks in `Campos`), rejects an invalid one in `Guardar`, and rewrites them from `EditModel` when the form opens or closes (`MostrarCampos`). A new numeric parameter needs a `Campos` entry and a `Campo_` variable.

`Tendencias` is live only (follow mode, `AutoRefreshTime` on the grid). `Historial` shows a chosen interval of up to 24 h: `HistorialProceso`, inside the page and per session, drives the calendar popup, both trends, the grid `Query` and the Excel export (a hand-built .xlsx, no library). `Pdf` exports both charts, one above the other, as a one-page A4 PDF drawn by `HistorialPdf.cs` (plain class, no library, Helvetica/WinAnsi, so text must stay within Latin-1); it mirrors the two `Trend` controls (same pens, colors, lane offsets of `SimuladorProceso.Carril`, Y 0-5 and 0-30), joining points with straight lines and starting from the last row before the interval. Keep it in sync if the trends change. On the web it writes to `ProjectFiles/Descargas` (created at runtime) and calls `UISession.DownloadFile`, which needs `Historial_*.xlsx` in `AllowedLocalSources` of `WebPresentationEngine`; natively it saves to the Windows Downloads folder. Axis times and text are local time; queries use `LocalTimestamp`. `XAxis.Time` is set first and `XAxis.Window` 400 ms later: changing both at once leaves unloaded gaps in the web client.

### Login and roles

Both presentation engines start as `Anonymous`. `MainWindow/Login` is a full-window overlay; `MainWindow/SesionUsuario` (per session) shows it while the user is anonymous, runs `Session.ChangeUser` (`Ingresar`) and `Session.Logout` (`Salir`, button `MenuLateral/BtnSalir`), and writes the user name and role into `Cabecera/Usr` and `Cabecera/Turno`. Users and groups are not in the YAML: `NetLogic/GestionUsuarios` creates them at start if missing (`admin`/`admin` in group `Administradores`, `operario`/`operario` in `Operarios`) and sets the password only on creation; they persist through `SecurityRetentivityStorage`. `MinimumPasswordLength` was lowered to 4 for these credentials. `GestionUsuarios.EsAdministrador(user)` checks the `HasGroup` reference; For operators, `RecetasLista` hides `BtnCrear`, `BtnEditar`, `BtnEliminar`, `BtnImportar` and the `Editor` form (the list widens to fill its space). Its `Editar`, `Eliminar` and `Importar` methods also reject operators; `Crear` has no such check.

### Database connection monitor

`NetLogic/MonitorBaseDatos` runs `SELECT COUNT(*) FROM "SchemaBatidora"` on `DB` every 5 s on a worker thread (never overlapping; with ODBC a dead server blocks for the login timeout) and writes its own variables `Desconectada`, `Mensaje` and `UltimaConexion`. `MainWindow/SinConexion`, the last child of `MainWindow` so it covers the login too, binds `Visible` to `Desconectada` and blocks the whole UI; its button calls `Reintentar`. If the store is renamed or swapped, update the path in `MonitorBaseDatos.cs`.

### NetLogic

- `RecipeControllerLegacy`, `RecipesEditorLegacyComboBoxLogic`, `RecipesEditorLegacyUISetup`: from the Rockwell template library; prefer not to modify them. `RecipeControllerLegacy` also exposes its methods through boolean `*Trigger` variables (`VariableTransitionEventDispatcher` nodes) that can be driven from a PLC; results go to its `Result` (1 = ok, 2 = error) and `Message` variables and reset after 5 s. `Import` deletes existing recipes with matching names before inserting the CSV rows, without a transaction.
- `RuntimeNetLogic1`: the project's own code; centers `MainWindow` using `user32.dll` P/Invoke, so it only works on Windows runtimes and must be a child of a `Window`.
