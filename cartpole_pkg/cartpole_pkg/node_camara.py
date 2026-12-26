import rclpy
import numpy as np
import tensorflow as tf
import os
import csv
from std_msgs.msg import Float64
from rclpy.node import Node
from sensor_msgs.msg import Image

class Posicionamiento(Node):
    def __init__(self):
        super().__init__('nodo_camara')
        self.camera = None
        self.brain = None
        self.translation = None
        
        # Una camara devuelve con Image los datos en crudo o sea un array lineal de uint8 entonces se ve en una sola linea
        # entonces para el procesamiento de imagen es mucho mas facil enviar solo la linea cruda porque, ya no habria que Flattern
        # aunque necesitara mas capas densas para compensar el poco entrenamiento
        
        self.sub_camera = self.create_subscription(
            Image, '/pole_robot/Camera/image_color', self.callback_camera, 1
        )
        """ Subscripcion para la camara del robot para el entrenamiento

        self.sub_translation = self.create_subscription(
            Float64, '/robot/position', self.callback_translation, 1
        )
        """

        self.pub_posicion = self.create_publisher(
            Float64, '/posicion', 1
        )

        self.get_logger().info('Procesador de datos de la cámara iniciado')
    
    # Callback del sensor de la cámara
    def callback_camera(self, msg):

        # Convertir la imagen en gris para facilitar el procesamiento de imagenes en la capa de entrada de la red neuronal
        data_np = np.array(msg.data, dtype=np.float32)
        r = data_np[0::4]  
        b = data_np[1::4]  
        g = data_np[2::4]
        gray_array = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

        """ # Codigo para guardar tests
        if self.translation is not None:
            if 0.4 >= self.translation > 0.3:
                resultado = 3
            elif 0.3 >= self.translation > 0.2:
                resultado = 2
            elif 0.2 >= self.translation > 0.1:
                resultado = 1
            elif 0.1 >= self.translation >= 0.0:
                resultado = 0

        # Por si acaso se borra el test
        if self.translation is not None and self.translation > 0.3:
            dir = f"src/cartpole_pkg/cartpole_pkg/test/train+{resultado}.csv"
            # Guardamos las pruebas x e y _train puede que no sean exactos 100% pero estan cerca y sirve
            with open(dir, 'a', newline='') as tests:
                writer = csv.writer(tests)
                writer.writerow([self.translation, *gray_array])
            
            self.get_logger().info(f'Se ha guardado')
        else:
            self.get_logger().info(f'No se ha recibido la translacion')
        """

        # Debe ser un array de coma flotante de 512 valores entre [0,1]
        self.camera = gray_array
    """ # callback de position
    def callback_translation(self, msg):
        self.translation = msg.data
    """

    """ # publicador de posicion
    def publicar_posicion(self):
        msg = Float64()
        msg.data = float(self.posicion)
        self.pub_posicion.publish(msg)
    """
        
    def calcular_posicion(self):
        if self.camera is not None and self.brain is not None:
            self.posicion = self.brain.predict(self.camera) 
            self.get_logger().info(f'Posicion Actual: {self.posicion}')
            """ publicar posicion
            self.publicar_posicion()
            """

    def mostrar(self, dato):
        self.get_logger().info(f'{dato}')

class machine_learning():
    def __init__(self, node):
        
        datos = np.loadtxt(f'src/cartpole_pkg/cartpole_pkg/test/train.csv', delimiter=',')

        # Primera columna: posición real (y_train)
        self.y_train = datos[:, 0]

        # Resto de columnas: imagen (x_train)
        self.x_train = datos[:, 1:]

        node.mostrar(f"Se ha inicializado el entrenamiento de la maquina con {len(self.y_train)} tests")

        self.model = self.create_model()
        self.compile_model()
        self.train_model()

        node.mostrar(f"Se ha terminado el entrenamiento de la maquina con {len(self.y_train)} tests")
        
    def create_model(self):
        input = tf.keras.Input(shape=(512,))
        output = tf.keras.layers.Dense(128, activation='relu')(input)
        output = tf.keras.layers.Dense(64, activation='relu')(output)
        output = tf.keras.layers.Dense(32, activation='relu')(output)
        output = tf.keras.layers.Dense(1)(output)
        return tf.keras.Model(inputs=input, outputs=output)


    def compile_model(self):
        self.model.compile(
            loss=tf.keras.losses.MeanSquaredError(),
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            metrics=[tf.keras.metrics.MeanAbsoluteError()]
        )

    def train_model(self):
        self.history = self.model.fit(self.x_train, self.y_train, epochs=5, batch_size=16, validation_split=0.1)

    def predict(self, image):
        if image is not None:
            img_array = np.expand_dims(image, axis=0)
            prediction = self.model.predict(img_array, verbose=0)
            return float(prediction[0][0])
        else:
            pass


def main():
    os.environ["CUDA_VISIBLE_DEVICES"] = "" 
    rclpy.init()
    nodo = None
    try:
        nodo = Posicionamiento()
        nodo.brain = machine_learning(nodo)
        nodo.timer = nodo.create_timer(0.05, nodo.calcular_posicion)

        rclpy.spin(nodo)

    except KeyboardInterrupt:
        pass

    finally:
        if nodo is not None:
            nodo.destroy_node()
        rclpy.shutdown()
          

if __name__ == '__main__':
    main()

