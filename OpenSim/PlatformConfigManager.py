"""
背景: 由于软件包中的配置文件不能出现两份，因此，通过平台的配置文件 控制 软件包的配置文件。

Platform Configuration Manager
Execute: pip install PyYAML -i https://pypi.tuna.tsinghua.edu.cn/simple

基本功能测试, 包括：
平台和产品查询
配置读取
字段值获取和设置
批量更新
平台和产品添加
配置保存
字段验证

1. 查询类接口
get_field_value()
get_platform_product_config()
get_product_template()
get_platform_description()
list_supported_platforms()
list_supported_products()

2. 修改类接口
set_field_value()
update_platform_product_config()
add_new_platform()
add_product_to_platform()
save_platform_config()

3. 验证类接口
validate_field_value()
"""

import yaml
import os
import logging

from Util.Logger import Log
from typing import Dict, Any, Optional, List, Union
from pathlib import Path

Log().initLogging()
log = logging.getLogger("UIH.default")


class PlatformConfigManager:
    def __init__(self,
                 platform_config_path="platform_config.yaml",
                 field_types_path="field_types.yaml"):
        # 将字符串路径转换为Path对象
        platform_config_path = Path(platform_config_path)
        field_types_path = Path(field_types_path)

        # 加载配置文件
        self.platform_config = self._load_yaml(platform_config_path)
        self.field_types = self._load_yaml(field_types_path)

    def _load_yaml(self, file_path):
        if not file_path.exists():
            raise FileNotFoundError(f"File does not exist: {file_path}")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"YAML parsing error {file_path}: {str(e)}")

    def get_platform_product_config(self, platform, product):
        # 验证平台是否存在
        if 'platforms' not in self.platform_config:
            raise ValueError("Missing 'platforms' node in configuration file")

        if platform not in self.platform_config['platforms']:
            raise ValueError(f"Platform '{platform}' not found in configuration")

        platform_data = self.platform_config['platforms'][platform]

        # 验证产品是否支持
        if 'products' not in platform_data:
            raise ValueError(f"Missing 'products' node in platform '{platform}' configuration")

        if product not in platform_data['products']:
            raise ValueError(f"Product '{product}' not supported on platform '{platform}'")

        product_config = platform_data['products'][product]

        # 获取模板配置
        template_name = product_config.get('extends')
        if not template_name:
            return {}

        if 'templates' not in self.platform_config:
            raise ValueError("Missing 'templates' node in configuration file")

        if template_name not in self.platform_config['templates']:
            raise ValueError(f"Template '{template_name}' not found in configuration")

        template_config = self.platform_config['templates'][template_name]
        return template_config

    def get_field_value(self, platform, product, field_path) -> Any:
        """
        获取特定字段的值

        Args:
            platform: 平台名称
            product: 产品类型
            field_path: 字段路径，例如 "rdm_config.mem_size"

        Returns:
            字段值，如果路径不存在则返回None
        """
        config = self.get_platform_product_config(platform, product)

        # 解析字段路径
        fields = field_path.split('.')
        current_value = config

        try:
            for field in fields:
                if isinstance(current_value, dict) and field in current_value:
                    current_value = current_value[field]
                else:
                    return None
            return current_value
        except (TypeError, KeyError):
            return None

    def set_field_value(self, platform, product, field_path, value) -> bool:
        """
        设置特定字段的值

        Args:
            platform: 平台名称
            product: 产品类型
            field_path: 字段路径，例如 "rdm_config.mem_size"
            value: 要设置的值

        Returns:
            是否设置成功
        """
        # 验证平台和产品
        if 'platforms' not in self.platform_config:
            raise ValueError("Missing 'platforms' node in configuration file")

        if platform not in self.platform_config['platforms']:
            raise ValueError(f"Platform '{platform}' not found in configuration")

        platform_data = self.platform_config['platforms'][platform]

        if 'products' not in platform_data:
            raise ValueError(f"Missing 'products' node in platform '{platform}' configuration")

        if product not in platform_data['products']:
            raise ValueError(f"Product '{product}' not supported on platform '{platform}'")

        # 验证字段值
        if not self.validate_field_value(field_path.split('.')[-1], value):
            raise ValueError(f"Value '{value}' is not valid for field '{field_path}'")

        # 获取产品使用的模板
        product_config = platform_data['products'][product]
        template_name = product_config.get('extends')

        if not template_name:
            return False

        if 'templates' not in self.platform_config:
            raise ValueError("Missing 'templates' node in configuration file")

        if template_name not in self.platform_config['templates']:
            raise ValueError(f"Template '{template_name}' not found in configuration")

        # 在模板中设置值（这会修改原始配置）
        template_config = self.platform_config['templates'][template_name]
        return self._set_nested_value(template_config, field_path, value)

    def _set_nested_value(self, config_dict: dict, field_path: str, value) -> bool:
        """
        在嵌套字典中设置值

        Args:
            config_dict: 配置字典
            field_path: 字段路径，例如 "rdm_config.mem_size"
            value: 要设置的值

        Returns:
            是否设置成功
        """
        fields = field_path.split('.')
        current_dict = config_dict

        # 导航到倒数第二层
        for field in fields[:-1]:
            if field not in current_dict:
                current_dict[field] = {}
            elif not isinstance(current_dict[field], dict):
                # 如果路径上的某个键已存在但不是字典，我们需要覆盖它
                current_dict[field] = {}
            current_dict = current_dict[field]

        # 设置最后一层的值
        current_dict[fields[-1]] = value
        return True

    def update_platform_product_config(self, platform, product, updates: dict) -> bool:
        """
        批量更新平台产品的配置

        Args:
            platform: 平台名称
            product: 产品类型
            updates: 更新的字段字典，例如 {"rdm_config.mem_size": 128, "scheduler.enable_new_schedule": False}

        Returns:
            是否更新成功
        """
        success = True
        for field_path, value in updates.items():
            try:
                if not self.set_field_value(platform, product, field_path, value):
                    success = False
            except ValueError as e:
                print(f"Failed to update {field_path}: {e}")
                success = False
        return success

    def add_new_platform(self, platform_name: str, description: str = "") -> bool:
        """
        添加新的平台

        Args:
            platform_name: 平台名称
            description: 平台描述

        Returns:
            是否添加成功
        """
        try:
            if 'platforms' not in self.platform_config:
                self.platform_config['platforms'] = {}

            self.platform_config['platforms'][platform_name] = {
                'description': description,
                'products': {}
            }
            return True
        except Exception:
            return False

    def add_product_to_platform(self, platform: str, product: str, template: str) -> bool:
        """
        为平台添加新产品

        Args:
            platform: 平台名称
            product: 产品名称
            template: 使用的模板

        Returns:
            是否添加成功
        """
        try:
            if 'platforms' not in self.platform_config:
                return False

            if platform not in self.platform_config['platforms']:
                return False

            self.platform_config['platforms'][platform]['products'][product] = {
                'extends': template
            }
            return True
        except Exception:
            return False

    def save_platform_config(self, file_path: Optional[str] = None) -> bool:
        """
        保存平台配置到文件

        Args:
            file_path: 保存文件路径，如果为None则保存到原始文件

        Returns:
            是否保存成功
        """
        try:
            save_path = Path(file_path) if file_path else self.platform_config_path

            # 确保目录存在
            save_path.parent.mkdir(parents=True, exist_ok=True)

            with open(save_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.platform_config, f, default_flow_style=False, allow_unicode=True, indent=2)
            return True
        except Exception as e:
            print(f"Failed to save configuration: {e}")
            return False

    def validate_field_value(self, field_name, value) -> bool:
        """
        验证字段值是否符合定义

        Args:
            field_name: 字段名称
            value: 要验证的值

        Returns:
            验证是否通过
        """
        if 'field_definitions' not in self.field_types:
            return True  # 没有字段定义时默认通过验证

        if field_name not in self.field_types['field_definitions']:
            return True  # 未定义的字段默认通过验证

        field_def = self.field_types['field_definitions'][field_name]

        # 检查数据类型
        expected_type = field_def.get('type')
        if expected_type:
            type_checks = {
                'integer': lambda v: isinstance(v, int),
                'string': lambda v: isinstance(v, str),
                'boolean': lambda v: isinstance(v, bool)
            }
            if expected_type in type_checks:
                if not type_checks[expected_type](value):
                    return False

        # 检查允许的值
        possible_values = field_def.get('possible_values')
        if possible_values and value not in possible_values:
            return False

        return True

    def list_supported_platforms(self):
        """
        列出所有支持的平台

        Returns:
            平台列表
        """
        if 'platforms' in self.platform_config:
            return list(self.platform_config['platforms'].keys())
        return []

    def list_supported_products(self, platform: str):
        """
        列出特定平台支持的产品

        Args:
            platform: 平台名称

        Returns:
            产品列表
        """
        if ('platforms' in self.platform_config and
                platform in self.platform_config['platforms'] and
                'products' in self.platform_config['platforms'][platform]):
            return list(self.platform_config['platforms'][platform]['products'].keys())
        return []

    def get_platform_description(self, platform: str) -> Optional[str]:
        """
        获取平台描述信息

        Args:
            platform: 平台名称

        Returns:
            平台描述，如果不存在则返回None
        """
        if ('platforms' in self.platform_config and
                platform in self.platform_config['platforms']):
            return self.platform_config['platforms'][platform].get('description')
        return None

    def get_product_template(self, platform: str, product: str) -> Optional[str]:
        """
        获取产品使用的模板名称

        Args:
            platform: 平台名称
            product: 产品类型

        Returns:
            模板名称，如果不存在则返回None
        """
        if ('platforms' in self.platform_config and
                platform in self.platform_config['platforms'] and
                'products' in self.platform_config['platforms'][platform] and
                product in self.platform_config['platforms'][platform]['products']):
            return self.platform_config['platforms'][platform]['products'][product].get('extends')
        return None

    def _deep_copy_dict(self, obj: Any) -> Any:
        """
        深拷贝字典对象

        Args:
            obj: 要拷贝的对象

        Returns:
            拷贝后的对象
        """
        if isinstance(obj, dict):
            return {key: self._deep_copy_dict(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._deep_copy_dict(item) for item in obj]
        else:
            return obj

    def get_platform_field_value(self, platform, field_path) -> Any:
        """
        获取平台级别的字段值（不涉及具体产品）

        Args:
            platform: 平台名称
            field_path: 字段路径

        Returns:
            字段值，如果路径不存在则返回None
        """
        try:
            # 验证平台是否存在
            if 'platforms' not in self.platform_config:
                raise ValueError("Missing 'platforms' node in configuration file")

            if platform not in self.platform_config['platforms']:
                raise ValueError(f"Platform '{platform}' not found in configuration")

            platform_data = self.platform_config['platforms'][platform]

            # 解析字段路径
            fields = field_path.split('.')
            current_value = platform_data

            for field in fields:
                if isinstance(current_value, dict) and field in current_value:
                    current_value = current_value[field]
                else:
                    return None
            return current_value
        except (TypeError, KeyError, ValueError):
            return None

    def is_machine_enabled_for_onekey_config(self, platform, machine_name):
        """
        检查指定机器是否启用了一键配置
        默认情况下不配置，只有明确设置为true的机器才执行配置

        Args:
            platform: 平台名称
            machine_name: 机器名称

        Returns:
            bool: True表示需要执行一键配置，False表示不执行
        """
        try:
            # 获取平台级别的OneKeyConfigSwitch配置
            onekey_config = self.get_platform_field_value(platform, "OneKeyConfigSwitch")

            # 如果没有OneKeyConfigSwitch配置节点，返回False（默认不配置）
            if onekey_config is None:
                log.info(f"No OneKeyConfigSwitch found for platform {platform}")
                return False

            # 如果OneKeyConfigSwitch不是字典类型，返回False
            if not isinstance(onekey_config, dict):
                log.warning(f"OneKeyConfigSwitch is not a dictionary: {type(onekey_config)}")
                return False

            # 检查机器是否在配置中
            if machine_name in onekey_config:
                # 获取机器的配置值
                machine_config = onekey_config.get(machine_name)
                # 只有明确设置为True时才执行配置
                enabled = machine_config is True
                log.info(f"Machine {machine_name} OneKeyConfigSwitch enabled: {enabled} (config value: {machine_config})")
                return enabled
            else:
                # 机器未在配置中列出，默认不配置
                log.info(f"Machine {machine_name} not found in OneKeyConfigSwitch, defaulting to disabled")
                return False

        except Exception as e:
            log.error(f"Error checking OneKeyConfigSwitch for machine {machine_name}: {e}")
            # 出错时默认不配置，确保安全
            return False

# # 使用示例
# if __name__ == "__main__":
#     try:
#         # 初始化配置管理器
#         config_manager = PlatformConfigManager()
#         print("=== 配置管理器初始化完成 ===\n")
#
#         # 1. 获取平台列表
#         platforms = config_manager.list_supported_platforms()
#         print("支持的平台:", platforms)
#         print()
#
#         # 2. 获取特定平台的产品列表
#         bay_products = config_manager.list_supported_products("Bay")
#         print("Bay平台支持的产品:", bay_products)
#         print()
#
#         # 3. 获取平台描述
#         bay_desc = config_manager.get_platform_description("Bay")
#         print("Bay平台描述:", bay_desc)
#         print()
#
#         # 4. 获取CSimulator平台U53产品的配置
#         csim_u53_config = config_manager.get_platform_product_config("CSimulator", "U53")
#         print("CSimulator U53 原始配置:", csim_u53_config)
#         print()
#
#         # 5. 获取特定字段值
#         mem_size = config_manager.get_field_value("CSimulator", "U53", "rdm_config.mem_size")
#         print("U53内存大小:", mem_size)
#         print()
#
#         # 6. 验证字段值
#         is_valid = config_manager.validate_field_value("mem_size", mem_size)
#         print("内存大小值验证结果:", is_valid)
#         print()
#
#         # 7. 获取产品模板
#         template = config_manager.get_product_template("CSimulator", "U53")
#         print("U53产品使用的模板:", template)
#         print()
#
#         # 8. 修改单个字段值
#         print("=== 测试修改单个字段值 ===")
#         print("修改前U53的内存大小:",
#               config_manager.get_field_value("CSimulator", "U53", "rdm_config.mem_size"))
#
#         # 修改内存大小
#         success = config_manager.set_field_value("CSimulator", "U53", "rdm_config.mem_size", 256)
#         print("设置内存大小为256结果:", success)
#         print("修改后U53的内存大小:",
#               config_manager.get_field_value("CSimulator", "U53", "rdm_config.mem_size"))
#         print()
#
#         # 9. 批量更新配置
#         print("=== 测试批量更新配置 ===")
#         updates = {
#             "rdm_config.raw_disk_capacity": 4000,
#             "scheduler.enable_new_schedule": True
#         }
#         batch_success = config_manager.update_platform_product_config("CSimulator", "U53", updates)
#         print("批量更新结果:", batch_success)
#         print("更新后的U53配置:",
#               config_manager.get_platform_product_config("CSimulator", "U53"))
#         print()
#
#         # 10. 添加新平台
#         print("=== 测试添加新平台 ===")
#         add_platform_success = config_manager.add_new_platform("TestPlatform", "测试平台")
#         print("添加新平台结果:", add_platform_success)
#         print("当前所有平台:", config_manager.list_supported_platforms())
#         print()
#
#         # 11. 为平台添加新产品
#         print("=== 测试为平台添加新产品 ===")
#         add_product_success = config_manager.add_product_to_platform("TestPlatform", "TEST01", "simulator_u53")
#         print("添加新产品结果:", add_product_success)
#         print("TestPlatform平台的产品:", config_manager.list_supported_products("TestPlatform"))
#         print()
#
#         # 13. 测试字段验证
#         print("=== 测试字段验证 ===")
#         # 测试有效的值
#         valid_check = config_manager.validate_field_value("rdm_manager_supply_data_mode", 1)
#         print("有效值验证结果:", valid_check)
#
#         # 测试无效的值
#         invalid_check = config_manager.validate_field_value("rdm_manager_supply_data_mode", 5)
#         print("无效值验证结果:", invalid_check)
#
#         # 测试字符串值
#         string_check = config_manager.validate_field_value("rdm_manager_enable_schedule", "new")
#         print("字符串值验证结果:", string_check)
#         print()
#
#         # 14. 测试深层嵌套字段访问
#         print("=== 测试深层嵌套字段 ===")
#         # 访问UHD产品的特殊配置
#         supply_mode = config_manager.get_field_value("CSimulator", "UHD", "rdm_manager.rdm_manager_supply_data_mode")
#         print("UHD产品RDM供数模式:", supply_mode)
#
#         pipeline_host = config_manager.get_field_value("CSimulator", "UHD", "system_manager.pipeline_host")
#         print("UHD产品Pipeline主机:", pipeline_host)
#         print()
#
#     except Exception as e:
#         print(f"错误: {e}")
