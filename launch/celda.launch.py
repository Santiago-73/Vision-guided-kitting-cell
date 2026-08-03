import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # ruta a tu mundo (ya instalado en el paquete)
    mundo = os.path.join(
        get_package_share_directory('celda_kitting'), 'worlds', 'kitting.sdf')

    # incluir la simulacion de UR con MoveIt, pasandole tu mundo
    ur = get_package_share_directory('ur_simulation_gz')
    simulacion = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ur, 'launch', 'ur_sim_moveit.launch.py')),
        launch_arguments={
            'ur_type': 'ur5e',
            'world_file': mundo,
        }.items(),
    )

    # puente Gazebo -> ROS 2 (color + profundidad)
    puente = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/camara/image@sensor_msgs/msg/Image@gz.msgs.Image',
            '/camara/depth_image@sensor_msgs/msg/Image@gz.msgs.Image',
        ],
        output='screen',
    )

    # nodo de percepcion
    detector = Node(
        package='celda_kitting',
        executable='detector',
        output='screen',
    )

    return LaunchDescription([simulacion, puente, detector])
