# ROS2-Pendulo-Invertido

Proyecto de ejemplo que muestra cómo integrar **Webots** con **ROS 2** para simular y controlar un robot autónomo de cuatro ruedas encargado de equilibrar una pica con un contrapeso (péndulo invertido).

---

## 0. Aclaraciones

Para este proyecto se requiere al menos un conocimiento mínimo de **ROS 2** y **Webots**. Este repositorio sirve únicamente como una muestra de cómo establecer la conexión y comunicación entre ambos entornos.

Si necesitas repasar las bases, puedes consultar la documentación oficial:

* **Tutoriales de Webots:** [Cyberbotics Tutorials](https://cyberbotics.com/doc/guide/tutorials)
* **Instalación de ROS 2 Lyrical:** [ROS 2 Lyrical Get Started](https://docs.ros.org/en/lyrical/Get-Started/Installation.html)

---

## 1. Requisitos previos

Es necesario tener instalados **Webots** y **ROS 2 Lyrical**. Es importante utilizar la distribución *Lyrical*, ya que se empleará el *driver* `webots_ros2` para comunicar ROS 2 con Webots.

Clona e instala el repositorio oficial de `webots_ros2` en tu espacio de trabajo (*workspace*):

```bash
cd ~/ros2_ws/src
git clone https://github.com/cyberbotics/webots_ros2.git
```

*(Asegúrate de instalar las dependencias y compilar el workspace antes de ejecutar el proyecto).*

---

## 2. Objetivo

Diseñar y simular un robot autónomo de cuatro ruedas capaz de equilibrar una pica con un contrapeso, utilizando **Webots** como entorno de simulación y **ROS 2** para implementar la lógica de control.

> **Nota importante:** La lógica de control de sensores y actuadores debe desarrollarse mediante nodos de **ROS 2**, no mediante controladores propios de Webots.

---

## 3. Escenario y sensores

El escenario incluye un robot de cuatro ruedas y una pica que debe mantenerse en equilibrio. El robot dispone de los siguientes sensores:

| Sensor | Identificador | Uso y restricciones |
| :--- | :--- | :--- |
| **Sensores de proximidad** | `Distance1` y `Distance2` | Deben utilizarse para estimar el estado de la pica y controlarla mediante el movimiento del robot. |
| **Cámara frontal** | `Camera` | Apunta hacia la pared de la arena y debe utilizarse para estimar la distancia del robot a dicha pared. |

La configuración detallada del mundo y de los dispositivos puede consultarse directamente en el archivo `.wbt` de Webots.

---

## 4. Estructura del paquete

```text
cartpole_pkg/
├── cartpole_pkg/
│   └── archivos .py de los nodos ROS 2
├── launch/
│   └── launch.py
├── setup.py
└── world/
    └── cartpole_world.wbt
```

---

## 5. Lanzamiento

Para compilar y lanzar la simulación en Webots junto con los nodos de ROS 2, ejecuta los siguientes comandos desde la raíz de tu *workspace*:

```bash
colcon build
source install/local_setup.bash
ros2 launch cartpole_pkg launch.py
```
