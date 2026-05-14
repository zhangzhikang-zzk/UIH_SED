import os, sys
import logging
import subprocess
import time
import psutil
from pywinauto import Application, findwindows  # 需要安装: pip install pywinauto==0.6.9
import pyautogui  # 需要安装: pip install pyautogui==0.9.54
import win32gui
import win32con
import win32cred

path = os.path.dirname(os.path.dirname(__file__))
sys.path.append(path)

from Util.Logger import Log
from OpenSim.Common import getProductTypeForMachineList
from OpenSim.FileManager import copy_file_with_robocopy

Log().initLogging()
log = logging.getLogger("UIH.default")
product_type = getProductTypeForMachineList()


def kill_mstsc():
    """彻底杀死所有 mstsc 和 rdpclip 进程"""
    log.info("开始清理旧的 mstsc 进程...")
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'].lower() in ['mstsc.exe', 'rdpclip.exe']:
            try:
                proc.kill()
                log.info(f"已终止进程: {proc.info['name']} (PID: {proc.info['pid']})")
            except Exception as e:
                log.warning(f"终止进程失败: {e}")
    time.sleep(1)  # 等待进程完全退出
    log.info("旧进程清理完成")


def click_button_by_coordinates():
    """使用坐标点击连接按钮"""
    try:
        # 等待确保窗口完全加载
        time.sleep(1)
        # 根据之前日志中的窗口信息，按钮在右下角
        # 假设窗口大小约为 400x300，按钮在 (350, 250) 附近
        pyautogui.click(x=350, y=250)  # 根据实际窗口调整坐标
        log.info("已通过坐标点击连接按钮")
        return True
    except Exception as e:
        log.error(f"坐标点击失败: {e}")
        return False


def click_button_by_win32(window_handle):
    """使用win32api查找并点击按钮"""
    try:
        found_target_button = False

        def enum_child_proc(hwnd, lParam):
            nonlocal found_target_button
            class_name = win32gui.GetClassName(hwnd)
            window_text = win32gui.GetWindowText(hwnd)

            log.debug(f"找到控件: 类名={class_name}, 文本={window_text}")

            # 精确查找连接按钮（避免点击错误的按钮）
            if (class_name == "Button" and
                    ("连接" in window_text and ("N" in window_text or "&N" in window_text)) and
                    not ("不再询问" in window_text) and not ("取消" in window_text)):
                log.info(f"通过win32api找到目标连接按钮: {window_text}")
                # 发送点击消息
                win32gui.SendMessage(hwnd, win32con.BM_CLICK, 0, 0)
                log.info("已通过win32api发送点击消息")
                found_target_button = True
                return False  # 停止枚举
            return True  # 继续枚举

        win32gui.EnumChildWindows(window_handle, enum_child_proc, None)
        return found_target_button
    except Exception as e:
        log.error(f"使用win32api点击按钮失败: {e}")
        return False


def minimize_rdp_window(ip_address):
    """最小化远程桌面窗口"""
    try:
        # 等待一段时间让连接建立
        time.sleep(5)

        # 查找远程桌面主窗口
        # 远程桌面连接成功后，窗口标题通常包含IP地址或计算机名
        rdp_windows = findwindows.find_windows(title_re=f".*{ip_address}.*", backend="win32")

        if not rdp_windows:
            # 如果按IP没找到，尝试通用的远程桌面窗口标题
            rdp_windows = findwindows.find_windows(title_re=".*远程桌面.*", backend="win32")

        if rdp_windows:
            # 获取第一个找到的窗口
            window_handle = rdp_windows[0]
            window_title = win32gui.GetWindowText(window_handle)
            log.info(f"找到远程桌面窗口: {window_title}")

            # 最小化窗口
            win32gui.ShowWindow(window_handle, win32con.SW_MINIMIZE)
            log.info("远程桌面窗口已最小化")
            return True
        else:
            log.warning("未找到远程桌面窗口")
            return False

    except Exception as e:
        log.error(f"最小化远程桌面窗口失败: {e}")
        return False


# 新增：处理证书警告弹窗
def handle_certificate_warning():
    """自动处理证书警告弹窗"""
    try:
        log.info("开始查找证书警告弹窗...")
        cert_windows = findwindows.find_windows(
            title_re=".*远程桌面连接.*|.*证书.*",
            backend="win32",
            visible_only=True
        )

        for window_handle in cert_windows:
            try:
                # 使用 win32api 查找并点击“是”按钮
                def enum_child_proc(hwnd, lParam):
                    class_name = win32gui.GetClassName(hwnd)
                    window_text = win32gui.GetWindowText(hwnd)

                    if (class_name == "Button" and ("是(Y)" in window_text or "Y" in window_text)):
                        log.info(f"找到 '是' 按钮: {window_text}")
                        win32gui.SendMessage(hwnd, win32con.BM_CLICK, 0, 0)
                        log.info("已点击 '是' 按钮")
                        return False  # 停止枚举
                    return True  # 继续枚举

                win32gui.EnumChildWindows(window_handle, enum_child_proc, None)
            except Exception as e:
                log.warning(f"处理证书警告窗口失败: {e}")

    except Exception as e:
        log.error(f"查找证书警告窗口失败: {e}")


def remote_desktop_connect3(ip_address, username, password):
    log.info(f"开始连接远程桌面: {ip_address}, 用户名: {username}")

    kill_mstsc()

    rdp_file_content = f"""
    full address:s:{ip_address}
    username:s:{username}
    password 51:b:{password.encode('utf-16le').hex()}
    disable certificate check:i:1
    """

    log.info("正在创建 RDP 文件...")
    with open("temp.rdp", "w") as f:
        f.write(rdp_file_content)
    log.info("RDP 文件创建完成")

    log.info("正在启动 mstsc...")
    subprocess.Popen(["mstsc", "temp.rdp"])
    log.info("mstsc 启动完成，等待窗口加载...")
    time.sleep(3)  # 增加等待时间

    try:
        log.info("开始查找远程桌面连接窗口...")
        windows = findwindows.find_windows(title="远程桌面连接", backend="win32", visible_only=True,
                                           top_level_only=True)
        log.info(f"找到 {len(windows)} 个匹配窗口")

        if not windows:
            raise Exception("未找到远程桌面连接窗口")

        log.info(f"选择第一个窗口进行连接，句柄: {windows[0]}")
        app = Application().connect(handle=windows[0])
        dialog = app.window(handle=windows[0])

        # 获取窗口句柄用于备用方法
        window_handle = windows[0]

        log.info("窗口连接成功，开始查找连接按钮...")

        # 等待并尝试多种方法查找按钮
        connect_button = None
        found_button_text = None

        # 方法1: 尝试pywinauto标准方法
        for attempt in range(5):
            try:
                # 直接通过标题查找
                connect_button = dialog.child_window(title="连接(&N)", control_type="Button")
                if connect_button.exists():
                    found_button_text = "连接(&N)"
                    log.info("通过直接标题查找找到按钮")
                    break
            except:
                pass
            time.sleep(0.5)

        # 如果标准方法失败，尝试终极解决方案
        if not found_button_text:
            log.info("标准方法失败，尝试备用方案...")

            # 方案1: 使用win32api
            if click_button_by_win32(window_handle):
                log.info("通过win32api成功点击按钮")
                found_button_text = "win32api点击"
            # 方案2: 使用坐标点击
            elif click_button_by_coordinates():
                log.info("通过坐标点击成功")
                found_button_text = "坐标点击"

        # 重要：如果使用了备用方案，就不要继续执行pywinauto的点击逻辑
        if found_button_text in ["win32api点击", "坐标点击"]:
            log.info("已使用备用方案点击按钮，跳过pywinauto点击逻辑")
        else:
            # 只有在使用pywinauto找到按钮的情况下才执行点击逻辑
            if connect_button and hasattr(connect_button, 'click'):
                log.info("正在点击连接按钮...")
                try:
                    connect_button.click()
                    log.info("已自动点击'连接'按钮")
                except Exception as click_error:
                    log.error(f"点击按钮失败: {click_error}")
                    raise Exception(f"点击按钮失败: {click_error}")

        # 等待安全警告弹窗并处理
        log.info("等待可能的安全警告弹窗...")
        time.sleep(2)

        # 尝试处理安全警告弹窗
        try:
            # 查找可能的安全警告窗口
            security_windows = findwindows.find_windows(
                title_re=".*发布者.*|.*安全.*|.*警告.*",
                backend="win32",
                visible_only=True
            )

            for sec_window_handle in security_windows:
                try:
                    # 使用win32api处理安全警告
                    def enum_sec_child_proc(hwnd, lParam):
                        class_name = win32gui.GetClassName(hwnd)
                        window_text = win32gui.GetWindowText(hwnd)

                        # 查找"连接"或"确定"按钮
                        if (class_name == "Button" and
                                ("连接" in window_text or "确定" in window_text or "是" in window_text)):
                            log.info(f"找到安全警告窗口按钮: {window_text}")
                            win32gui.SendMessage(hwnd, win32con.BM_CLICK, 0, 0)
                            log.info("已点击安全警告窗口按钮")
                            return False  # 停止枚举
                        return True  # 继续枚举

                    win32gui.EnumChildWindows(sec_window_handle, enum_sec_child_proc, None)
                except Exception as e:
                    log.warning(f"处理安全警告窗口失败: {e}")
        except Exception as e:
            log.warning(f"查找安全警告窗口失败: {e}")

        # 新增：仅当存在安全中心弹窗时才输入密码
        log.info("检查是否需要输入密码...")
        if is_security_dialog_visible():
            log.info("检测到安全中心弹窗，开始自动输入密码...")
            if input_password_in_security_dialog(password):
                log.info("密码输入成功")
            else:
                log.warning("密码输入失败，请手动输入")
        else:
            log.info("未检测到安全中心弹窗，跳过密码输入步骤")

        log.info("等待远程桌面连接建立...")
        time.sleep(1)
        handle_certificate_warning()
        # 等待连接建立（给一些时间让连接完成）
        time.sleep(5)

        # 最小化远程桌面窗口
        log.info("尝试最小化远程桌面窗口...")
        if minimize_rdp_window(ip_address):
            log.info("远程桌面窗口最小化成功")
        else:
            log.warning("远程桌面窗口最小化失败")

        log.info("远程桌面连接过程完成")

    except Exception as e:
        log.error(f"连接失败: {e}")
        import traceback
        log.error(f"详细错误信息: {traceback.format_exc()}")


def input_password_in_security_dialog(password):
    """自动在 Windows 安全中心窗口中输入密码并点击确定"""
    try:
        # 等待安全中心窗口出现
        time.sleep(2)

        # 查找 "Windows 安全中心" 窗口
        security_window = findwindows.find_windows(
            title="Windows 安全中心",
            backend="win32",
            visible_only=True,
            top_level_only=True
        )

        if not security_window:
            log.warning("未找到 'Windows 安全中心' 窗口")
            return False

        window_handle = security_window[0]
        log.info(f"找到安全中心窗口，句柄: {window_handle}")

        # 获取窗口标题以确认
        title = win32gui.GetWindowText(window_handle)
        log.info(f"窗口标题: {title}")

        # 使用 pyautogui 模拟键盘输入
        # 先激活窗口
        win32gui.SetForegroundWindow(window_handle)

        # 等待焦点切换
        time.sleep(0.5)

        # 输入密码
        pyautogui.write(password, interval=0.1)  # 控制输入速度
        log.info("已输入密码")

        # ✅ 改用 pyautogui 点击“确定”按钮
        # 获取窗口位置
        rect = win32gui.GetWindowRect(window_handle)
        x, y = rect[0], rect[1]  # 左上角坐标
        width, height = rect[2] - x, rect[3] - y

        # 计算“确定”按钮的大致位置（通常在左下角）
        # 假设按钮宽度为 80，高度为 30，距离底部 10px，距离左边 10px
        button_x = x + 10  # 左侧偏移
        button_y = y + height - 30 - 10

        # 点击按钮
        pyautogui.click(button_x, button_y)
        log.info("已通过 pyautogui 点击 '确定' 按钮")

        return True

    except Exception as e:
        log.error(f"输入密码失败: {e}")
        return False


def click_confirm_button_by_win32(window_handle):
    """使用 win32api 查找并点击 '确定' 按钮"""
    try:
        found_button = False

        def enum_child_proc(hwnd, lParam):
            nonlocal found_button
            class_name = win32gui.GetClassName(hwnd)
            window_text = win32gui.GetWindowText(hwnd)

            log.debug(f"找到控件: 类名={class_name}, 文本={window_text}")

            if (class_name == "Button" and "确定" in window_text):
                log.info(f"找到 '确定' 按钮: {window_text}")
                win32gui.SendMessage(hwnd, win32con.BM_CLICK, 0, 0)
                log.info("已发送点击消息")
                found_button = True
                return False  # 停止枚举
            return True  # 继续枚举

        win32gui.EnumChildWindows(window_handle, enum_child_proc, None)
        return found_button

    except Exception as e:
        log.error(f"使用 win32api 点击按钮失败: {e}")
        return False


def is_security_dialog_visible():
    """检查 'Windows 安全中心' 窗口是否可见"""
    try:
        windows = findwindows.find_windows(
            title="Windows 安全中心",
            backend="win32",
            visible_only=True,
            top_level_only=True
        )
        return len(windows) > 0
    except Exception as e:
        log.warning(f"检查安全中心窗口失败: {e}")
        return False


def add_windows_credential(target_name, username, password):
    """
    自动添加 Windows 凭据到凭据管理器

    Args:
        target_name (str): 目标地址（如 IP 地址）
        username (str): 用户名
        password (str): 密码
    """
    try:
        # 创建凭据结构
        credential = {
            'Type': win32cred.CRED_TYPE_GENERIC,
            'TargetName': target_name,
            'UserName': username,
            'CredentialBlob': password,  # ✅ 直接传入密码字符串
            'Comment': 'Automatically added by script',
            'Persist': win32cred.CRED_PERSIST_LOCAL_MACHINE,
            'LastWritten': None,
        }

        # 添加凭据
        win32cred.CredWrite(credential, 0)
        log.info(f"Successfully: {target_name}")

    except Exception as e:
        log.error(f"error: {e}")


# 使用示例
def login_rdm_pc():
    ip_address = "192.168.0.201"
    username = "UIH"
    password = "password"

    # 实现自动化添加凭证
    add_windows_credential("192.168.0.201", "UIH", "password")

    log.info("=== 开始远程桌面连接测试 ===")
    remote_desktop_connect3(ip_address, username, password)
    log.info("=== 远程桌面连接测试结束 ===")


def login_recon_pc():
    ip_address = "192.168.0.221"
    username = "UIH"
    password = "password"

    # 实现自动化添加凭证
    add_windows_credential("192.168.0.221", "UIH", "password")

    log.info("=== 开始远程桌面连接测试 ===")
    remote_desktop_connect3(ip_address, username, password)
    log.info("=== 远程桌面连接测试结束 ===")
    
    
def set_system_configuration():
    src = rf"\\testdataserver\CTVersion\AUTO-CI\SystemConfiguration\{product_type}"
    dst_console_dir = r"E:\SystemConfiguration\Console"
    dst_recon_dir = r"E:\SystemConfiguration\Recon"
    copy_file_with_robocopy(src, dst_console_dir)
    log.info(rf"Copy SystemConfiguration: {src} -> {dst_console_dir}")
    copy_file_with_robocopy(src, dst_recon_dir)
    log.info(rf"Copy SystemConfiguration: {src} -> {dst_recon_dir}")
    
    
def set_system_configuration2():
    if product_type == "UHD":
        log.info("product_type is UHD, skip copy SystemConfiguration")
        return
    src = rf"\\testdataserver\CTVersion\AUTO-CI\SystemConfiguration\{product_type}"
    dst_console_dir = r"E:\SystemConfiguration\Console"
    dst_recon_dir = r"E:\SystemConfiguration\Recon"
    copy_file_with_robocopy(src, dst_console_dir)
    log.info(rf"Copy SystemConfiguration: {src} -> {dst_console_dir}")
    copy_file_with_robocopy(src, dst_recon_dir)
    log.info(rf"Copy SystemConfiguration: {src} -> {dst_recon_dir}")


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


def taskkill_UnityRDMGenDataForConsolePC():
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
        
    # 并且禁用这个task，避免后续再次启动
    disable_schtasks_for_unity_rdm_gen_data()


def taskkill_UnityRDMGenDataForReconPC():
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
        
    # 并且禁用这个task，避免后续再次启动
    disable_schtasks_for_unity_rdm_gen_data_on_reconpc()


def disable_schtasks_for_unity_rdm_gen_data():
    """
    禁用本地计划任务 StartUnityRDMGenData
    与 regist_schtasks_for_unity_rdm_gen_data 相反的操作
    """
    task_name = "StartUnityRDMGenData"

    try:
        # 禁用计划任务
        disable_cmd = f'schtasks /Change /TN "{task_name}" /DISABLE'
        log.info(f"Disabling scheduled task: {task_name}")
        result = subprocess.run(disable_cmd, shell=True, capture_output=True, text=True, timeout=60)

        if result.returncode == 0:
            log.info(f"Successfully disabled scheduled task: {task_name}")
        else:
            # 任务不存在时会返回非0，这是正常情况
            log.info(f"Scheduled task {task_name} not found or already disabled: {result.stderr}")
    except subprocess.TimeoutExpired:
        log.error("Timeout while disabling scheduled task")
    except Exception as e:
        log.error(f"Error disabling scheduled task: {e}")


def disable_schtasks_for_unity_rdm_gen_data_on_reconpc():
    """
    在远程机器 192.168.0.201 (ReconPC) 上禁用计划任务 StartUnityRDMGenData
    与 regist_schtasks_for_unity_rdm_gen_data_to_reconpc 相反的操作
    """
    remote_ip = "192.168.0.201"
    username = "UIH"
    password = "password"
    task_name = "StartUnityRDMGenData"

    try:
        # 禁用远程机器上的计划任务
        disable_cmd = (
            f'schtasks /Change /S {remote_ip} /U {username} /P {password} '
            f'/TN "{task_name}" /DISABLE'
        )
        log.info(f"Disabling scheduled task on remote machine {remote_ip}: {task_name}")
        result = subprocess.run(disable_cmd, shell=True, capture_output=True, text=True, timeout=60)

        if result.returncode == 0:
            log.info(f"Successfully disabled scheduled task on {remote_ip}: {task_name}")
        else:
            # 任务不存在时会返回非0，这是正常情况
            log.info(f"Scheduled task {task_name} not found or already disabled on {remote_ip}: {result.stderr}")
    except subprocess.TimeoutExpired:
        log.error(f"Timeout while disabling scheduled task on {remote_ip}")
    except Exception as e:
        log.error(f"Error disabling scheduled task on {remote_ip}: {e}")


def task_kill_UnityRDMGenData():
    if isStandaloneForRDM():
        log.info("This machine is a standalone machine, skipping RDM configuration.")
        taskkill_UnityRDMGenDataForConsolePC()
    else:
        log.info("This machine is not a standalone machine, executing RDM configuration.")
        taskkill_UnityRDMGenDataForReconPC()

    
def opensim_specific_configuration(machine_name):
    if machine_name.startswith("TT66"):
        task_kill_UnityRDMGenData()
        return
    login_rdm_pc()
    login_recon_pc()
    set_system_configuration2()
    task_kill_UnityRDMGenData()


if __name__ == "__main__":
    login_rdm_pc()
