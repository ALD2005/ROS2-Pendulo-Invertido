import random
import rclpy
import math
from rclpy.node import Node
from std_msgs.msg import Float64
from sensor_msgs.msg import Range

class Procesador(Node):
    def __init__(self):
        super().__init__('nodo_receptor')
        self.MAX_DISTANCE = 10.0
        self.distance1 = 1.0
        self.distance2 = 1.0
        self.controller = PID()


        self.velocity = 0.0
        self.previous_position = None

        # Suscriptor del sensor de distancia 1
        self.sub_distance1 = self.create_subscription(
            Range, '/pole_robot/Distance1', self.callback_distance1, 1
        )

        # Suscriptor del sensor de distancia 2
        self.sub_distance2 = self.create_subscription(
            Range, '/pole_robot/Distance2', self.callback_distance2, 1
        )

        # Publicador de velocidad linea
        self.pub_velocidad_lineal = self.create_publisher(
            Float64, '/cmd_vel', 1
        )

        self.timer = self.create_timer(0.02, self.calcular_velocidad_lineal)

        self.get_logger().info('procesador de datos a actuadores iniciado')
        
    # Callback del sensor Distance1
    def callback_distance1(self, msg):
        self.distance1 = msg.range

    # Callback del sensor Distance2
    def callback_distance2(self, msg):
        self.distance2 = msg.range

    def publicar_velocidad_lineal(self, velocidad):
        msg = Float64()
        msg.data = float(velocidad)
        self.pub_velocidad_lineal.publish(msg)

    def calcular_velocidad_lineal(self):

        # Sacamos el angulo para determinar si la polea esta inclinada hacia la izquierda o hacia la derecha
        if self.distance1 < 1:
            resultado_grados = 180 - math.degrees(self.distance1)

        elif self.distance2 < 1:
            resultado_grados = math.degrees(self.distance2)

        else:
            resultado_grados = 90

        # Para el mecanismo de control se utiliza un PID porque la hemos vuelto un sistema de control clásico, ya que es más sencillo y rápido de implementar.
        control_signal = self.controller(90, resultado_grados)
        self.publicar_velocidad_lineal(control_signal)

class PID:
    def __init__(self, kp=0.09, ki=0.001, kd=0.002, dt=0.02):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.prev_error = 0
        self.sum_error = 0

    def __call__(self, set_point, measured_value):
        error = set_point - measured_value
        self.sum_error += error
        d_error = (error - self.prev_error) / 0.02
        output = self.kp * error + self.ki * self.sum_error + self.kd * d_error
        self.prev_error = error
        return output

    

def main():
    
    rclpy.init()
    nodo = Procesador()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()
          

if __name__ == '__main__':
    main()
