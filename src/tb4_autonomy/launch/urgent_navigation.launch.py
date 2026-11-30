import os
import tempfile
import xml.etree.ElementTree as ET

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.actions import OpaqueFunction
from launch.actions import LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def launch_setup(context):

    # Obtener argumentos de lanzamiento
    use_sim_time = LaunchConfiguration(
        'use_sim_time'
    ).perform(context)

    battery_topic = LaunchConfiguration(
        'battery_topic'
    ).perform(context)

    # Impedir el uso de bateria artificial en el robot fisico
    if use_sim_time == 'false' and battery_topic != '/battery_state':
        raise RuntimeError(
            'El robot fisico debe utilizar /battery_state'
        )

    # Localizar paquetes instalados
    autonomy_share = get_package_share_directory('tb4_autonomy')
    navigation_share = get_package_share_directory('turtlebot4_navigation')

    # Localizar Behavior Tree original
    bt_xml = os.path.join(
        autonomy_share,
        'behavior_trees',
        'urgent_route.xml'
    )

    # Localizar configuracion Nav2
    nav2_yaml = os.path.join(
        autonomy_share,
        'config',
        'nav2_urgent.yaml'
    )

    # Leer el Behavior Tree
    tree = ET.parse(bt_xml)
    root = tree.getroot()

    # Seleccionar fuente de bateria
    battery_nodes = root.findall('.//IsBatteryLow')

    if not battery_nodes:
        raise RuntimeError(
            'No se encontro IsBatteryLow en el Behavior Tree'
        )

    for node in battery_nodes:
        node.set('battery_topic', battery_topic)

    # Crear XML temporal sin modificar el original
    with tempfile.NamedTemporaryFile(
        mode='wb',
        suffix='.xml',
        prefix='tb4_bt_',
        delete=False
    ) as archivo:

        tree.write(
            archivo,
            encoding='utf-8',
            xml_declaration=True
        )

        bt_temporal = archivo.name

    # Leer configuracion original de Nav2
    with open(nav2_yaml, 'r') as file:
        contenido = file.read()

    # Resolver ruta del Behavior Tree
    marcador = '__TB4_BT_XML__'

    if marcador not in contenido:
        raise RuntimeError(
            'No se encontro el marcador del Behavior Tree'
        )

    contenido = contenido.replace(
        marcador,
        bt_temporal
    )

    # Crear configuracion temporal
    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.yaml',
        prefix='tb4_nav2_',
        delete=False
    ) as archivo:

        archivo.write(contenido)
        yaml_temporal = archivo.name

    # Localizar lanzamiento original TurtleBot4
    nav2_launch = os.path.join(
        navigation_share,
        'launch',
        'nav2.launch.py'
    )

    return [

        LogInfo(
            msg='[TB4] use_sim_time: ' + use_sim_time
        ),

        LogInfo(
            msg='[TB4] Battery topic: ' + battery_topic
        ),

        LogInfo(
            msg='[TB4] Behavior Tree: ' + bt_temporal
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav2_launch),

            launch_arguments={
                'use_sim_time': use_sim_time,
                'params_file': yaml_temporal,
                'namespace': ''
            }.items()
        )
    ]


def generate_launch_description():

    return LaunchDescription([

        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            choices=['true', 'false'],
            description='Utilizar reloj de simulacion'
        ),

        DeclareLaunchArgument(
            'battery_topic',
            default_value='/battery_state',
            choices=['/battery_state', '/battery_state_test'],
            description='Fuente de informacion de bateria'
        ),

        OpaqueFunction(function=launch_setup)

    ])