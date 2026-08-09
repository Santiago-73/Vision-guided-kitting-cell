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

    color = sys.argv[1] if len(sys.argv) > 1 else None
    if color not in COLORES:
        node.get_logger().error("Dime que pieza: roja, verde o azul.")
        rclpy.shutdown()
        return

    pose = {}

    def cb(msg):
        pose['p'] = msg.pose.position

    sub = node.create_subscription(PoseStamped, f'/objetivo_{color}', cb, 10)

    node.get_logger().info(f'Buscando la pieza {color}...')
    t0 = time.time()
    while 'p' not in pose and time.time() - t0 < 10.0:
        rclpy.spin_once(node, timeout_sec=0.2)
    node.destroy_subscription(sub)

    if 'p' not in pose:
        node.get_logger().warn(f'No se detecto la {color}. Relanza la simulacion y prueba otra vez.')
        rclpy.shutdown()
        return

    moveit2 = MoveIt2(
        node=node,
        joint_names=ur.joint_names(),
        base_link_name=ur.base_link_name(),
        end_effector_name=ur.end_effector_name(),
        group_name=ur.MOVE_GROUP_ARM,
        callback_group=ReentrantCallbackGroup(),
    )
    moveit2.planning_time = 5.0
    moveit2.num_planning_attempts = 15

    executor = MultiThreadedExecutor(2)
    executor.add_node(node)

    def girar():
        while rclpy.ok():
            try:
                executor.spin_once(timeout_sec=0.1)
            except Exception:
                pass

    threading.Thread(target=girar, daemon=True).start()
    time.sleep(1.0)

    p = pose['p']
    node.get_logger().info(f'Voy a por la {color} en ({p.x:.2f}, {p.y:.2f}, {p.z:.2f})...')

    # el planificador es aleatorio: reintento hasta que salga un plan bueno
    for intento in range(6):
        traj = moveit2.plan(
            position=[p.x, p.y, p.z + 0.25],
            quat_xyzw=[1.0, 0.0, 0.0, 0.0],
            tolerance_position=0.02,
            tolerance_orientation=0.4,
        )
        if traj is not None:
            moveit2.execute(traj)
            moveit2.wait_until_executed()
            node.get_logger().info('Hecho.')
            break
        node.get_logger().warn(f'Reintento {intento + 1}/6...')
        time.sleep(0.3)
    else:
        node.get_logger().error('No encontro plan. Prueba otra vez.')

    rclpy.shutdown()


if __name__ == '__main__':
    main()
