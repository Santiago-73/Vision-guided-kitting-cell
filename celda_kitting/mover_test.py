import rclpy
import threading
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup
from pymoveit2 import MoveIt2
from pymoveit2.robots import ur


def main():
    rclpy.init()
    node = Node('mover_test')

    # interfaz para comandar el MoveIt que ya esta corriendo
    moveit2 = MoveIt2(
        node=node,
        joint_names=ur.joint_names(),
        base_link_name=ur.base_link_name(),
        end_effector_name=ur.end_effector_name(),
        group_name=ur.MOVE_GROUP_ARM,
        callback_group=ReentrantCallbackGroup(),
    )

    # girar el nodo en segundo plano mientras el brazo se mueve
    executor = MultiThreadedExecutor(2)
    executor.add_node(node)
    threading.Thread(target=executor.spin, daemon=True).start()

    # objetivo fijo: 30 cm por encima de donde esta la pieza roja
    posicion = [0.45, 0.0, 0.3]
    orientacion = [1.0, 0.0, 0.0, 0.0]  # herramienta mirando hacia abajo

    node.get_logger().info('Enviando objetivo al brazo...')
    moveit2.move_to_pose(position=posicion, quat_xyzw=orientacion)
    moveit2.wait_until_executed()
    node.get_logger().info('Movimiento completado.')

    rclpy.shutdown()


if __name__ == '__main__':
    main()
