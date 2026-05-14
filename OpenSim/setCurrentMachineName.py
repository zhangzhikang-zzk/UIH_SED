# 实现一个方法, 往文件E:\AUTO-CI\AutoClient\OpenSim\CurrentMachineName.txt中写入传入的字符串参数
# 确保这个文件存在，如果不存在则创建它。
# 若是这个文件存在，则覆盖写入新的内容。

import os


def set_current_machine_name(machine_name):
    file_path = r"E:\AUTO-CI\AutoClient\OpenSim\CurrentMachineName.txt"

    # 确保目录存在
    directory = os.path.dirname(file_path)
    if not os.path.exists(directory):
        os.makedirs(directory)

    # 写入文件内容
    with open(file_path, "w") as f:
        f.write(machine_name)


def get_current_machine_name():
    file_path = r"E:\AUTO-CI\AutoClient\OpenSim\CurrentMachineName.txt"

    with open(file_path, "r") as f:
        machine_name = f.read().strip()
        return machine_name


# 测试
if __name__ == "__main__":
    test_machine_name = "TestMachine123"
    set_current_machine_name(test_machine_name)
    print(f"Set current machine name to: {test_machine_name}")

    # 验证写入是否成功
    read_name = get_current_machine_name()
    print(f"Read machine name from file: {read_name}")

    # 验证覆盖写
    test_machine_name = "CSimulator123"
    set_current_machine_name(test_machine_name)
    print(f"Set current machine name to: {test_machine_name}")

    # 验证写入是否成功
    read_name = get_current_machine_name()
    print(f"Read machine name from file: {read_name}")
