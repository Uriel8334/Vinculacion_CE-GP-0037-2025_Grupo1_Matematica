# Alcance y presentación — Conjuntos (1.4–1.6)

**Proyecto CE-GP-0037-2025 · Matemática (Álgebra), capítulo 1 · Responsable de Conjuntos: Leidy Saraguro.**

El [sílabo](../../docs/insumos/Silabo_Matematica_Algebra.docx) determina el recorrido. El [PDF de Conjuntos de la ESPE](../../docs/insumos/material-docente-espe/2_Conjuntos.pdf) aporta la notación y las leyes. Los ejemplos usan fichas, enteros pequeños y regiones de Venn. En igualdad e inclusión se comparan directamente los elementos de los conjuntos, de acuerdo con lo conversado con la docente.

| Orden del sílabo | Referencia del PDF | Manipulación en el simulador | Cápsula |
| --- | --- | --- | --- |
| 1.4. Notación y determinación de conjuntos. Conjuntos: finito e infinito, vacío y universo, conjunto de partes. | Págs. 3–4, 6 y 10. | Elegir fichas del universo, contrastar extensión y comprensión, explorar la sucesión de pares y marcar subconjuntos. | [Notación y determinación](../../simuladores/manim_demo/conjuntos_1_4_notacion.mp4) |
| 1.5. Relaciones entre conjuntos (igualdad, inclusión). | Págs. 7–8. | Reordenar fichas, comprobar inclusiones en ambos sentidos y localizar un contraejemplo. | [Igualdad e inclusión](../../simuladores/manim_demo/conjuntos_1_5_relaciones.mp4) |
| 1.6. Operaciones con conjuntos. | Págs. 4–5 y 9. | Elegir fichas de U, A y B, sombrear regiones y comprobar. Comparar paso a paso los dos lados de las leyes. | [Operaciones](../../simuladores/manim_demo/conjuntos_1_6_operaciones.mp4) y [propiedades](../../simuladores/manim_demo/conjuntos_1_6_propiedades.mp4) |

## Cómo mostrarlo en la reunión

1. Abrir el [simulador de Conjuntos](../../simuladores/simulador_1_2_conjuntos_venn.html) en el navegador. En 1.4, abrir **Elementos y pertenencia** y probar una respuesta. En **De la lista a la regla**, construir los pares de U y observar cómo las fichas elegidas entran al círculo. Pasar a **Conjunto de partes** para usar el árbol de elecciones de {2, 4}.
2. En 1.5, invertir el orden de B y quitar la ficha 2. Comparar A ⊆ B con B ⊆ A.
3. En 1.6, abrir **Laboratorio de Venn** y elegir diferencia A ∖ B. En modo reto, marcar adrede la zona común y pulsar **Comprobar**. Leer la explicación y corregir el sombreado.
4. En **Leyes paso a paso**, mostrar involución con dos diagramas y distributividad con tres. El selector ofrece 22 identidades y una comparación del orden de la diferencia. Los pasos intermedios se pueden recorrer en ambos sentidos.
5. Abrir la cápsula correspondiente y señalar la actividad donde se puede repetir el ejemplo.

El ejemplo base de las operaciones usa U = {1, 2, 3, 4, 5, 6, 7, 8}, A = {2, 4, 6, 8} y B = {3, 6, 7, 8}. Los ejercicios de tres conjuntos usan además C = {4, 5, 6, 7}. Las cápsulas de operaciones y leyes obtienen las fórmulas, pasos y conjuntos del HTML para mantenerlos sincronizados.

## Uso y mantenimiento

- El HTML funciona como archivo local y concentra el código, los textos y los diagramas. Para Moodle, probarlo como recurso **Archivo** y verificar el reto desde la vista de estudiante.
- Los videos están en MP4 con explicaciones en pantalla, trazado progresivo del universo y los círculos, flechas y fichas señaladas. El pie de autoría usa el mismo texto que el simulador de Lógica. Para regenerarlos, usar Python con Pillow y NumPy, Node.js y FFmpeg en el PATH o el paquete Python imageio-ffmpeg. Ejecutar `python simuladores/manim_demo/render_capsulas_conjuntos.py`. Añadir un número del 1 al 4 al comando genera solo esa cápsula. La paleta sigue la guía audiovisual del equipo.
- Ejecutar `python evidencias-ia/verificar_conjuntos_cap01.py` para comprobar las operaciones, las identidades en todas las combinaciones de pertenencia y los puntos de referencia de los diagramas.

La comparación de las diferencias sigue el sentido de la propiedad del PDF. Intercambiar A y B puede cambiar el resultado. Si A = B, ambas diferencias quedan vacías.

## Verificación de la versión 2.0

- En cada **Piensa y comprueba**, elige una respuesta incorrecta y después la correcta. Observa el cambio de regiones, flechas o fichas en la explicación. La actividad de práctica conserva su estado.
- En **Laboratorio de Venn**, cambia de modo y elige un caso preparado. Comprueba una selección vacía, otra incorrecta y finalmente la correcta. Usa **Limpiar sombreado** para empezar una selección nueva.
- En **Leyes paso a paso**, elige primero la familia y luego la fórmula. Usa **Reproducir**, **Pausar**, los pasos manuales y **Reiniciar demostración**. Distributividad demuestra los cambios con tres conjuntos.
- Para exportar la actividad abierta, pulsa **Imprimir / PDF**, guarda como PDF y desactiva los encabezados y pies automáticos del navegador. El pie del equipo está incluido en el HTML.
- En cada MP4, observa el trazado inicial del universo y de los conjuntos usados, los señalamientos y el cierre. La invitación al simulador aparece al final.
