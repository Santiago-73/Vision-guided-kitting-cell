import rclpy
import sys
import threading
import time
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup
from geometry_msgs.msg import PoseStamped
from pymoveit2 import MoveIt2
from pymoveit2.robots import ur

COLORES = ['roja', 'verde', 'azul']


def main():
    rclpy.init()
    node = Node('pick')

    arg = sys.argv[1] if len(sys.argv) > 1 else 'todas'
    if arg == 'todas':
        secuencia = COLORES
    elif arg in COLORES:
        secuencia = [arg]
    else:
        node.get_logger().error(f"No conozco '{arg}'. Usa: roja, verde, azul o todas.")
        rclpy.shutdown()
        return

    # las piezas no se mueven: leo su posicion una vez y cierro las suscripciones
    # antes de dejar trabajar a MoveIt
    poses = {}

    def hacer_cb(c):
        def cb(msg):
            poses[c] = msg.pose.position
        return cb

    subs = [node.create_subscription(PoseStamped, f'/objetivo_{c}', hacer_cb(c), 10)
            for c in secuencia]

    node.get_logger().info('Leyendo posiciones de las piezas...')
    t0 = time.time()
    while not all(c in poses for c in secuencia) and time.time() - t0 < 10.0:
        rclpy.spin_once(node, timeout_sec=0.2)
    for s in subs:
        node.destroy_subscription(s)

    moveit2 = MoveIt2(
        node=node,
        joint_names=ur.joint_names(),
        base_link_name=ur.base_link_name(),
        end_effector_name=ur.end_effector_name(),
        group_name=ur.MOVE_GROUP_ARM,
        callback_group=ReentrantCallbackGroup(),
    )
    executor = MultiThreadedExecutor(2)
    executor.add_node(node)

    def girar():
        # rclpy suelta un fallo puntual en el wait set de vez en cuando;
        # lo ignoro para que el hilo no se muera a mitad de secuencia
        while rclpy.ok():
            try:
                executor.spin_once(timeout_sec=0.1)
            except Exception:
                pass

    threading.Thread(target=girar, daemon=True).start()
    time.sleep(1.0)

    for color in secuencia:
        if color not in poses:
            node.get_logger().warn(f'No se detecto la pieza {color}, la salto.')
            continue
        p = poses[color]
        node.get_logger().info(f'Voy a por la {color} en ({p.x:.2f}, {p.y:.2f}, {p.z:.2f})...')
        moveit2.move_to_pose(
            position=[p.x, p.y, p.z + 0.25],
            quat_xyzw=[1.0, 0.0, 0.0, 0.0])
        moveit2.wait_until_executed()
        time.sleep(1.0)

    node.get_logger().info('Secuencia terminada.')
    rclpy.shutdown()


if __name__ == '__main__':
    main()
