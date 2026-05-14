# coding=utf-8
# 设计文档： https://uih.feishu.cn/docx/RZ3Wd8xPVo9MYdx4BKscNj91nce
import pdb
import os
import logging
import shutil
import time
import subprocess
import CTCIPipelineCommon
import CopyLog
import json

from Settings import CTCIInfo
from api.JobHistory import getJobHistoryById, editJobHistory
from api.DiskOperate import backup_file_path_with_rename, copy_path_with_directory_check
from Util.Logger import Log
from CopyLog import copyNotAirCalibrationTable
from OpenSim.Common import getProductTypeForMachineList
from OpenSim.Common import get_config_value_for_xml, modify_config_file, modify_or_add_config_node
from OpenSim.Common import get_gen_data_type_from_ini, set_gen_data_type_in_ini
from OpenSim.Common import ExeAppForReconPCRemoteTool, run_batch_script
from OpenSim.PlatformConfigManager import PlatformConfigManager
from OpenSim.setCurrentMachineName import set_current_machine_name
from OpenSim.OpenSimSpecificConfiguration import login_rdm_pc, login_recon_pc
from OpenSim.OpenSimCalibrationWorkFlowConfig import opensim_calibration_workflow_config
from Tools.copyCalibrationTable import check_OS_type
from OpenSim.OpenSimConfigForUHD.OpenSimConfigForUHD import deploy_to_reconpc_for_linuxOS

Log().initLogging()
log = logging.getLogger("UIH.default")

exec_file = r"E:\AUTO-CI\AutoClient\BatScripts\xcopyToRDMTool.bat"
vbs_script = r"E:\AUTO-CI\AutoClient\BatScripts\ExeAppForReconPCRemoteTool.vbs"  # cmd 参数 /c
product_type = getProductTypeForMachineList()
config_manager = PlatformConfigManager(
    platform_config_path="E:/AUTO-CI/AutoClient/OpenSim/platform_config.yaml",
    field_types_path="E:/AUTO-CI/AutoClient/OpenSim/field_types.yaml"
)


def set_python_environment_standalone():
    src = r"\\testdataserver\CTVersion\OpenSim\Common\PythonWhl"
    dis = r"E:\AUTO-CI\SWD\RDMPythonConfig\PythonWhl"

    # 1. 检查目标目录是否存在，不存在则创建
    if not os.path.exists(dis):
        os.makedirs(dis)
        log.info(f"mkdir: {dis}")
    else:
        log.info(f"Exists: {dis}")

    # 2. 将 src 中的所有内容复制到 dis 中（覆盖已有内容）
    try:
        # 如果目标目录中已有内容，先清空
        if os.path.exists(dis) and os.listdir(dis):
            shutil.rmtree(dis)
            os.makedirs(dis)
            log.info(f"Dir cleaned: {dis}")

        # 复制文件夹内容
        for item in os.listdir(src):
            s = os.path.join(src, item)
            d = os.path.join(dis, item)
            if os.path.isdir(s):
                shutil.copytree(s, d)
            else:
                shutil.copy2(s, d)
        log.info(f"Copy file finished: {src} -> {dis}")
    except Exception as e:
        log.error(f"Copy file failed: {e}")
        return

    # 3. 进入 dis 目录并执行 pip install 命令
    wheel_files = [
        "protobuf-6.30.2-py3-none-any.whl",
        "pydicom-3.0.1-py3-none-any.whl",
        "numpy-2.2.0rc1-cp312-cp312-win_amd64.whl"
    ]

    current_dir = os.getcwd()
    try:
        os.chdir(dis)
        log.info(f"cd {dis}")

        for wheel in wheel_files:
            wheel_path = os.path.join(dis, wheel)
            if not os.path.isfile(wheel_path):
                log.error(f"File not exists: {wheel}")
                continue

            log.info(f"Installing: {wheel}")
            result = subprocess.run(
                ["python", "-m", "pip", "install", wheel_path],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            log.info("Installed: \n%s", result.stdout)

    except subprocess.CalledProcessError as e:
        log.error(f"pip install failed: {e.stderr}")
    finally:
        os.chdir(current_dir)
        log.info(f"cd: {current_dir}")


def set_python_environment_standalone2():
    source_path = r"\\testdataserver\CTVersion\OpenSim\Common\Python312"
    target_path = r"C:\Python312"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    copy_path_with_directory_check(source_path, target_path)


def set_python_environment():
    exec_file_special = r"E:\AUTO-CI\AutoClient\BatScripts\CSimulatorRDMTool.bat"

    try:
        log.info("Start Scripts: %s", exec_file_special)

        # 使用 subprocess.run 执行脚本并捕获输出
        result = subprocess.run(
            [exec_file_special],
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True  # 确保输出为字符串而非 bytes
        )

        log.info("Success!")
        log.debug("Stand output:\n%s", result.stdout)

    except subprocess.CalledProcessError as e:
        log.error("Failed, error code: %d", e.returncode)
        log.error("Error information:\n%s", e.stderr)


def set_relay_on_file():
    source_path = fr"\\testdataserver\CTVersion\OpenSim\Common\LocalFile"
    target_path = r"\\192.168.0.201\D$\UIH\LocalFile"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)

    source_path = fr"\\testdataserver\CTVersion\OpenSim\Common\Simulator"
    target_path = r"\\192.168.0.201\D$\UIH\bin\Simulator"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)


def set_relay_on_file2():
    source_path = r"\\testdataserver\CTVersion\OpenSim\Common\LocalFile"
    target_path = r"D:\UIH\LocalFile"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    # copy_path_with_directory_check(source_path, target_path)
    os.system(
        fr"call robocopy {source_path} {target_path} /E /MT /R:3 /COPY:DAT /NFL /NDL")

    source_path = r"\\testdataserver\CTVersion\OpenSim\Common\Simulator"
    target_path = r"D:\UIH\bin\Simulator"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    # copy_path_with_directory_check(source_path, target_path)
    os.system(
        fr"call robocopy {source_path} {target_path} /E /MT /R:3 /COPY:DAT /NFL /NDL")


def isStandaloneForRDM():
    ip_address = "192.168.0.201"
    try:
        result = subprocess.run(
            ["ping", "-n", "1", ip_address],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=True,
            timeout=5  # 设置最大等待 5 秒
        )

        # 解析标准输出内容
        output = result.stdout.decode('gbk', errors='replace')
        if "无法访问目标主机" in output or "Destination host unreachable" in output:
            log.error("Ping failed, error: %s", output)
            return True  # 是单机

        if result.returncode == 0:
            log.info("Ping succeeded, output: %s", output)
            return False  # 不是单机
        else:
            log.error("Ping failed, error: %s", result.stderr.decode('gbk', errors='replace'))
            return True  # 是单机

    except subprocess.CalledProcessError as e:
        log.error("Ping failed, error: %s", e.stderr.decode('gbk', errors='replace'))
        return True  # 如果ping失败，是单机模式
    

def isExistReconPC():
    ip_address = "192.168.0.221"
    try:
        result = subprocess.run(
            ["ping", "-n", "1", ip_address],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=True,
            timeout=5  # 设置最大等待 5 秒
        )

        # 解析标准输出内容
        output = result.stdout.decode('gbk', errors='replace')
        if "无法访问目标主机" in output or "Destination host unreachable" in output:
            log.error("Ping failed, error: %s", output)
            return False  # 不存在Recon PC

        if result.returncode == 0:
            log.info("Ping succeeded, output: %s", output)
            return True  # 存在Recon PC
        else:
            log.error("Ping failed, error: %s", result.stderr.decode('gbk', errors='replace'))
            return False  # 不存在Recon PC

    except subprocess.CalledProcessError as e:
        log.error("Ping failed, error: %s", e.stderr.decode('gbk', errors='replace'))
        return False  # 如果ping失败，不存在Recon PC


def modify_rdm_config_file():
    global product_type
    config_file_path = r"D:\UIH\appdata\CT\Recon\ReconMonitor\ReconMonitorConfig.xml"
    node_name = "MemSize"
    # 单机机器配置为32G, 分机配置为96G
    if product_type in ["U22", "U64"]:
        node_new_value = "32"
    elif product_type in ["U66A"]:
        node_new_value = "128"
    else:
        node_new_value = "96"
    modify_config_file(config_file_path, node_name, node_new_value)

    node_name = "RawDiskCapacitySize"
    node_new_value = "1000"
    modify_config_file(config_file_path, node_name, node_new_value)

    # 修改模拟供数模式
    scr_file = rf"\\testdataserver\CTVersion\OpenSim\{product_type}\appdata\CT\Recon\RDM\RDMConfig.ini"
    dst_file = r"D:\UIH\appdata\CT\Recon\RDM\RDMConfig.ini"
    copy_path_with_directory_check(scr_file, dst_file)


def modify_rdm_config_file2():
    global product_type
    # 云平台与真机的硬件配置不一致，需要修改
    source_path = fr"\\testdataserver\CTVersion\OpenSim\{product_type}\appdata\CT\Recon\ReconMonitor\ReconMonitorConfig.xml"
    target_path = r"\\192.168.0.201\D$\UIH\appdata\CT\Recon\ReconMonitor\ReconMonitorConfig.xml"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)

    # 修改模拟供数模式
    source_path = rf"\\testdataserver\CTVersion\OpenSim\{product_type}\appdata\CT\Recon\RDM\RDMConfig.ini"
    target_path = r"\\192.168.0.201\D$\UIH\appdata\CT\Recon\RDM\RDMConfig.ini"
    rdm_manager_supply_data_mode = config_manager.get_field_value("OpenSim", product_type,
                                                                  "rdm_manager.rdm_manager_supply_data_mode")
    # 读取 GenDataType 的当前值
    gen_data_type_current = get_gen_data_type_from_ini(source_path)
    # 判断是否需要修改
    if gen_data_type_current != rdm_manager_supply_data_mode:
        log.info(
            f"GenDataType ({gen_data_type_current}) does not match rdm_manager_supply_data_mode ({rdm_manager_supply_data_mode}). Updating...")
        # 修改 GenDataType 的值
        set_gen_data_type_in_ini(source_path, rdm_manager_supply_data_mode)
    else:
        log.info("GenDataType already matches rdm_manager_supply_data_mode.")
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)


def modify_scheduler_mode():
    global product_type
    rdm_manager_enable_schedule_mode = config_manager.get_field_value("OpenSim", product_type,
                                                                      "rdm_manager.rdm_manager_enable_schedule")
    log.info(f"rdm_manager_enable_schedule_mode: {rdm_manager_enable_schedule_mode}")
    if rdm_manager_enable_schedule_mode == "new":
        # 修改Console PC上的配置文件，D:\UIH\appdata\pipeline\config\mcsf_pfJob_dispatch.xml
        src_path = rf"\\testdataserver\CTVersion\OpenSim\{product_type}\appdata\pipeline\config_new\config\mcsf_pfJob_dispatch.xml"
        dist_path = r"D:\UIH\appdata\pipeline\config\mcsf_pfJob_dispatch.xml"
        log.info(f"src_path: {src_path}, dist_path: {dist_path}")
        copy_path_with_directory_check(src_path, dist_path)

        # 修改调度方式, 修改新调度, SC 修改
        new_scheduler_sc = r"D:\UIH\appdata\CT\SystemController\SystemParameterVariable.xml"
        node_name = "EnableNewSchedule"
        node_new_value = "true"
        # modify_config_file(new_scheduler_sc, node_name, node_new_value)
        modify_or_add_config_node(new_scheduler_sc, node_name, node_new_value)
    else:
        src_path = rf"\\testdataserver\CTVersion\OpenSim\{product_type}\appdata\pipeline\config_old\config\mcsf_pfJob_dispatch.xml"
        dist_path = r"D:\UIH\appdata\pipeline\config\mcsf_pfJob_dispatch.xml"
        log.info(f"src_path: {src_path}, dist_path: {dist_path}")
        copy_path_with_directory_check(src_path, dist_path)

        old_scheduler_sc = r"D:\UIH\appdata\CT\SystemController\SystemParameterVariable.xml"
        node_name = "EnableNewSchedule"
        node_new_value = "false"
        modify_config_file(old_scheduler_sc, node_name, node_new_value)


def modify_pipeline():
    # CSimulator 虚拟机只有 201，没有 221, 因此, 修改 ConsolePC 上的配置文件
    new_scheduler_sc = r"D:\UIH\appdata\CT\Recon\Pipeline\config\ReconPipelineConfig\02_Axial_NewBone_Mar.xml"
    node_name = "HostName"
    node_new_value = "SlaveSystemManager1"
    modify_config_file(new_scheduler_sc, node_name, node_new_value)


def modify_CTR_DataWarehouse():
    # 单机无需修改
    # 只有Draco\Lynx需要修改, 这两种产品不可能是单机
    pass


def modify_CTR_DataWarehouse2():
    # 修改Console PC上的配置文件，D:\UIH\appdata\systemmanager\config\SystemManagerStartProcess.xml
    global product_type
    if product_type in ["UDS", "UHD"]:
        source_path = fr"\\testdataserver\CTVersion\OpenSim\{product_type}\appdata\systemmanager\config\SystemManagerStartProcess.xml"
        target_path = r"D:\UIH\appdata\systemmanager\config\SystemManagerStartProcess.xml"
        log.info(f"source_path: {source_path}, target_path: {target_path}")
        # run_batch_script(exec_file, [source_path, target_path], text=False)
        copy_path_with_directory_check(source_path, target_path)


def set_simulator_data_generation_method():
    # config_file_path = r"D:\UIH\LocalFile\config.xml"
    # node_name = "level"
    # node_new_value = "2"
    # modify_config_file(config_file_path, node_name, node_new_value)

    source_path = fr"\\testdataserver\CTVersion\OpenSim\Common\LocalFile\config.xml"
    target_path = r"D:\UIH\LocalFile\config.xml"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    # copy_path_with_directory_check(source_path, target_path)


def set_simulator_data_generation_method2():
    global product_type
    source_path = fr"\\testdataserver\CTVersion\OpenSim\Common\LocalFile\config.xml"

    rdm_manager_simulation_data_generation_level = config_manager.get_field_value("OpenSim", product_type,
                                                                                  "rdm_manager.rdm_manager_simulation_data_generation_level")
    public_disk_simulation_data_generation_level = get_config_value_for_xml(source_path, "level")
    log.info(f"rdm_manager_simulation_data_generation_level: {rdm_manager_simulation_data_generation_level}, "
             f"public_disk_simulation_data_generation_level: {public_disk_simulation_data_generation_level}")
    if rdm_manager_simulation_data_generation_level != public_disk_simulation_data_generation_level:
        # 修改调度方式, 修改新调度, SC 修改
        new_xml_sc = fr"\\testdataserver\CTVersion\OpenSim\Common\LocalFile\config.xml"
        node_name = "level"
        node_new_value = str(rdm_manager_simulation_data_generation_level)
        modify_config_file(new_xml_sc, node_name, node_new_value)
    else:
        log.info(
            "RDM_Manager_Simulation_Data_Generation_Level is equal to Public_Disk_Simulation_Data_Generation_Level")

    # 在D:\UIH\LocalFile\config.xml中，已经在 配置程序依赖文件 步骤中，完成拷贝, 再次修改值。
    target_path = r"\\192.168.0.201\D$\UIH\LocalFile\config.xml"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)


def set_raw_data_format_relay_on_config_file():
    global product_type
    source_path = fr"\\testdataserver\CTVersion\OpenSim\{product_type}\CI_RDM"
    target_path = r"E:\CI_RDM"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    copy_path_with_directory_check(source_path, target_path)


def set_detangle():
    global product_type
    source_path = fr"\\testdataserver\CTVersion\OpenSim\{product_type}\LocalFile\DetAngle"
    target_path = r"D:\UIH\LocalFile\DetAngle"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    copy_path_with_directory_check(source_path, target_path)


def set_detangle2():
    global product_type
    source_path = fr"\\testdataserver\CTVersion\OpenSim\{product_type}\LocalFile\DetAngle"
    target_path = r"\\192.168.0.201\D$\UIH\LocalFile\DetAngle"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)


def set_raw_data_format_relay_on_config_file2():
    global product_type
    source_path = fr"\\testdataserver\CTVersion\OpenSim\{product_type}\CI_RDM"
    target_path = r"\\192.168.0.201\E$\CI_RDM"
    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)


def close_ReconSW():
    # 先启动 UnityRDMGenData.exe
    args = r"D:\UIH\bin\OneClickCleanupTask.bat"
    ExeAppForReconPCRemoteTool(vbs_script, args)
    time.sleep(3)


def restartReconSW_bak():
    os.system(r"E:\AUTO-CI\AutoClient\BatScripts\schtasksForStartReconSW.bat")


def restartReconSW():
    try:
        bat_script = r"E:\AUTO-CI\AutoClient\BatScripts\schtasksForStartReconSW.bat"
        process = subprocess.Popen(
            [bat_script],
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        log.info("Restart ReconSW script started with PID: %d, waiting for completion...", process.pid)
        # 等待进程完成
        stdout, stderr = process.communicate()
        if process.returncode == 0:
            log.info("Restart ReconSW script completed successfully")
        else:
            log.error("Restart ReconSW script failed with exit code: %d", process.returncode)
            log.error("Error output: %s", stderr)
    except Exception as e:
        log.error("Failed to execute restart ReconSW script: %s", str(e))


def replace_dll():
    source_path = r"\\testdataserver\CTVersion\OpenSim\Common\UnityRDMGenData"
    target_path = r"\\192.168.0.201\D$\UIH\bin"

    # 先检查并终止远程机器上的 UnityRDMGenData.exe 进程，避免共享冲突
    remote_ip = "192.168.0.201"
    username = "UIH"
    password = "password"
    process_name = "UnityRDMGenData.exe"
    
    try:
        kill_cmd = f'taskkill /S {remote_ip} /U {username} /P {password} /IM {process_name} /F'
        log.info(f"Attempting to kill {process_name} on {remote_ip}")
        result = subprocess.run(kill_cmd, shell=True, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            log.info(f"Successfully killed {process_name} on {remote_ip}")
            time.sleep(2)  # 等待进程完全退出
        else:
            # 进程不存在时 taskkill 会返回非0，这是正常情况
            log.info(f"{process_name} not running on {remote_ip} or already terminated")
    except Exception as e:
        log.warning(f"Failed to kill {process_name} on {remote_ip}: {e}")

    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)


def replace_dll2():
    source_path = r"\\testdataserver\CTVersion\OpenSim\Common\UnityRDMGenData"
    target_path = r"D:\UIH\bin"
    
    # 先检查并终止本地的 UnityRDMGenData.exe 进程，避免共享冲突
    process_name = "UnityRDMGenData.exe"
    try:
        kill_cmd = f'taskkill /IM {process_name} /F'
        log.info(f"Attempting to kill {process_name}")
        result = subprocess.run(kill_cmd, shell=True, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            log.info(f"Successfully killed {process_name}")
            time.sleep(2)  # 等待进程完全退出
        else:
            # 进程不存在时 taskkill 会返回非0，这是正常情况
            log.info(f"{process_name} not running or already terminated")
    except Exception as e:
        log.warning(f"Failed to kill {process_name}: {e}")

    log.info(
        f"source_path: {source_path}, target_path: {target_path}")
    os.system(
        fr"call robocopy {source_path} {target_path} /E /MT /R:3 /COPY:DAT /NFL /NDL")


def set_recon_sw_restart_script():
    source_path = fr"\\testdataserver\CTVersion\AUTO-CI\AutoClient\BatScripts\OneClickReconSW.bat"
    target_path = r"\\192.168.0.201\D$\UIH\bin\OneClickReconSW.bat"

    log.info(f"source_path: {source_path}, target_path: {target_path}")
    run_batch_script(exec_file, [source_path, target_path], text=False)


def close_CT_SW():
    OneClickCleanup = r"D:\UIH\bin\OneClickCleanupTask.bat"
    os.system(OneClickCleanup)
    time.sleep(3)


def start_UnityRDMGenData_exe():
    """Start UnityRDMGenData.exe and keep the CMD window open"""
    try:
        os.chdir(r"D:\UIH\bin")
        log.info(f"Changed directory to: {os.getcwd()}")
        # Start CMD window to run EXE (/k means keep window open after execution)
        process = subprocess.Popen(
            ["cmd", "/k", "UnityRDMGenData.exe"],
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        log.info(f"Started UnityRDMGenData.exe, PID: {process.pid}")

        # Wait for 5 seconds
        time.sleep(5)

        # Check if process is still running
        if process.poll() is None:
            log.info("UnityRDMGenData.exe is still running")
        else:
            log.info("UnityRDMGenData.exe has finished with exit code: %d", process.returncode)

        # Continue with subsequent code
        log.info("5-second wait completed, continuing execution...")

    except Exception as e:
        log.error(f"Failed to start UnityRDMGenData.exe: {e}")


def regist_schtasks_for_unity_rdm_gen_data():
    """
    注册计划任务，每1分钟执行一次 startUnityRDMGenData.bat
    确保产数进程 UnityRDMGenData.exe 常驻
    """
    task_name = "StartUnityRDMGenData"
    bat_path = r"E:\AUTO-CI\AutoClient\BatScripts\startUnityRDMGenData.bat"

    try:
        # 先删除已存在的任务
        delete_cmd = f'schtasks /Delete /TN "{task_name}" /F'
        subprocess.run(delete_cmd, shell=True, capture_output=True)

        # 创建计划任务：每1分钟执行一次，使用SYSTEM账户，最高权限
        create_cmd = (
            f'schtasks /Create /TN "{task_name}" /TR "{bat_path}" '
            f'/SC MINUTE /MO 1 /RU SYSTEM /RL HIGHEST /F'
        )
        log.info(f"Registering scheduled task: {task_name}")
        result = subprocess.run(create_cmd, shell=True, capture_output=True, text=True, timeout=60)

        if result.returncode == 0:
            log.info(f"Successfully registered scheduled task: {task_name}")
        else:
            log.error(f"Failed to register scheduled task: {result.stderr}")
    except subprocess.TimeoutExpired:
        log.error("Timeout while registering scheduled task")
    except Exception as e:
        log.error(f"Error registering scheduled task: {e}")


def regist_schtasks_for_unity_rdm_gen_data_to_reconpc():
    """
    在远程机器 192.168.0.201 (ReconPC) 上注册计划任务
    每1分钟执行一次，确保产数进程 UnityRDMGenData.exe 常驻
    """
    remote_ip = "192.168.0.201"
    username = "UIH"
    password = "password"
    task_name = "StartUnityRDMGenData"
    
    # 本地 bat 脚本路径
    local_bat_path = r"E:\AUTO-CI\AutoClient\BatScripts\startUnityRDMGenData.bat"
    # 远程机器上的 bat 脚本路径
    remote_bat_unc_path = fr"\\{remote_ip}\D$\UIH\bin\startUnityRDMGenData.bat"
    remote_bat_local_path = r"D:\UIH\bin\startUnityRDMGenData.bat"

    try:
        # 1. 先将 bat 脚本复制到远程机器
        log.info(f"Copying bat script to remote machine: {remote_bat_unc_path}")
        copy_cmd = f'copy /Y "{local_bat_path}" "{remote_bat_unc_path}"'
        copy_result = subprocess.run(copy_cmd, shell=True, capture_output=True, text=True, timeout=30)
        if copy_result.returncode != 0:
            log.error(f"Failed to copy bat script: {copy_result.stderr}")
            return
        log.info("Bat script copied successfully")

        # 2. 删除远程机器上已存在的任务
        delete_cmd = (
            f'schtasks /Delete /S {remote_ip} /U {username} /P {password} '
            f'/TN "{task_name}" /F'
        )
        subprocess.run(delete_cmd, shell=True, capture_output=True, timeout=30)

        # 3. 在远程机器上创建计划任务
        # 使用指定用户运行，避免 SYSTEM 账户在远程机器上的权限问题
        create_cmd = (
            f'schtasks /Create /S {remote_ip} /U {username} /P {password} '
            f'/TN "{task_name}" /TR "{remote_bat_local_path}" '
            f'/SC MINUTE /MO 1 /RU {username} /RP {password} /RL HIGHEST /F'
        )
        log.info(f"Registering scheduled task on remote machine {remote_ip}: {task_name}")
        result = subprocess.run(create_cmd, shell=True, capture_output=True, text=True, timeout=60)

        if result.returncode == 0:
            log.info(f"Successfully registered scheduled task on {remote_ip}: {task_name}")
        else:
            log.error(f"Failed to register scheduled task on {remote_ip}: {result.stderr}")
    except subprocess.TimeoutExpired:
        log.error(f"Timeout while registering scheduled task on {remote_ip}")
    except Exception as e:
        log.error(f"Error registering scheduled task on {remote_ip}: {e}")


def setConfigForCSimulator(machine_name, ci_id):
    global product_type
    log.info(f"machine_name: {machine_name}")
    log.info(f"product_type: {product_type}")

    # 检查机器是否启用一键配置
    if not config_manager.is_machine_enabled_for_onekey_config("OpenSim", machine_name):
        log.info(f"Machine {machine_name} is not enabled for OneKeyConfig, skipping...")
        return

    # 拷贝校正表, 针对U66A 和 U66B
    if product_type in ["U66A", "U66B"]:
        copyNotAirCalibrationTable(machine_name)

    try:
        if machine_name.lower().startswith("opensim"):
            # 如果机器名称以 "OpenSim" 开头，则执行以下操作
            log.info("Machine name starts with 'OpenSim', executing special configuration...")
            try:
                opensim_calibration_workflow_config(machine_name)
            except Exception as e:
                log.error(f"opensim_calibration_workflow_config failed: {e}")
            set_current_machine_name(machine_name)  # 设置当前机器名称, For changhui to AutoTest
            close_CT_SW()
            if isStandaloneForRDM():
                log.info("This machine is a standalone machine, skipping RDM configuration.")
                # set_python_environment_standalone()
                set_python_environment_standalone2()
                set_relay_on_file2()
                # 修改RDM配置文件
                modify_rdm_config_file()
                # 单机不修改pipeline
                # modify_pipeline()
                # 修改调度方式, 默认使用新调度方式
                # modify_scheduler_mode()
                # 修改CTR.DataWarehouse
                # modify_CTR_DataWarehouse()
                # 修改模拟数据生成方式, 无需单独配置, 已经在LocalFile中, 属于common项.
                # set_simulator_data_generation_method()
                # 拷贝DetAngle文件
                set_detangle()
                # 修改生数据格式依赖的配置文件
                set_raw_data_format_relay_on_config_file()
                # 替换 dll
                replace_dll2()
                # 重启大软件
                CTCIPipelineCommon.restartZH()
                # start_UnityRDMGenData_exe() # 已添加到OneclickStartup
                # 在计划启动任务中, 注册产数进程UnityRDMGenData.exe 为自启动
                regist_schtasks_for_unity_rdm_gen_data()
            else:
                log.info("This machine is not a standalone machine, executing RDM configuration.")
                REMOTE_IP = "192.168.0.201"
                if product_type in ["UHD"] and check_OS_type(REMOTE_IP) == "Linux":
                    deploy_to_reconpc_for_linuxOS(product_type)
                else:   
                    close_ReconSW()
                    # 配置python环境
                    set_python_environment()
                    # 配置程序依赖文件
                    set_relay_on_file()
                    # 修改RDM配置文件
                    modify_rdm_config_file2()
                    # 不存在reconpc 192.168.0.221时, 需要执行特殊配置
                    if not isExistReconPC():
                        # 修改pipeline
                        modify_pipeline()
                        # 修改CTR.DataWarehouse
                        modify_CTR_DataWarehouse2()
                    # 修改模拟数据生成方式, 无需单独配置, 已经在LocalFile中, 属于common项.
                    # set_simulator_data_generation_method2()
                    # 拷贝DetAngle文件
                    set_detangle2()
                    # 修改生数据格式依赖的配置文件
                    set_raw_data_format_relay_on_config_file2()
                    # 替换 dll
                    replace_dll()
                    # 修改调度方式, 默认使用新调度方式
                    # modify_scheduler_mode()
                    # 重启大软件
                    CTCIPipelineCommon.restartZH()
                    # 分机机器无法自启动
                    try:
                        login_rdm_pc()
                    except Exception as e:
                        log.error(repr(e))
                    try:
                        login_recon_pc()
                    except Exception as e:
                        log.error(repr(e))
                    # 重启ReconSW
                    restartReconSW()
                    # 注册远程机器192.168.0.201的计划任务, 确保产数进程 UnityRDMGenData.exe 常驻
                    regist_schtasks_for_unity_rdm_gen_data_to_reconpc()
                    
        else:
            log.warning("Machine name does not start with 'OpenSim', skipping special configuration.")

    except Exception as e:
        log.error("Error occurred: " + str(e))

# if __name__ == "__main__":
#     # CSimulator 机器特殊配置
#     machine_name = "CSimulator09"
#     setConfigForCSimulator(machine_name)
