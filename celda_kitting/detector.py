import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np

# Parametros de la camara, derivados del SDF (fov 1.2 rad, imagen 640x480)
FX = 467.8
FY = 467.8
CX = 320.0
CY = 240.0


class DetectorPiezas(Node):
    def __init__(self):
        super().__init__('detector_piezas')
        self.bridge = CvBridge()
        self.contador = 0
        self.depth = None  # ultima imagen de profundidad recibida
        self.create_subscription(Image, '/camara/image', self.cb_color, 10)
        self.create_subscription(Image, '/camara/depth_image', self.cb_depth, 10)
        self.get_logger().info('Detector arrancado, esperando imagenes...')

    def cb_depth(self, msg):
        # cada pixel de esta imagen es la distancia en metros (float32)
        self.depth = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')

    def cb_color(self, msg):
        img = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        b = img[:, :, 0].astype(int)
        g = img[:, :, 1].astype(int)
        r = img[:, :, 2].astype(int)

        colores = {
            'roja':  (r > 120) & (g < 80) & (b < 80),
            'verde': (g > 100) & (r < 80) & (b < 80),
            'azul':  (b > 120) & (r < 80) & (g < 80),
        }

        detecciones = []
        for nombre, mask in colores.items():
            mask_u8 = mask.astype(np.uint8) * 255
            contornos, _ = cv2.findContours(
                mask_u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contornos:
                continue
            c = max(contornos, key=cv2.contourArea)
            if cv2.contourArea(c) < 20:
                continue
            M = cv2.moments(c)
            u = int(M['m10'] / M['m00'])  # columna (pixel)
            v = int(M['m01'] / M['m00'])  # fila (pixel)

            if self.depth is None:
                continue
            z = float(self.depth[v, u])            # metros hasta ese pixel
            if not np.isfinite(z) or z <= 0.0:
                continue
            # modelo pinhole: de pixel + profundidad a punto 3D (frame camara)
            x = (u - CX) * z / FX
            y = (v - CY) * z / FY
            detecciones.append(f'{nombre}: 3D ({x:.2f}, {y:.2f}, {z:.2f}) m')

        self.contador += 1
        if self.contador % 15 == 0 and detecciones:
            self.get_logger().info('   |   '.join(detecciones))


def main():
    rclpy.init()
    nodo = DetectorPiezas()
    rclpy.spin(nodo)
    nodo.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
