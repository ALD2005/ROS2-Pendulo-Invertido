import rclpy
from std_msgs.msg import Float64

class CartpoleDriver:
    def init(self, webots_node, properties):
        
        self.__robot = webots_node.robot

        self.wheels = [
            self.__robot.getDevice('wheel1'),
            self.__robot.getDevice('wheel2'),
            self.__robot.getDevice('wheel3'),
            self.__robot.getDevice('wheel4')
        ]

        for wheel in self.wheels:
            wheel.setPosition(float('inf'))
            wheel.setVelocity(0.0)
        
        rclpy.init(args=None)
        self.__node = rclpy.create_node('cartpole_node')

        # Envia la velocidad a las ruedas
        self.__node.create_subscription(Float64, 'cmd_vel', self.__cmd_vel_callback, 1)

        """ # Pasa la posicion actual del robot para el entrenamiento del algoritmo
        self.__position_publisher = self.__node.create_publisher(
            Float64,
            '/robot/position',
            1
        )

        self.__robot_node = self.__robot.getSelf()
        """

    """ # Publicador de posicion
    def __publish_position(self):

        # Obtener posición global del robot
        position = self.__robot_node.getPosition()

        msg = Float64()
        msg.data = float(position[0])

        self.__position_publisher.publish(msg)
    """


    def __cmd_vel_callback(self, message):
        for wheel in self.wheels:
            wheel.setVelocity(message.data)

    def step(self):
        rclpy.spin_once(self.__node, timeout_sec=0)
        """ # publicar posiciion
        self.__publish_position()
        """
