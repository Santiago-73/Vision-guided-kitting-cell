import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'celda_kitting'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.sdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Santiago Espinosa García',
    maintainer_email='216517194+Santiago-73@users.noreply.github.com',
    description='Vision-guided kitting cell',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'detector = celda_kitting.detector:main',
            'pick = celda_kitting.pick:main',
        ],
    },
)
