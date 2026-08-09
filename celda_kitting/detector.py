import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import PointStamped, TransformStamped, PoseStamped
from cv_bridge import CvBridge
from tf2_ros import Buffer, TransformListener, StaticTransformBroadcaster
import tf2_geometry_msgs
import cv2
import numpy as np
import math

# intrinsecos de la camara (fov 1.2, imagen 640x480)
FX = 467.8
FY = 467.8
CX = 320.0
CY = 240.0


def quat_desde_euler(roll, pitch, yaw):
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    return (
        sr * cp * cy - cr * sp * sy,
        cr * sp * cy + sr * cp * sy,
        cr * cp * sy - sr * sp * cy,
        cr * cp * cy + sr * sp * sy,
    )


class DetectorPiezas(Node):
    def __init__(self):
        super().__init__('detector_piezas')
        self.bridge = CvBridge()
        self.contador = 0
        self.depth = None

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.static_broadcaster = StaticTransformBroadcaster(self)
        self.publicar_tf_camara()

        self.pubs = {
            'roja': self.create_publisher(PoseStamped, '/objetivo_roja', 10),
            'verde': self.create_publisher(PoseStamped, '/objetivo_verde', 10),
            'azul': self.create_publisher(PoseStamped, '/objetivo_azul', 10),
        }

        self.create_subscription(Image, '/camara/image', self.cb_color, 10)
        self.create_subscription(Image, '/camara/depth_image', self.cb_depth, 10)
        self.get_logger().info('Detector arrancado, esperando imagenes...')

    def publicar_tf_camara(self):
        # pose de la camara del SDF + la rotacion optica, para que tf2 devuelva
        # los puntos ya en el frame del robot
        t1 = TransformStamped()
        t1.header.frame_id = 'base_link'
        t1.child_frame_id = 'camera_link'
        t1.transform.translation.x = 0.45
        t1.transform.translation.y = 0.0
        t1.transform.translation.z = 1.0
        qx, qy, qz, qw = quat_desde_euler(0.0, 1.5708, 0.0)
        t1.transform.rotation.x = qx
        t1.transform.rotation.y = qy
        t1.transform.rotation.z = qz
        t1.transform.rotation.w = qw

        t2 = TransformStamped()
        t2.header.frame_id = 'camera_link'
        t2.child_frame_id = 'camera_optical'
        qx, qy, qz, qw = quat_desde_euler(-1.5708, 0.0, -1.5708)
        t2.transform.rotation.x = qx
        t2.transform.rotation.y = qy
        t2.transform.rotation.z = qz
        t2.transform.rotation.w = qw

        self.static_broadcaster.sendTransform([t1, t2])

    def cb_depth(self, msg):
        self.depth = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')

    def cb_color(self, msg):
        self.contador += 1
        if self.contador % 15 != 0:   # 1 de cada 15 frames, para no saturar el pick
            return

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
            contornos, _ = cv2.findContours(mask_u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contornos:
                continue
            c = max(contornos, key=cv2.contourArea)
            if cv2.contourArea(c) < 20:
                continue
            M = cv2.moments(c)
            u = int(M['m10'] / M['m00'])
            v = int(M['m01'] / M['m00'])

            if self.depth is None:
                continue
            z = float(self.depth[v, u])
            if not np.isfinite(z) or z <= 0.0:
                continue

            # pixel + profundidad -> punto 3D (pinhole), en el frame de la camara
            p = PointStamped()
            p.header.frame_id = 'camera_optical'
            p.point.x = (u - CX) * z / FX
            p.point.y = (v - CY) * z / FY
            p.point.z = z

            try:
                p_base = self.tf_buffer.transform(p, 'base_link')
            except Exception:
                continue

            detecciones.append(
                f'{nombre}: base ({p_base.point.x:.2f}, {p_base.point.y:.2f}, {p_base.point.z:.2f}) m')

            objetivo = PoseStamped()
            objetivo.header.frame_id = 'base_link'
            objetivo.pose.position = p_base.point
            objetivo.pose.orientation.w = 1.0
            self.pubs[nombre].publish(objetivo)

        if detecciones:
            self.get_logger().info('   |   '.join(detecciones))


def main():
    rclpy.init()
    nodo = DetectorPiezas()
    rclpy.spin(nodo)
    nodo.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
