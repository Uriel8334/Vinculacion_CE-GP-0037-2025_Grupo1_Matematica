# Bitácora de Actividades, Horas y Evidencias — Matemática (Álgebra) · Grupo 1

> **Proyecto:** `CE-GP-0037-2025` — Refuerzo Académico Virtual con IA (3.º BGU: *UE Pomasqui* y *UE Mitad del Mundo*)  
> **Integrantes (Ing. en Software ESPE):** Uriel Alejandro Andrade Hermosa (`uaandrade@espe.edu.ec`) y Leidy Lisbeth Saraguro Chavez (`llsaraguro@espe.edu.ec`)  
> **Meta reglamentaria:** **96 horas** por estudiante (`16 nov 2026` – `5 feb 2027`)  
> **Tablero interactivo principal en Notion:** Sincronizado en el espacio de Notion del equipo (`Vinculación ESPE CE-GP-0037-2025 · Matemática (Álgebra) — Grupo 1`).

---

## Registro Cronológico de Sesiones y Avances

| Fecha | Horario | Horas | Fase | Actividad realizada | Participantes | Evidencia verificable |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- |
| **2026-11-16** |Jornada de inducción | **3,0 h** | `0. Inducción` | Charla de inducción general del proyecto `CE-GP-0037-2025`: socialización de sílabos, guía de aulas Moodle, plantilla `eXeLearning` y lineamientos éticos de IA. | Uriel Andrade, Leidy Saraguro, Coordinación | Registro oficial de asistencia y correo de directrices (`docs/guias/Directrices_Correo_Oficial.md`) |
| **2026-11-24** | `16:15 – 21:45` | **4,0 h** | `1. Piloto Cap. 1` | Análisis integral del sílabo de Matemática (Álgebra), reconstrucción verificada en Markdown de las guías de Moodle y Estudiantes, configuración de reglas IA compartidas (`.agents/rules/`) y creación del repositorio público en GitHub con invitación a colaboradora. | Uriel Andrade, Leidy Saraguro | Commit `bf0bd5c` en [GitHub](https://github.com/Uriel8334/Vinculacion_CE-GP-0037-2025_Grupo1_Matematica) |
| **2026-11-25** | `09:00 – 12:30` | **3,5 h** | `1. Piloto Cap. 1` | Reunión preliminar con docente de Matemática, descarga y mapeo de los 6 PDFs oficiales de Nivelación ESPE, elaboración del análisis de alcance (`1.1`–`1.3`), desarrollo del Simulador `1.1` v1.0 en HTML5 y suite de animaciones `Manim` a `60 fps` (`9:16` y `16:9`) verificadas con `SymPy`. | Uriel Andrade, Docente Matemática | Commits `b0c0d81` y `eba46d2` (`simuladores/` y `evidencias-ia/verificar_logica_cap01_prototipos.py`) |
| **2026-11-25** | `13:20 – 15:20` | **2,0 h** | `Seguimiento Docente` | Reunión grupal presencial de reparto del Capítulo 1 (`1.1`–`1.3` Lógica para Uriel; `1.4`–`1.6` Conjuntos para Leidy), prueba exitosa de carga directa de `.html` en Moodle docente y definición de estándares visuales (cursiva LaTeX, combinatoria $2^n$, cero temas adelantados y créditos de autor). | Uriel Andrade, Leidy Saraguro, Docente Matemática | Acta de acuerdos e insumos ESPE en repositorio |
| **2026-11-26** | `20:30 – 23:30` | **3,0 h** | `1. Piloto Cap. 1` | Estructuración del sistema de Bitácora en Notion, actualización del `Simulador 1.1` HTML5 a **versión 2.0** (combinatoria $2^n$, tabla intermedia completa, explorador visual de leyes, tipografía matemática cursiva LaTeX y pie de autoría) y validación funcional en entorno **Moodle 5.3 Sandbox**. | Uriel Andrade | `simuladores/simulador_1_1_logica_tablas_verdad.html` (v2.0) + prueba en vivo en Moodle |
| **2026-12-01** | `11:30 – 11:50` (aprox.) | **20 min** | `1. Piloto Cap. 1` | Revisión del material guía de Conjuntos y preparación de las instrucciones para el simulador y las cápsulas. | Leidy Saraguro | [Ficha de alcance y presentación](../capitulos/cap01-logica-y-conjuntos/Alcance_y_presentacion_Conjuntos.md) |
| **2026-12-01** | `13:00 – 13:10` (aprox.) | **10 min** | `1. Piloto Cap. 1` | Revisión visual inicial del simulador y las cápsulas generadas de Conjuntos. | Leidy Saraguro | [Ficha de alcance y presentación](../capitulos/cap01-logica-y-conjuntos/Alcance_y_presentacion_Conjuntos.md) |
| **2026-12-01 a 2026-12-02** | `20:00 – 00:00` (aprox.) | **3 h 30 min** | `1. Piloto Cap. 1` | Revisión de los detalles del simulador y las cápsulas, preparación de instrucciones de corrección y revisión de los resultados hasta la versión final v2.0. El tiempo registrado descuenta 30 min de pausas. | Leidy Saraguro | [Simulador v2.0](../simuladores/simulador_1_2_conjuntos_venn.html) y [guía de revisión](../capitulos/cap01-logica-y-conjuntos/Alcance_y_presentacion_Conjuntos.md) |

**Horas registradas por integrante al 2 de diciembre de 2026**, según la columna «Horas» de la tabla. Las sesiones compartidas cuentan para cada participante.

| Integrante | Horas registradas | Meta individual |
| --- | ---: | ---: |
| Uriel Andrade | 15,5 h | 96,0 h |
| Leidy Saraguro | 13,0 h | 96,0 h |

## Evidencias de avance — Conjuntos (1.4–1.6)

Este registro documenta los entregables de Leidy Saraguro en la fase `1. Piloto Cap. 1`. La fecha identifica el avance del material. Las evidencias de archivos no se usan para calcular horas de dedicación individual y el acumulado incluye únicamente las sesiones de la tabla cronológica.

| Fecha | Actividad realizada | Evidencia verificable |
| --- | --- | --- |
| **2026-12-01** | Preparación y revisión de la primera versión del simulador de Conjuntos, con notación, igualdad e inclusión, operaciones de Venn y leyes. Exportación de cuatro cápsulas y revisión de la interacción y de los resultados matemáticos. | [Ficha de alcance y presentación](../capitulos/cap01-logica-y-conjuntos/Alcance_y_presentacion_Conjuntos.md) y [script de verificación](./verificar_conjuntos_cap01.py). |
| **2026-12-02** | Ajustes finales del simulador v2.0. Retroalimentación visual sobre el conjunto vacío, editor del conjunto de partes con dos o tres fichas, explicación de pertenencia, inclusión e igualdad y conservación del modo al cambiar de caso en el laboratorio de Venn. | [Simulador v2.0](../simuladores/simulador_1_2_conjuntos_venn.html) y [guía de revisión](../capitulos/cap01-logica-y-conjuntos/Alcance_y_presentacion_Conjuntos.md). |
