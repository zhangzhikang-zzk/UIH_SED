import logging
import subprocess
import xml.etree.ElementTree as ET

from Util.Logger import Log
from utils import get_hospital_mac_address
from api.MachineInfo import getMachineBySystemId

Log().initLogging()
log = logging.getLogger("UIH.default")


def getProductTypeForMachineList():
    system_id = get_hospital_mac_address()
    log.info("system id %s ", repr(system_id))
    machine_info = getMachineBySystemId(system_id)
    projectType = str(machine_info.get("projectType"))
    log.info(f"projectType: {projectType}")
    return projectType


def get_config_value_for_xml(config_file_path, node_name):
    """
    Get the value of a specific node from config.xml file

    Args:
        config_file_path: Path to config.xml file
        node_name: Name of the node to query

    Returns:
        str: Value of the node, None if not found
    """
    try:
        # Parse XML file
        tree = ET.parse(config_file_path)
        root = tree.getroot()

        # Find the specified node
        node = root.find(".//" + node_name)

        if node is None:
            log.error(f"Node '{node_name}' not found: {config_file_path}")
            return None

        # Return the value of the node
        value = node.text
        log.info(f"Get node value: '{node_name}' = {value}")
        return value

    except Exception as e:
        log.error(f"Failed to read config.xml file: {str(e)}")
        return None


def modify_config_file(config_file_path, node_name, node_new_value):
    try:
        # 解析 XML 文件
        tree = ET.parse(config_file_path)
        root = tree.getroot()

        # 查找并修改 MemSize 节点
        mem_size_node = root.find(".//" + node_name)
        if mem_size_node is not None:
            mem_size_node.text = node_new_value
            log.info(f"Updated to {node_new_value}")
        else:
            log.warning(f"{node_name} node not found")

        # 保存修改回原文件
        tree.write(config_file_path, encoding="utf-8", xml_declaration=True)
        log.info("XML file saved successfully: %s", config_file_path)

    except Exception as e:
        log.error("Error occurred while modifying XML file: %s", str(e))


def get_gen_data_type_from_ini(config_file_path):
    """
    从 RDMConfig.ini 文件中读取 GenDataType 的值
    """
    try:
        with open(config_file_path, 'r') as file:
            for line in file:
                line = line.strip()
                if line.startswith("GenDataType="):
                    return int(line.split("=")[1])
        return None
    except Exception as e:
        log.error(f"Error reading GenDataType from {config_file_path}: {e}")
        return None


def set_gen_data_type_in_ini(config_file_path, new_value):
    """
    修改 RDMConfig.ini 文件中的 GenDataType 值
    """
    try:
        with open(config_file_path, 'r') as file:
            lines = file.readlines()

        with open(config_file_path, 'w') as file:
            for line in lines:
                if line.startswith("GenDataType="):
                    file.write(f"GenDataType={new_value}\n")
                else:
                    file.write(line)

        log.info(f"Updated GenDataType to {new_value} in {config_file_path}")
    except Exception as e:
        log.error(f"Error updating GenDataType in {config_file_path}: {e}")


def ExeAppForReconPCRemoteTool(vbs_script, args):
    try:
        # 将 args 添加到命令列表中
        command = ["cscript", vbs_script]
        if args:
            command.extend(args.split())  # 如果 args 是字符串，按空格分割；如果是列表，可以直接 extend

        result = subprocess.run(
            command,  # 使用更新后的命令列表
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        log.info("VBScript stdout:\n%s", result.stdout)
        if result.stderr:
            log.warning("VBScript stderr:\n%s", result.stderr)

    except subprocess.CalledProcessError as e:
        log.error("VBScript execution failed, exit code: %d", e.returncode)
        log.error("Error message:\n%s", e.stderr)


def run_batch_script(exec_file, args=None, shell=True, check=True, text=False):
    if args is None:
        args = []

    try:
        # 使用 subprocess.run 执行脚本并捕获输出
        result = subprocess.run(
            [exec_file] + args,  # 传递参数
            shell=shell,
            check=check,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=text  # 是否禁用自动解码
        )

        if not text:
            stdout = result.stdout.decode('gbk', errors='replace')
            stderr = result.stderr.decode('gbk', errors='replace')
        else:
            stdout = result.stdout
            stderr = result.stderr

        # 确保 stdout 和 stderr 在记录日志前是安全的
        safe_stdout = stdout.encode('utf-8', errors='replace').decode('utf-8')
        safe_stderr = stderr.encode('utf-8', errors='replace').decode('utf-8')

        # log.info("result标准输出:\n%s", safe_stdout)
        if stderr:
            log.warning("Result error info:\n%s", safe_stderr)

    except subprocess.CalledProcessError as e:
        if not text:
            stderr = e.stderr.decode('gbk', errors='replace')
        else:
            stderr = e.stderr

        safe_stderr = stderr.encode('utf-8', errors='replace').decode('utf-8')
        log.error("Return error code: %d", e.returncode)
        log.error("Return error:\n%s", safe_stderr)


def modify_or_add_config_node(config_file_path, node_name, node_new_value):
    """
    修改XML配置文件中的节点值，如果节点不存在则添加该节点

    Args:
        config_file_path (str): XML配置文件路径
        node_name (str): 节点名称
        node_new_value (str): 新的节点值
    """
    try:
        # 解析XML文件
        tree = ET.parse(config_file_path)
        root = tree.getroot()

        # 查找节点
        node = root.find(node_name)

        if node is not None:
            # 节点存在，修改其值
            node.text = str(node_new_value)
            log.info(f"Modified existing node '{node_name}' to value '{node_new_value}'")
        else:
            # 节点不存在，创建新节点
            new_node = ET.SubElement(root, node_name)
            new_node.text = str(node_new_value)
            log.info(f"Added new node '{node_name}' with value '{node_new_value}'")

        # 保存修改后的文件
        tree.write(config_file_path, encoding='utf-8', xml_declaration=True)
        log.info(f"Successfully updated config file: {config_file_path}")

    except ET.ParseError as e:
        log.error(f"Failed to parse XML file {config_file_path}: {e}")
    except Exception as e:
        log.error(f"Failed to modify config file {config_file_path}: {e}")
