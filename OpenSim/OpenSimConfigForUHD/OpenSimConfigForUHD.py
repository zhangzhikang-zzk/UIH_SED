import os
import sys
import logging
import glob
import subprocess
from concurrent.futures import ThreadPoolExecutor

path = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.append(path)

from Util.Logger import Log
from Tools.copyCalibrationTable import check_OS_type, create_directory

Log().initLogging()
log = logging.getLogger("UIH.default")
opensimlog = logging.getLogger("UIH.OpenSimLog")

REMOTE_IP = "192.168.0.201"
LOGIN_INFO = {
    "user": "root",
    "host": REMOTE_IP,
    "pwd": "123456"
}

PSCP = r"E:\AUTO-CI\AutoClient\Tools\pscp.exe"
PLINK = r"E:\AUTO-CI\AutoClient\Tools\plink.exe"

# src -> dst 拷贝配置，{product_type} 占位符在运行时替换
COPY_TASKS = [
    (r"\\testdataserver\CTVersion\OpenSim\Common\LocalFile",
     "/home/uih/UIH"),
    (r"\\testdataserver\CTVersion\OpenSim\Common\Simulator",
     "/home/uih/UIH/bin/Simulator"),
    (r"\\testdataserver\CTVersion\OpenSim\{product_type}\appdata\CT\Recon\ReconMonitor\ReconMonitorConfig.xml",
     "/home/uih/UIH/appdata/CT/Recon/ReconMonitor/ReconMonitorConfig.xml"),
    (r"\\testdataserver\CTVersion\OpenSim\{product_type}\appdata\CT\Recon\RDM\RDMConfig.ini",
     "/home/uih/UIH/appdata/CT/Recon/RDM/RDMConfig.ini"),
    (r"\\testdataserver\CTVersion\OpenSim\{product_type}\LocalFile\DetAngle",
     "/home/uih/UIH/LocalFile/DetAngle"),
    (r"\\testdataserver\CTVersion\OpenSim\{product_type}\CI_RDM",
     "/home/uih/CI_RDM/GenData"),
    (r"\\testdataserver\CTVersion\OpenSim\Common\UnityRDMGenData",
     "/home/uih/UIH/bin"),
]


# ==================== 远程命令 ====================

def subprocess_call(cmdstr):
    try:
        ret_code = subprocess.call(cmdstr, shell=True)
        if ret_code < 0:
            log.info(f"cmd was terminated by signal, ret_code: {ret_code}.")
    except OSError as e:
        log.error(f"Execution failed: {e.strerror}.")
    return ret_code


def _plink_cmd(remote_cmd, login_info=LOGIN_INFO):
    """在远程 Linux 主机上执行命令"""
    cmd_prefix = f"{login_info['user']}@{login_info['host']} -pw {login_info['pwd']}"
    cmd = f'"{PLINK}" -ssh -batch {cmd_prefix} {remote_cmd}'
    opensimlog.info(f"[plink] cmd = {cmd}")
    return subprocess_call(cmd)


# ==================== 关闭 / 启动 Recon SW ====================

def stop_recon_sw(login_info=LOGIN_INFO):
    """关闭 Recon SW: pkill -9 Mcsf; sleep 2s"""
    log.info("[stop_recon_sw] 正在关闭 Recon SW ...")
    opensimlog.info("[stop_recon_sw] 正在关闭 Recon SW ...")
    ret = _plink_cmd("pkill -9 Mcsf; sleep 2", login_info)
    opensimlog.info(f"[stop_recon_sw] ret = {ret}")
    return ret


def start_recon_sw(login_info=LOGIN_INFO):
    """启动 Recon SW: cd /home/uih/UIH/bin; ./startup_reconpc1.sh"""
    log.info("[start_recon_sw] 正在启动 Recon SW ...")
    opensimlog.info("[start_recon_sw] 正在启动 Recon SW ...")
    ret = _plink_cmd("cd /home/uih/UIH/bin && ./startup_reconpc1.sh", login_info)
    opensimlog.info(f"[start_recon_sw] ret = {ret}")
    return ret


# ==================== 文件拷贝 ====================

def _pscp_copy(src, dst_remote, login_info=LOGIN_INFO, retry=3):
    """
    使用 pscp 将本地 src 递归拷贝到远程 dst_remote。
    支持目录和单个文件。
    """
    remote_target = f"{login_info['user']}@{login_info['host']}:{dst_remote}"
    cmd = f'"{PSCP}" -r -pw {login_info["pwd"]} "{src}" {remote_target}'

    for attempt in range(1, retry + 1):
        ret = subprocess_call(cmd)
        if ret == 0:
            log.info(f"[_pscp_copy] 拷贝成功: {src} -> {dst_remote}")
            opensimlog.info(f"[_pscp_copy] 拷贝成功: {src} -> {dst_remote}")
            return True
        log.warning(f"[_pscp_copy] 拷贝失败 (attempt {attempt}/{retry}), ret={ret}")
        opensimlog.warning(f"[_pscp_copy] 拷贝失败 (attempt {attempt}/{retry}), ret={ret}")
    log.error(f"[_pscp_copy] 拷贝最终失败: {src} -> {dst_remote}")
    opensimlog.error(f"[_pscp_copy] 拷贝最终失败: {src} -> {dst_remote}")
    return False


def _copy_single_task(src, dst, login_info, retry=3):
    """
    执行单条拷贝任务。
    - src 为文件: 确保远程父目录存在后直接拷贝。
    - src 为目录: 递归枚举所有文件，逐文件拷贝（大文件可独立重试，不影响其他文件）。
    """
    src_local = src.replace("/", os.sep)  # 兼容混用斜杠的路径

    if os.path.isfile(src_local):
        # 单文件拷贝
        if "." in os.path.basename(dst):
            remote_dir = dst.rsplit("/", 1)[0]
        else:
            remote_dir = dst
        ret = create_directory(remote_dir, login_info)
        if ret != 0:
            log.error(f"[_copy_single_task] 创建远程目录失败: {remote_dir}, ret={ret}")
            opensimlog.error(f"[_copy_single_task] 创建远程目录失败: {remote_dir}, ret={ret}")
            return False
        return _pscp_copy(src_local, dst, login_info, retry)

    if os.path.isdir(src_local):
        # 目录拷贝：枚举所有文件，逐文件独立拷贝
        all_files_raw = glob.glob(os.path.join(src_local, "**", "*"), recursive=True)
        all_files = []
        for f in all_files_raw:
            if os.path.isfile(f):
                all_files.append(f)

        if not all_files:
            log.warning(f"[_copy_single_task] 目录为空或无文件: {src_local}")
            opensimlog.warning(f"[_copy_single_task] 目录为空或无文件: {src_local}")
            return True

        all_success = True
        created_dirs = set()  # 避免对同一目录重复执行 mkdir
        for file_path in all_files:
            # 计算相对路径，保持层级结构
            rel_path = os.path.relpath(file_path, src_local).replace(os.sep, "/")
            remote_file_dst = dst.rstrip("/") + "/" + rel_path
            remote_dir = remote_file_dst.rsplit("/", 1)[0]
            if remote_dir not in created_dirs:
                ret = create_directory(remote_dir, login_info)
                if ret != 0:
                    log.error(f"[_copy_single_task] 创建远程目录失败: {remote_dir}, ret={ret}")
                    opensimlog.error(f"[_copy_single_task] 创建远程目录失败: {remote_dir}, ret={ret}")
                    all_success = False
                    continue
                created_dirs.add(remote_dir)
            if not _pscp_copy(file_path, remote_file_dst, login_info, retry):
                all_success = False
        return all_success

    # src 在本地不存在（网络共享路径），回退到原有方式
    opensimlog.info(f"[_copy_single_task] src 不是本地路径，使用 pscp -r 直接拷贝: {src}")
    if "." in os.path.basename(dst):
        remote_dir = dst.rsplit("/", 1)[0]
    else:
        remote_dir = dst
    ret = create_directory(remote_dir, login_info)
    if ret != 0:
        log.error(f"[_copy_single_task] 创建远程目录失败: {remote_dir}, ret={ret}")
        opensimlog.error(f"[_copy_single_task] 创建远程目录失败: {remote_dir}, ret={ret}")
        return False
    return _pscp_copy(src, dst, login_info, retry)


def copy_files_concurrent(product_type, login_info=LOGIN_INFO, retry=3, max_workers=8):
    """
    并发执行所有拷贝任务。
    返回 True 表示全部成功，False 表示至少一个失败。
    """
    all_success = True
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {}
        for src_template, dst in COPY_TASKS:
            src = src_template.replace("{product_type}", product_type)
            future = executor.submit(_copy_single_task, src, dst, login_info, retry)
            # 目的是记录每个异步任务对应的是哪个 src → dst，方便后面报错时能打印出具体是哪个路径失败了.
            futures[future] = (src, dst)
        for future, (src, dst) in futures.items():
            try:
                success = future.result()
                if not success:
                    all_success = False
                    log.error(f"[copy_files_concurrent] 拷贝失败: {src} -> {dst}")
                    opensimlog.error(f"[copy_files_concurrent] 拷贝失败: {src} -> {dst}")
            except Exception as e:
                all_success = False
                log.error(f"[copy_files_concurrent] 异常: {src} -> {dst}, error={e}")
                opensimlog.error(f"[copy_files_concurrent] 异常: {src} -> {dst}, error={e}")

    return all_success


# ==================== 主工作流 ====================

def deploy_to_reconpc_for_linuxOS(product_type, login_info=LOGIN_INFO):
    """
    主工作流:
    1. 检查远程主机是否为 Linux
    2. 关闭 Recon SW
    3. 并发拷贝文件
    4. 启动 Recon SW
    """
    log.info(f"[run] product_type={product_type}, host={login_info['host']}")
    opensimlog.info(f"[run] product_type={product_type}, host={login_info['host']}")

    # Step 1: 检查 OS 类型
    os_type = check_OS_type(login_info["host"])
    if os_type != "Linux":
        log.error(f"[run] 目标主机 {login_info['host']} 不是 Linux 系统 (os_type={os_type}), 终止.")
        opensimlog.error(f"[run] 目标主机 {login_info['host']} 不是 Linux 系统 (os_type={os_type}), 终止.")
        return False

    # Step 2: 关闭 Recon SW
    stop_recon_sw(login_info)

    # Step 3: 拷贝文件
    copy_success = copy_files_concurrent(product_type, login_info)
    if not copy_success:
        log.error("[run] 文件拷贝存在失败项, 仍继续启动 Recon SW.")
        opensimlog.error("[run] 文件拷贝存在失败项, 仍继续启动 Recon SW.")

    # Step 4: 启动 Recon SW
    start_recon_sw(login_info)

    log.info(f"[run] 工作流完成, copy_success={copy_success}")
    opensimlog.info(f"[run] 工作流完成, copy_success={copy_success}")
    return copy_success


if __name__ == "__main__":
    deploy_to_reconpc_for_linuxOS("UHD")

