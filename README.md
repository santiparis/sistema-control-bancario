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
separado. Cada paso representa un día y aplica una acción proporcional por
umbral: dentro de la banda de error configurada, el controlador no actúa.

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
error. La ganancia del controlador está fijada en `Kp = 0,35 1/día` para
simplificar el uso. Durante la simulación podés pausar, reanudar, cambiar la
referencia, volver al menú o salir. El gráfico muestra la respuesta respecto
del tiempo, la referencia y sus bandas de error.

El botón **Inyectar perturbación** permite simular una corrida bancaria
(reducción de reservas), un ingreso de depósitos (que reduce R/D), un aporte de
reservas o un ajuste personalizado con signo. La magnitud se expresa en puntos
porcentuales de la razón R/D y el evento queda marcado en el gráfico. Son
perturbaciones didácticas aplicadas directamente a la razón; no representan
una simulación contable de los saldos individuales.

La ganancia fija `Kp = 0,35 1/día` está dentro del rango estable del modelo
discreto de un día. La banda es una tolerancia ilustrativa configurable en
puntos porcentuales; no representa por sí misma una tolerancia normativa del
BCRA.

## Integrantes

- Juan Pablo Montemarani
- Santiago Paris Puebla
