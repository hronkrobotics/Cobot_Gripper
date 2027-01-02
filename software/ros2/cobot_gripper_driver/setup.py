from setuptools import setup

NAME = 'cobot_gripper_driver'

setup(
    name=NAME,
    version='0.3.0',
    packages=[NAME],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + NAME]),
        ('share/' + NAME, ['package.xml']),
        ('share/' + NAME + '/config', ['config/gripper.yaml']),
        ('share/' + NAME + '/launch', ['launch/gripper.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Haroon Khalid',
    maintainer_email='noreply@hronk.ca',
    description='ROS 2 driver of OLGA Rail, OLGA Link and OLGA Iris',
    license='MIT',
    entry_points={'console_scripts': ['gripper_node = cobot_gripper_driver.gripper_node:main']},
)
