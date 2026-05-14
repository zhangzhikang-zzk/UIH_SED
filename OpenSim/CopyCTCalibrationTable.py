# 实现多线程拷贝的操作, 提升拷贝的效率
# 源路径: \\testdataserver\CTVersion\CTCalibrationTable\UHD\WithSingleTin\ReconCalibrationTable
# 目标路径: D:\UIH\appdata\CT\SystemController\ReconCalibrationTable
# 保持ReconCalibrationTable的目录结构

import argparse
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple


# 默认配置
DEFAULT_SOURCE_PATH = r"\\testdataserver\CTVersion\CTCalibrationTable\UHD\WithSingleTin\ReconCalibrationTable"
DEFAULT_TARGET_PATH = r"D:\UIH\appdata\CT\SystemController\ReconCalibrationTable"
DEFAULT_MAX_WORKERS = 8  # 默认线程数


def collect_files(source_dir: str) -> List[Tuple[str, str]]:
    """
    递归收集源目录下所有文件及其相对路径

    Args:
        source_dir: 源目录路径

    Returns:
        List[Tuple[str, str]]: 列表，每个元素为 (源文件绝对路径, 相对路径)
    """
    files = []
    for root, _, filenames in os.walk(source_dir):
        for filename in filenames:
            src_file = os.path.join(root, filename)
            rel_path = os.path.relpath(src_file, source_dir)
            files.append((src_file, rel_path))
    return files


def copy_single_file(src_file: str, dst_file: str) -> Tuple[bool, str, str]:
    """
    拷贝单个文件

    Args:
        src_file: 源文件路径
        dst_file: 目标文件路径

    Returns:
        Tuple[bool, str, str]: (是否成功, 文件路径, 错误信息)
    """
    try:
        # 确保目标目录存在
        dst_dir = os.path.dirname(dst_file)
        os.makedirs(dst_dir, exist_ok=True)

        # 使用 shutil.copy2 保留元数据
        shutil.copy2(src_file, dst_file)
        return True, src_file, ""
    except Exception as e:
        return False, src_file, str(e)


def copy_files_multithreaded(
    source_dir: str,
    target_dir: str,
    max_workers: int = DEFAULT_MAX_WORKERS
) -> Tuple[int, int, List[Tuple[str, str]]]:
    """
    使用多线程拷贝文件

    Args:
        source_dir: 源目录路径
        target_dir: 目标目录路径
        max_workers: 最大线程数

    Returns:
        Tuple[int, int, List[Tuple[str, str]]]: (成功数, 失败数, 失败文件列表)
    """
    print(f"开始收集文件列表: {source_dir}")

    # 检查源目录是否存在
    if not os.path.exists(source_dir):
        print(f"[错误] 源目录不存在: {source_dir}")
        raise FileNotFoundError(f"源目录不存在: {source_dir}")

    # 收集所有文件
    files = collect_files(source_dir)
    total_files = len(files)
    print(f"共收集到 {total_files} 个文件")

    if total_files == 0:
        print("[警告] 源目录为空，无需拷贝")
        return 0, 0, []

    # 确保目标目录存在
    os.makedirs(target_dir, exist_ok=True)

    success_count = 0
    fail_count = 0
    failed_files = []

    start_time = time.time()
    print(f"开始多线程拷贝，线程数: {max_workers}")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 提交所有拷贝任务
        future_to_file = {}
        for src_file, rel_path in files:
            dst_file = os.path.join(target_dir, rel_path)
            future = executor.submit(copy_single_file, src_file, dst_file)
            future_to_file[future] = rel_path

        # 处理完成的任务
        completed = 0
        for future in as_completed(future_to_file):
            completed += 1
            rel_path = future_to_file[future]
            success, src_file, error = future.result()

            if success:
                success_count += 1
            else:
                fail_count += 1
                failed_files.append((rel_path, error))
                print(f"[错误] 拷贝失败: {rel_path}, 错误: {error}")

            # 每完成10%输出一次进度
            if completed % max(1, total_files // 10) == 0 or completed == total_files:
                progress = (completed / total_files) * 100
                print(f"拷贝进度: {progress:.1f}% ({completed}/{total_files})")

    elapsed_time = time.time() - start_time
    print(f"拷贝完成! 耗时: {elapsed_time:.2f}秒, 成功: {success_count}, 失败: {fail_count}")

    return success_count, fail_count, failed_files


def main():
    """
    主函数，解析命令行参数并执行拷贝
    """
    parser = argparse.ArgumentParser(
        description="多线程拷贝 CT Calibration Table 文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 使用默认路径拷贝
  python CopyCTCalibrationTable.py

  # 指定源路径
  python CopyCTCalibrationTable.py --source "\\\\server\\share\\path"

  # 指定线程数
  python CopyCTCalibrationTable.py --workers 16
        '''
    )

    parser.add_argument(
        "--source", "-s",
        type=str,
        default=DEFAULT_SOURCE_PATH,
        help=f"源路径 (默认: {DEFAULT_SOURCE_PATH})"
    )
    parser.add_argument(
        "--target", "-t",
        type=str,
        default=DEFAULT_TARGET_PATH,
        help=f"目标路径 (默认: {DEFAULT_TARGET_PATH})"
    )
    parser.add_argument(
        "--workers", "-w",
        type=int,
        default=DEFAULT_MAX_WORKERS,
        help=f"最大线程数 (默认: {DEFAULT_MAX_WORKERS})"
    )

    args = parser.parse_args()

    print(f"源路径: {args.source}")
    print(f"目标路径: {args.target}")

    try:
        success, fail, failed_files = copy_files_multithreaded(
            source_dir=args.source,
            target_dir=args.target,
            max_workers=args.workers
        )

        # 输出结果
        print(f"\n===== 拷贝结果 =====")
        print(f"成功: {success} 个文件")
        print(f"失败: {fail} 个文件")

        if failed_files:
            print(f"\n失败文件列表:")
            for rel_path, error in failed_files:
                print(f"  - {rel_path}: {error}")
            return 1

        return 0

    except Exception as e:
        print(f"[错误] 拷贝过程发生错误: {e}")
        return 1


if __name__ == "__main__":
    exit(main())