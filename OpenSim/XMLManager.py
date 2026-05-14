import os
from lxml import etree


def is_exist_xml_node(xml_file_path, parent_tag, target_parent_name, child_tag, attribute_name="Name"):
    """
    判断指定的 XML 文件中，特定父节点内是否存在子节点

    Args:
        xml_file_path: XML 文件路径
        target_parent_name: 目标父节点的属性名（如 Name）的值
        parent_tag: 父节点的标签名（如 CalibrationStep）
        child_tag: 要检查的子节点标签名

    Returns:
        bool: 如果存在返回 True，否则返回 False
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(xml_file_path):
            return False

        # 直接读取内容并处理BOM
        with open(xml_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 移除BOM字符
        content = content.replace('\ufeff', '')

        # 使用与 add_xml_node 一致的解析方法
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        root = etree.fromstring(content.encode('utf-8'), parser)

        if root is None:
            return False

        # 查找目标父节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']"
        parent_nodes = root.xpath(xpath_expr)

        if parent_nodes:
            parent_node = parent_nodes[0]
            # 检查子节点是否存在
            child_nodes = parent_node.findall(child_tag)
            return len(child_nodes) > 0
        else:
            return False

    except Exception as e:
        return False


def is_exist_xml_node_by_name(xml_file_path, parent_tag, target_parent_name, attribute_name="Name"):
    # 根据属性名称, 判断parent_tag节点是否存在
    """
    根据 Name 属性判断节点是否存在

    Args:
        xml_file_path: XML 文件路径
        parent_tag: 父节点的标签名（如 CalibrationStep）
        target_parent_name: 目标父节点的 Name 属性值

    Returns:
        bool: 如果存在返回 True，否则返回 False
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(xml_file_path):
            return False

        # 直接读取内容并处理BOM
        with open(xml_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 移除BOM字符
        content = content.replace('\ufeff', '')

        # 使用与 add_xml_node 一致的解析方法
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        root = etree.fromstring(content.encode('utf-8'), parser)

        if root is None:
            return False

        # 查找目标父节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']"
        parent_nodes = root.xpath(xpath_expr)

        return len(parent_nodes) > 0

    except Exception as e:
        return False


def is_exist_nested_xml_node(xml_file_path, parent_tag, target_parent_name, child_tag, attribute_name="Name"):
    """
    判断指定的 XML 文件中，特定父节点内嵌套结构中的子节点是否存在

    Args:
        xml_file_path: XML 文件路径
        parent_tag: 爡节点的标签名（如 CalibrationStep）
        target_parent_name: 目标父节点的属性名（如 Name）的值
        child_tag: 要检查的子节点标签名
        attribute_name: 用于查找父节点的属性名，默认为 "Name"

    Returns:
        bool: 如果存在返回 True，否则返回 False
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(xml_file_path):
            return False

        # 直接读取内容并处理BOM
        with open(xml_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 移除BOM字符
        content = content.replace('\ufeff', '')

        # 使用与 add_xml_node 一致的解析方法
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        root = etree.fromstring(content.encode('utf-8'), parser)

        if root is None:
            return False

        # 查找目标父节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']"
        parent_nodes = root.xpath(xpath_expr)

        if parent_nodes:
            parent_node = parent_nodes[0]

            # 查找嵌套结构中的子节点
            nested_nodes = parent_node.xpath(f".//{child_tag}")

            return len(nested_nodes) > 0
        else:
            return False

    except Exception as e:
        return False


def add_xml_node(xml_file_path, parent_tag, target_parent_name, child_tag, child_value, attribute_name="Name"):
    """
    在指定的 XML 文件中，向特定父节点内添加子节点
    """
    try:
        # 首先检查文件是否存在和内容
        if not os.path.exists(xml_file_path):
            print(f"Error: XML file does not exist: {xml_file_path}")
            return False

        # 直接读取内容并处理
        with open(xml_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 移除BOM字符
        content = content.replace('\ufeff', '')

        # 使用 fromstring 解析
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        root = etree.fromstring(content.encode('utf-8'), parser)

        if root is None:
            print(f"Error: Failed to parse XML content from: {xml_file_path}")
            return False

        # 查找目标父节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']"
        parent_nodes = root.xpath(xpath_expr)

        if parent_nodes:
            parent_node = parent_nodes[0]

            # 检查子节点是否已存在
            existing_child = parent_node.find(child_tag)
            if existing_child is not None:
                print(f"Warning: Child node '{child_tag}' already exists in '{target_parent_name}'")
                return True

            # 创建新的子节点
            child_node = etree.SubElement(parent_node, child_tag)
            child_node.text = child_value

            # 创建新树并保存
            tree = etree.ElementTree(root)
            tree.write(xml_file_path,
                       encoding='utf-8',
                       xml_declaration=True,
                       pretty_print=True)
            return True
        else:
            print(
                f"Warning: Parent node '{parent_tag}' with {attribute_name}='{target_parent_name}' not found in {xml_file_path}")
            return False

    except etree.XMLSyntaxError as e:
        print(f"XML Syntax Error parsing file {xml_file_path}: {str(e)}")
        return False
    except Exception as e:
        print(f"Error adding XML node: {str(e)}")
        return False


def delete_xml_node_by_name(xml_file_path, parent_tag, target_parent_name, attribute_name="Name"):
    """
    根据 Name 属性删除某个父节点及其所有子节点

    Args:
        xml_file_path: XML 文件路径
        parent_tag: 父节点的标签名（如 CalibrationStep）
        target_parent_name: 目标父节点的 Name 属性值

    Returns:
        bool: 如果删除成功返回 True，否则返回 False
    """
    try:
        # 解析 XML 文件
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找目标父节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']"
        parent_nodes = root.xpath(xpath_expr)

        if parent_nodes:
            parent_node = parent_nodes[0]
            # 从父节点中移除目标节点
            parent_node.getparent().remove(parent_node)

            # 保存修改后的 XML 文件
            tree.write(xml_file_path,
                       encoding='utf-8',
                       xml_declaration=True,
                       pretty_print=True)
            return True
        else:
            return False

    except Exception as e:
        return False


def delete_child_node_by_name(xml_file_path, parent_tag, target_parent_name, child_tag, attribute_name="Name"):
    """
    删除指定父节点下的某个子节点

    Args:
        xml_file_path: XML 文件路径
        parent_tag: 父节点的标签名（如 CalibrationStep）
        target_parent_name: 目标父节点的 Name 属性值
        child_tag: 要删除的子节点标签名
        attribute_name: 用于定位父节点的属性名，默认为 "Name"

    Returns:
        bool: 如果删除成功返回 True，否则返回 False
    """
    try:
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找目标父节点下的子节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']//{child_tag}"
        child_nodes = root.xpath(xpath_expr)

        if child_nodes:
            for child_node in child_nodes:
                child_node.getparent().remove(child_node)

            tree.write(xml_file_path,
                       encoding='utf-8',
                       xml_declaration=True,
                       pretty_print=True)
            return True
        else:
            return False

    except Exception as e:
        return False


def update_xml_node_by_tag_name(xml_file_path, tag_name, new_value):
    """
    通过标签名修改XML文件中指定节点的值

    Args:
        xml_file_path: XML 文件路径
        tag_name: 要修改的标签名
        new_value: 新的节点值

    Returns:
        bool: 如果成功修改返回 True，否则返回 False
    """
    try:
        # 解析 XML 文件
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找指定标签名的节点
        nodes = root.xpath(f"//{tag_name}")

        if nodes:
            # 修改节点值
            nodes[0].text = str(new_value)

            # 保存修改后的 XML 文件
            tree.write(xml_file_path,
                       encoding='utf-8',
                       xml_declaration=True,
                       pretty_print=True)
            return True
        else:
            return False

    except Exception as e:
        print(f"Error updating node {tag_name}: {str(e)}")
        return False


def update_xml_node_value(xml_file_path, parent_tag, target_parent_name, child_tag, new_value, attribute_name="Name"):
    """
    修改指定 XML 文件中某个子节点的值

    Args:
        xml_file_path: XML 文件路径
        target_parent_name: 目标父节点的属性名（如 Name）的值
        parent_tag: 父节点的标签名（如 CalibrationStep）
        child_tag: 要修改的子节点标签名
        new_value: 新的节点内容

    Returns:
        bool: 如果成功修改返回 True，否则返回 False
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(xml_file_path):
            return False

        # 直接读取内容并处理BOM
        with open(xml_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 移除BOM字符
        content = content.replace('\ufeff', '')

        # 使用与 add_xml_node 一致的解析方法
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        root = etree.fromstring(content.encode('utf-8'), parser)

        if root is None:
            return False

        # 查找目标父节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']"
        parent_nodes = root.xpath(xpath_expr)

        if parent_nodes:
            parent_node = parent_nodes[0]
            # 查找要修改的子节点
            child_nodes = parent_node.findall(child_tag)

            if child_nodes:
                # 修改子节点的值
                child_nodes[0].text = new_value

                # 创建新树并保存
                tree = etree.ElementTree(root)
                tree.write(xml_file_path,
                           encoding='utf-8',
                           xml_declaration=True,
                           pretty_print=True)
                return True
            else:
                return False
        else:
            return False

    except Exception as e:
        return False


def update_nested_xml_node_value(xml_file_path, parent_tag, target_parent_name, child_tag, new_value,
                                 attribute_name="Name"):
    """
    修改指定 XML 文件中嵌套结构中某个子节点的值

    Args:
        xml_file_path: XML 文件路径
        parent_tag: 爡节点的标签名（如 CalibrationStep）
        target_parent_name: 目标父节点的属性名（如 Name）的值
        child_tag: 要修改的子节点标签名
        new_value: 新的节点内容
        attribute_name: 用于查找父节点的属性名，默认为 "Name"

    Returns:
        bool: 如果成功修改返回 True，否则返回 False
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(xml_file_path):
            return False

        # 直接读取内容并处理BOM
        with open(xml_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 移除BOM字符
        content = content.replace('\ufeff', '')

        # 使用与 add_xml_node 一致的解析方法
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        root = etree.fromstring(content.encode('utf-8'), parser)

        if root is None:
            return False

        # 查找目标父节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']"
        parent_nodes = root.xpath(xpath_expr)

        if parent_nodes:
            parent_node = parent_nodes[0]

            # 查找嵌套结构中的子节点
            nested_nodes = parent_node.xpath(f".//{child_tag}")

            if nested_nodes:
                # 修改子节点的值
                nested_nodes[0].text = new_value

                # 创建新树并保存 - 使用与 add_xml_node 一致的方式
                tree = etree.ElementTree(root)
                tree.write(xml_file_path,
                           encoding='utf-8',
                           xml_declaration=True,
                           pretty_print=True)
                return True
            else:
                return False
        else:
            return False

    except Exception as e:
        return False


# 更新某些项的值
def update_xml_node_value_by_xpath(xml_file_path, xpath_expr, new_value):
    """
    根据 XPath 表达式批量更新 XML 节点的值

    Args:
        xml_file_path: XML 文件路径
        xpath_expr: XPath 表达式，用于定位要修改的节点
        new_value: 新的节点内容

    Returns:
        bool: 如果成功修改返回 True，否则返回 False
    """
    try:
        # 解析 XML 文件
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找所有匹配的节点
        nodes = root.xpath(xpath_expr)

        if nodes:
            # 修改所有匹配节点的值
            for node in nodes:
                node.text = new_value

            # 保存修改后的 XML 文件
            tree.write(xml_file_path,
                       encoding='utf-8',
                       xml_declaration=True,
                       pretty_print=True)
            return True
        else:
            return False

    except Exception as e:
        return False


def update_xml_attribute_value_by_xpath(xml_file_path, xpath_expr, attribute_name, new_value):
    """
    根据 XPath 表达式定位节点并修改其属性值

    Args:
        xml_file_path: XML 文件路径
        xpath_expr: XPath 表达式，用于定位要修改的节点
        attribute_name: 要修改的属性名（如 Low, High, BestValue等）
        new_value: 新的属性值

    Returns:
        bool: 如果成功修改返回 True，否则返回 False
    """
    try:
        # 解析 XML 文件
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找所有匹配的节点
        nodes = root.xpath(xpath_expr)

        if nodes:
            # 修改第一个匹配节点的指定属性值
            nodes[0].set(attribute_name, new_value)

            # 保存修改后的 XML 文件
            tree.write(xml_file_path,
                       encoding='utf-8',
                       xml_declaration=True,
                       pretty_print=True)
            return True
        else:
            return False

    except Exception as e:
        return False


def check_xml_node_by_tag_name(xml_file_path, tag_name, expected_value):
    """
    检查XML文件中指定标签名的节点值是否与预期值一致

    Args:
        xml_file_path: XML 文件路径
        tag_name: 要检查的标签名
        expected_value: 期望的节点值

    Returns:
        bool: 如果节点值等于期望值返回 True，否则返回 False
    """
    try:
        # 解析 XML 文件
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找指定标签名的节点
        nodes = root.xpath(f"//{tag_name}")

        if nodes:
            # 检查节点值是否等于期望值
            return nodes[0].text == str(expected_value)
        else:
            return False

    except Exception as e:
        print(f"Error checking node {tag_name}: {str(e)}")
        return False


def check_xml_node_value(xml_file_path, parent_tag, target_parent_name, child_tag, expected_value,
                         attribute_name="Name"):
    """
    检查XML文件中指定子节点的值是否等于期望值

    Args:
        xml_file_path: XML 文件路径
        parent_tag: 父节点的标签名（如 CalibrationStep）
        target_parent_name: 目标父节点的属性名（如 Name）的值
        child_tag: 要检查的子节点标签名
        expected_value: 期望的节点值
        attribute_name: 用于查找父节点的属性名，默认为 "Name"

    Returns:
        bool: 如果节点值等于期望值返回 True，否则返回 False
    """
    try:
        # 解析 XML 文件
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找目标父节点
        xpath_expr = f".//{parent_tag}[@{attribute_name}='{target_parent_name}']"
        parent_nodes = root.xpath(xpath_expr)

        if parent_nodes:
            parent_node = parent_nodes[0]
            # 查找要检查的子节点
            child_nodes = parent_node.findall(child_tag)

            if child_nodes:
                # 检查子节点的值是否等于期望值
                return child_nodes[0].text == expected_value

        return False

    except Exception as e:
        return False


def check_xml_node_values_by_xpath(xml_file_path, xpath_expr, expected_value):
    """
    检查XML文件中指定XPath表达式匹配的所有节点值是否都等于期望值

    Args:
        xml_file_path: XML 文件路径
        xpath_expr: XPath 表达式，用于定位要检查的节点
        expected_value: 期望的节点值

    Returns:
        bool: 如果所有节点的值都等于期望值则返回 True（不需要更新），否则返回 False（需要更新）
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(xml_file_path):
            return True  # 文件不存在，不需要更新

        # 直接读取内容并处理BOM
        with open(xml_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 移除BOM字符
        content = content.replace('\ufeff', '')

        # 使用与 add_xml_node 一致的解析方法
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        root = etree.fromstring(content.encode('utf-8'), parser)

        if root is None:
            return True  # 解析失败，保守起见认为不需要更新

        # 查找所有匹配的节点
        nodes = root.xpath(xpath_expr)

        if nodes:
            # 检查是否所有节点的值都等于期望值
            for node in nodes:
                if node.text != expected_value:
                    return False  # 发现有节点值不等于期望值，需要更新

            # 所有节点的值都等于期望值，不需要更新
            return True
        else:
            # 没有找到匹配的节点
            return True  # 没有节点，也不需要更新

    except Exception as e:
        return True  # 出错时，保守起见认为不需要更新


def check_xml_node_attribute_by_xpath(xml_file_path, xpath_expr, attribute_name, expected_value):
    """
    根据 XPath 表达式定位节点并检查其属性值是否等于期望值

    Args:
        xml_file_path: XML 文件路径
        xpath_expr: XPath 表达式，用于定位要检查的节点
        attribute_name: 要检查的属性名（如 Low, High, BestValue等）
        expected_value: 期望的属性值

    Returns:
        bool: 如果节点属性值等于期望值返回 True，否则返回 False
    """
    try:
        # 解析 XML 文件
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找所有匹配的节点
        nodes = root.xpath(xpath_expr)

        if nodes:
            # 检查第一个匹配节点的指定属性值是否等于期望值
            actual_value = nodes[0].get(attribute_name)
            return actual_value == expected_value

        return False

    except Exception as e:
        return False


def add_or_update_xml_node_attribute_by_xpath(xml_file_path, xpath_expr, attribute_name, attribute_value):
    """
    根据 XPath 表达式定位节点并添加或更新其属性值

    Args:
        xml_file_path: XML 文件路径
        xpath_expr: XPath 表达式，用于定位要修改的节点（如 ".//Protocol"）
        attribute_name: 要添加或修改的属性名（如 ScanTarget）
        attribute_value: 属性值（如 LargeWater）

    Returns:
        bool: 如果成功添加/修改返回 True，否则返回 False
    """
    try:
        # 解析 XML 文件
        parser = etree.XMLParser(strip_cdata=False, recover=True, encoding='utf-8')
        tree = etree.parse(xml_file_path, parser)
        root = tree.getroot()

        # 查找所有匹配的节点
        nodes = root.xpath(xpath_expr)

        if nodes:
            # 给第一个匹配节点添加或更新指定属性
            nodes[0].set(attribute_name, attribute_value)

            # 保存修改后的 XML 文件
            tree.write(xml_file_path,
                       encoding='utf-8',
                       xml_declaration=True,
                       pretty_print=True)
            return True
        else:
            return False

    except Exception as e:
        return False


# 使用示例
if __name__ == "__main__":
    xml_path = r"D:\UIH\appdata\CT\Service\Calibration\Filament\Filament.xml"
    parent_tag = "CalibrationStep"
    target_name = "FilamentWorkflowStage1"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"

    bool_ = is_exist_xml_node(xml_path, parent_tag, target_name, child_tag)
    print(bool_)

    success = add_xml_node(xml_path, parent_tag, target_name, child_tag, child_value)
    if success:
        print("XML 文件已更新")
    else:
        print("更新失败")

    bool_ = is_exist_xml_node(xml_path, parent_tag, target_name, child_tag)
    print(bool_)
