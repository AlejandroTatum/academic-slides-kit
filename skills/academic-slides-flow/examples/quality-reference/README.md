# Referencia controlada: préstamo bibliotecario

Modelo de diapositiva de contenido: el título dice el hallazgo, un dibujo muestra los datos y cada color conserva su significado. Son cuatro diapositivas con cuatro composiciones distintas. Los datos son inventados (la etiqueta visible es «Ejemplo ilustrativo»); el esquema de esta fixture no aprueba un esquema de usuario.

## Datos y colores

Una obra, *Pedro Páramo*, con tres copias. Cada préstamo dura 14 días y el día de vencimiento cuenta como prestado. «Hoy» es 10 de marzo.

| Copia | Sale | Vence | El día 10 |
|---|---|---|---|
| PP-01 | 12 mar | 26 mar | en el estante |
| PP-02 (Ana, préstamo P-118) | 3 mar | 17 mar | prestada |
| PP-03 | 14 mar | 28 mar | en el estante |

Azul (`--a1`) = en el estante. Dorado (`--a2`) = prestada. Neutro = todo lo demás. El azul de la etiqueta superior y de Pingo es del tema. Si cambia una fecha, hay que recalcular las cuatro diapositivas, el esquema y las notas.

## Por qué cada una pasa la prueba de intercambio

1. **Salió PP-02, no la obra** (figura centrada): el hueco está entre PP-01 y PP-03, en un estante ordenado por autor; sin copias con código no hay dibujo.
2. **Ana debe devolver PP-02** (encabezado a la izquierda, registro a la derecha): dos tapas iguales solo se distinguen por la etiqueta, y solo una coincide con la celda Copia de P-118.
3. **Del 14 al 17 no hay copias** (calendario a todo el ancho): las barras son las fechas de los tres préstamos y el 0 sale de contarlas día por día.
4. **El 10 quedan dos libres** (código y recorrido): cada copia muestra su propia condición, con las fechas de la diapositiva 3; la que se cumple retiene a PP-02 y el estante final es la salida de `print`.

## Uso y verificación

Usa `../../themes/` y sus fuentes locales, sin copiar recursos. El HTML incorpora los estilos de `figure-full`, `evidence-frame`, `schedule-compare` y `deck-annotated-code`, con dibujos propios, para funcionar como presentación independiente; al cambiar un componente se debe contrastar su copia aquí. El tema deportivo es solo la base de esta fixture, no una selección entre las propuestas nuevas.

Desde la raíz del repositorio:

```sh
python3 skills/academic-slides-flow/tools/outline.py skills/academic-slides-flow/examples/quality-reference/outline.txt
skills/academic-slides-flow/tools/render.sh skills/academic-slides-flow/examples/quality-reference/index.html /tmp/quality-reference.pdf
python3 skills/academic-slides-flow/tools/check_deck.py skills/academic-slides-flow/examples/quality-reference/index.html --mode deck --outline skills/academic-slides-flow/examples/quality-reference/outline.txt --dom
```

Inspeccionar cada página del PDF y sus miniaturas: jerarquía, relación entre título y ejemplo, espacio intencional y recortes. La revisión visual del PDF sigue siendo una puerta humana, no una aprobación automática del checker.
