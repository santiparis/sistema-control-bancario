# Sistema de control bancario

## Acceso al código

**Repositorio público:** <https://github.com/santiparis/sistema-control-bancario>

El repositorio es de acceso libre: no hace falta una cuenta de GitHub ni
pedir permiso.

Para descargar el código:

1. Abrí el link del repositorio.
2. Hacé clic en el botón verde **Code** y elegí **Download ZIP**.
3. Descomprimí el archivo en una carpeta de tu computadora (por ejemplo,
   `Documentos\bancos`) y seguí los pasos de instalación de abajo.

Si tenés Git instalado, también podés clonarlo:

```powershell
git clone https://github.com/santiparis/sistema-control-bancario.git
```

## Descripción

Simulación en Python de un sistema de control de liquidez bancaria para la
materia Tecnologías para la Automatización (UTN FRBA). El valor de referencia
y la respuesta son la razón entre las reservas y los depósitos del banco,
expresada como porcentaje.

El modelo usa realimentación unitaria directa, sin un elemento de medición
separado. La simulación actualiza el sistema cada hora y el gráfico expresa el
tiempo en días. Al cierre de cada día se comprueba el requisito mínimo de R/D.
El controlador aplica una acción proporcional por umbral: dentro de la banda
de error configurada, no actúa.

## Instalación y ejecución en Windows

### 1. Instalar Python 3

1. Abrí la página oficial de descargas para Windows:
   <https://www.python.org/downloads/windows/>.
2. Descargá el instalador de la versión estable más reciente de Python 3
   (elegí el instalador **Windows installer (64-bit)** para la mayoría de las
   computadoras actuales).
3. Ejecutá el instalador. Antes de continuar, marcá **Add python.exe to PATH**
   y luego elegí **Install Now**.
4. Cuando termine la instalación, abrí una ventana nueva de PowerShell y
   comprobá que Python esté disponible:

   ```powershell
   py --version
   ```

   Deberías ver la versión instalada de Python 3. Si el comando `py` no está
   disponible, probá `python --version`.

### 2. Comprobar Tkinter

La interfaz gráfica usa Tkinter, que viene incluido con el instalador oficial
de Python para Windows. No hace falta instalarlo con `pip`.

En PowerShell, ejecutá:

```powershell
py -m tkinter
```

Debería abrirse una ventana pequeña de ejemplo. Cerrala para continuar. Si el
módulo no está disponible, volvé a ejecutar el instalador de Python, elegí
**Modify** y asegurate de incluir **Tcl/Tk support and IDLE**.

### 3. Dependencias del programa

El programa no requiere paquetes externos ni instalaciones adicionales. Usa
únicamente módulos incluidos con Python 3 (`tkinter` y `math`); no necesitás
ejecutar `pip install` ni crear un entorno virtual.

### 4. Abrir la carpeta del proyecto

Abrí PowerShell y cambiá a la carpeta donde está el proyecto. Por ejemplo, si
está en `Documentos\bancos`:

```powershell
cd "$HOME\Documents\bancos"
```

Si guardaste el proyecto en otra ubicación, reemplazá esa ruta por la carpeta
que contiene `simulacion.py`.

### 5. Ejecutar la simulación

Desde esa carpeta, iniciá el programa con:

```powershell
py simulacion.py
```

Si en tu instalación no funciona el comando `py`, usá:

```powershell
python simulacion.py
```

En el menú inicial configurá la referencia, la respuesta inicial y la banda de
error. La ganancia del controlador está fijada para corregir el 95 % del error 
en un día. Como el control actúa cada hora, la ganancia horaria se calcula como
`1 − (1 − 0,95)^(1/24) ≈ 0,117`: cada hora el error fuera de la banda se multiplica 
por 0,883, y al cabo de 24 horas queda el 5 % del error inicial. 
La simulación avanza una hora cada 100
milisegundos. Durante la simulación podés pausar, reanudar, cambiar la
referencia, volver al menú o salir. El gráfico muestra la respuesta respecto
del tiempo en días, la referencia y sus bandas de error.

El botón **Inyectar perturbación** permite simular una corrida bancaria
(reducción de reservas), un ingreso de depósitos (que reduce R/D), un aporte de
reservas o un ajuste personalizado con signo. Además, se puede elegir la forma
temporal:

- **Impulso:** aplica la magnitud seleccionada una sola vez en la hora actual.
- **Escalón:** mantiene una variación constante cada hora durante la duración.
- **Rampa:** aumenta linealmente cada hora hasta alcanzar la magnitud diaria
  al final de la duración.
- **Exponencial:** crece desde cero y acelera gradualmente hasta la magnitud
  diaria máxima al final de la duración.

Al aceptar, la señal empieza en la hora actual y se evalúa junto con el control
en cada paso horario. Escalón, rampa y exponencial son señales sostenidas y no
una serie de impulsos diarios. Para estas formas, la magnitud representa el
cambio diario en puntos porcentuales de R/D y se reparte entre las 24 horas;
el impulso aplica su magnitud completa una sola vez. La simulación aproxima
estas señales continuas con muestras horarias. Los eventos quedan marcados en
el gráfico. Son perturbaciones didácticas aplicadas directamente a la razón;
no representan una simulación contable de los saldos individuales.

Al cierre de cada día se verifica que la respuesta sea al menos el 95% de la
referencia. Si queda por debajo, el gráfico marca el día con una línea y una
etiqueta roja **FALLA**. El porcentaje de desfase se calcula respecto de la
referencia: `(referencia - respuesta) / referencia * 100`. Si la referencia es
cero, no se genera falla.

Con una ganancia horaria de 0,117 (menor que 1), el error disminuye sin oscilar
y sin sobrecorrección. La banda es una tolerancia ilustrativa configurable en
puntos porcentuales; no representa por sí misma una tolerancia normativa del BCRA.

## Integrantes

- Juan Pablo Montemarani
- Santiago Paris Puebla
