import os

from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

from webots_ros2_driver.webots_launcher import WebotsLauncher
from webots_ros2_driver.webots_controller import WebotsController

def generate_launch_description():

    package_dir = get_package_share_directory('cartpole_pkg')

    # 1. Ruta al mundo de Webots
    world_path = os.path.join(
        package_dir, 'worlds', 'cartpole_world.wbt'
    )

    # 2. Ruta a URDF del robot (para el controlador de Webots)
    robot_description_path = os.path.join(
        package_dir, 'resource', 'cartpole.urdf'
    )

    # 3. Lanzador oficial de Webots
    webots = WebotsLauncher(
        world=world_path
    )

    # 4. Controlador de Webots (node_cartpole_driver.py -> nodo_maquina.py)
    robot_driver = WebotsController(
        robot_name='pole_robot',
        parameters=[
            {'robot_description': robot_description_path}
        ]
    )

    # 5. Nodo de Lógica / Cálculos (node_maquina.py)
    node_actuadores = Node(
        package='cartpole_pkg',
        executable='node_actuadores',
    )

    # 5. Nodo de Lógica / Cálculos (node_camara.py)
    node_camara = Node(
        package='cartpole_pkg',
        executable='node_camara',
    )

    # 6. Devolver la descripción del lanzamiento
    return LaunchDescription([
        webots,
        node_actuadores,
        node_camara,
        robot_driver
    ])
