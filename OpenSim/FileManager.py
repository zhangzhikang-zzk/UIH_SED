import subprocess
import os


def is_exist_file(file):
    """
    判断文件是否存在

    Args:
        file: 文件路径

    Returns:
        True: 文件存在
        False: 文件不存在
    """
    return os.path.exists(file)


def copy_file_with_robocopy(src, dst):
    """
    使用robocopy命令复制文件或目录

    Args:
        src: 源路径（文件或目录）
        dst: 目标路径（目录）
    """
    # 检查源路径是否存在
    if not os.path.exists(src):
        raise FileNotFoundError(f"Source path does not exist: {src}")

    # 创建目标目录（如果不存在）
    os.makedirs(dst, exist_ok=True)

    # 根据源路径是文件还是目录选择不同的robocopy参数
    # /E 参数
    # 含义：复制子目录，包括空目录
    # 作用：将源目录中的所有子目录（包括空的子目录）都复制到目标目录
    # 注意：与 /S 不同，/S 只复制非空子目录，而 /E 会复制所有子目录
    # /J 参数
    # 含义：使用未缓冲的 I/O 进行文件复制
    # 作用：对于大文件的复制可以提高性能，减少内存使用
    # 特点：直接进行文件 I/O 操作，绕过系统缓存机制
    if os.path.isfile(src):
        # 如果是单个文件，获取文件名和目录
        src_dir = os.path.dirname(src)
        filename = os.path.basename(src)
        # 使用robocopy复制单个文件
        cmd = ['robocopy', src_dir, dst, filename, '/J']
    else:
        # 如果是目录，直接复制整个目录
        cmd = ['robocopy', src, dst, '/E', '/J']

    # 关于 subprocess.run 的同步执行特性
    # 1)主进程等待行为
    # 会等待：subprocess.run 是同步方法，主进程会阻塞等待子进程执行完成
    # 直到结束：主进程会一直等待直到 robocopy 命令完全执行完毕
    # 2)执行流程
    # 启动子进程：执行 robocopy 命令
    # 阻塞等待：主进程暂停执行，等待子进程完成
    # 收集结果：获取子进程的输出和返回码
    # 继续执行：返回结果后主进程继续执行后续代码
    # 3)关键参数说明
    # capture_output=True：捕获子进程的标准输出和错误输出
    # text=True：以文本模式处理输出
    # shell=True：通过 shell 执行命令
    # 同步执行：由于使用了 subprocess.run，主进程不会继续执行下一行代码直到 robocopy 完成
    # 4)注意事项
    # 如果 robocopy 耗时较长，主进程会一直等待
    # 可以考虑使用 subprocess.Popen 实现异步执行（如果需要非阻塞行为）
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)

    # robocopy正常情况下返回码可能为0-7，大于7表示错误
    # 0：未复制任何文件（源和目标相同）
    # 1：成功复制了文件（有文件被复制或更新）
    # 2：检测到额外的文件（目标目录有多余文件）
    # 3：1+2的组合（复制了文件且目标有多余文件）
    # 5-7：复制了文件但遇到某些问题
    # 8+：发生错误
    if result.returncode > 7:
        raise RuntimeError(f"robocopy failed with return code {result.returncode}: {result.stderr}")

    return result


def copy_file(src, dst):
    """
    使用Python内置模块复制文件或目录, 注意点:
    1) 遇到同名的文件/目录会覆盖.
    2) 同步执行：主进程会等待复制完成, 不会阻塞其他线程：仅影响当前执行线程.
    3) 大文件复制可能导致短暂延迟, 拷贝文件shutil.copy2() 和目录shutil.copytree() 都是单线程.

    Args:
        src: 源路径（文件或目录）
        dst: 目标路径（目录）
    """
    import shutil

    # 检查源路径是否存在
    if not os.path.exists(src):
        raise FileNotFoundError(f"Source path does not exist: {src}")

    # 创建目标目录（如果不存在）
    os.makedirs(dst, exist_ok=True)

    # 根据源路径是文件还是目录选择不同的复制方法
    if os.path.isfile(src):
        # 如果是单个文件，直接复制文件
        dst_file = os.path.join(dst, os.path.basename(src))
        result = shutil.copy2(src, dst_file)
        # 返回值为目标文件的完整路径（字符串类型）
        return result
    else:
        # 如果是目录，复制整个目录树
        dst_dir = os.path.join(dst, os.path.basename(src))
        # 返回值为目标目录的完整路径（字符串类型）
        result = shutil.copytree(src, dst_dir, dirs_exist_ok=True)
        return result


def bak_file(file):
    """
    备份文件或目录到备份目录

    Args:
        file: 要备份的文件或目录路径
    """
    import datetime

    if not os.path.exists(file):
        raise FileNotFoundError(f"File or directory does not exist: {file}")

    # 获取文件/目录的父目录和基本名称
    parent_dir = os.path.dirname(file)
    basename = os.path.basename(file)

    if os.path.isfile(file):
        # 如果是文件，备份目标是带时间戳的文件
        backup_path = os.path.join(parent_dir, f"{basename}_bak")
        # 直接复制文件到指定路径
        import shutil
        shutil.copy2(file, backup_path)
    else:
        # 如果是目录，备份目标是带时间戳的目录
        backup_path = os.path.join(parent_dir, f"{basename}_bak")
        import shutil
        shutil.copytree(file, backup_path, dirs_exist_ok=True)
    return backup_path


def bak_file_with_time(file):
    """
    备份文件或目录到备份目录

    Args:
        file: 要备份的文件或目录路径
    """
    import datetime

    if not os.path.exists(file):
        raise FileNotFoundError(f"File or directory does not exist: {file}")

    # 获取文件/目录的父目录和基本名称
    parent_dir = os.path.dirname(file)
    basename = os.path.basename(file)

    # 生成备份路径（添加时间戳）
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    if os.path.isfile(file):
        # 如果是文件，备份目标是带时间戳的文件
        backup_path = os.path.join(parent_dir, f"{basename}_bak_{timestamp}")
        # 直接复制文件到指定路径
        import shutil
        shutil.copy2(file, backup_path)
    else:
        # 如果是目录，备份目标是带时间戳的目录
        backup_path = os.path.join(parent_dir, f"{basename}_bak_{timestamp}")
        import shutil
        shutil.copytree(file, backup_path, dirs_exist_ok=True)
    return backup_path


def delete_file(file):
    """
    删除文件或目录

    Args:
        file: 要删除的文件或目录路径
    """
    if not os.path.exists(file):
        raise FileNotFoundError(f"File or directory does not exist: {file}")

    if os.path.isfile(file):
        # 如果是文件，直接删除
        os.remove(file)
    else:
        # 如果是目录，递归删除目录下的所有文件和子目录
        import shutil
        shutil.rmtree(file)


def rename_file(src, dst):
    """
    重命名文件或目录

    Args:
        src: 源文件或目录路径
        dst: 目标文件或目录路径
    """
    import os

    # 检查源路径是否存在
    if not os.path.exists(src):
        raise FileNotFoundError(f"Source path does not exist: {src}")

    # 检查目标路径是否已存在
    if os.path.exists(dst):
        raise FileExistsError(f"Destination path already exists: {dst}")

    # 获取目标路径的父目录
    dst_parent = os.path.dirname(dst)

    # 创建目标路径的父目录（如果不存在）
    os.makedirs(dst_parent, exist_ok=True)

    # 执行重命名操作
    os.rename(src, dst)


if __name__ == "__main__":
    # src = r"E:\SystemConfiguration\Console\SystemConfiguration.xml"
    # dst = r"E:\SystemConfiguration\Recon"
    # returncode = copy_file_with_robocopy(src, dst)
    # returncode = copy_file(src, dst)
    # print(f"Copy completed with return code {returncode}")

    file = r"E:\SystemConfiguration\Console\SystemConfiguration.xml"
    backup_path = bak_file(file)
    print(f"Copy completed with return code {backup_path}")
