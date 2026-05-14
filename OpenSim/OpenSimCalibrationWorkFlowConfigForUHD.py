# 需求文档: OpenSim执行校正操作说明, OpenSim\Docs\LynxOpenSim执行校正配置修改说明.md

import logging
import os, sys

path = os.path.dirname(os.path.dirname(__file__))
sys.path.append(path)

import CTCIPipelineCommon
from Util.Logger import Log
from OpenSim.FileManager import *
from OpenSim.XMLManager import *
from OpenSim.Common import getProductTypeForMachineList
from OpenSim.OpenSimConfig import config

Log().initLogging()
log = logging.getLogger("UIH.default")

product_type = getProductTypeForMachineList()
machine_name = CTCIPipelineCommon.getLocalMachineName()

# 常量定义
RAWDATA_PATTERN = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
WAITING_RAW_MS = "900000"


# ==================== 辅助函数 ====================

def _add_child_node(file_path, parent_tag, target_name, child_tag, child_value, attribute_name="Name"):
    """添加子节点的通用函数"""
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value, attribute_name)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
        return success
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")
        return True


def _update_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name="Name"):
    """更新节点值的通用函数"""
    if is_exist_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name)
            if success:
                log.info(f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            return success
        else:
            log.warning(f"Node value already matches expected value, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            return True
    else:
        log.error(f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        return False


def _update_y_movement_range(file_path, target_name, low="0", high="0", best_value=None):
    """更新 YMovementRange 的 Low、High 和可选的 BestValue 属性"""
    from lxml import etree
    import os
    
    parent_tag = "CalibrationStep"
    child_tag = "YMovementRange"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    
    # 检查文件是否存在
    if not os.path.exists(file_path):
        log.error(f"File not found: {file_path}")
        return False
    
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        parser = etree.XMLParser(strip_cdata=False, recover=True)
        root = etree.fromstring(content, parser)
        if root is None:
            log.error(f"Failed to parse XML root element: {file_path}")
            return False
        
        nodes = root.xpath(xpath_expr)
        if not nodes:
            log.warning(f"YMovementRange node not found for {target_name}, skipping update.")
            return True  # 节点不存在，跳过更新
        
        attrs = [("Low", low), ("High", high)]
        if best_value is not None:
            attrs.append(("BestValue", best_value))
        
        modified = False
        for attr_name, new_value in attrs:
            current_value = nodes[0].get(attr_name)
            if current_value != new_value:
                nodes[0].set(attr_name, new_value)
                log.info(f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attr_name}, {new_value}")
                modified = True
            else:
                log.warning(f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attr_name}, {new_value}.")
        
        # 保存文件（如果有修改）
        if modified:
            tree = etree.ElementTree(root)
            tree.write(file_path, encoding='utf-8', xml_declaration=True, pretty_print=True)
        
        return True
        
    except Exception as e:
        log.error(f"Failed to update XML file: {file_path}, error: {e}")
        return False


def _add_rawdata_nodes(file_path, target_name, parent_tag="CalibrationStep", 
                       add_rawdata_pattern=True, add_is_need_rawdata=True, add_waiting_ms=True):
    """添加常用的 Rawdata 相关节点组合"""
    if add_rawdata_pattern:
        _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
    if add_is_need_rawdata:
        _add_child_node(file_path, parent_tag, target_name, "IsNeedRawdata", "True")
    if add_waiting_ms:
        _add_child_node(file_path, parent_tag, target_name, "WaitingRawAddedMs", WAITING_RAW_MS)


def _backup_if_node_exists(file_path, parent_tag, target_name):
    """如果节点存在则备份文件"""
    if is_exist_xml_node_by_name(file_path, parent_tag, target_name):
        bak_file(file_path)
        return True
    else:
        log.warning(f"XML file hasn't node: {target_name}.")
        return False


def _delete_child_node(file_path, parent_tag, target_name, child_tag, attribute_name="Name"):
    """删除指定父节点下的子节点"""
    from OpenSim.XMLManager import delete_child_node_by_name
    success = delete_child_node_by_name(file_path, parent_tag, target_name, child_tag, attribute_name)
    if success:
        log.info(f"XML file delete node: {target_name}/{child_tag}.")
    else:
        log.warning(f"XML file node not found or delete failed: {target_name}/{child_tag}.")
    return success


def _update_target_range(file_path, target_name, alias, new_value):
    """更新 TargetRange 节点值"""
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//TargetRange[@Alias='{alias}']"
    if not check_xml_node_values_by_xpath(file_path, xpath_expr, new_value):
        if update_xml_node_value_by_xpath(file_path, xpath_expr, new_value):
            log.info(f"Update successful, {target_name}, TargetRange {alias} -> {new_value}")
            return True
        else:
            log.error(f"Update failed, {target_name}, TargetRange {alias} -> {new_value}")
            return False
    else:
        log.warning(f"TargetRange {alias} already matches expected value: {new_value}")
        return True


def _update_xml_attribute(file_path, xpath_expr, attr_name, attr_value, description=None):
    """
    通过 xpath 更新节点属性的通用函数
    
    Args:
        file_path: XML 文件路径
        xpath_expr: XPath 表达式
        attr_name: 属性名
        attr_value: 属性值
        description: 日志描述（可选）
    """
    from lxml import etree
    import os
    
    desc = description or f"{xpath_expr} {attr_name}"
    
    # 检查文件是否存在
    if not os.path.exists(file_path):
        log.error(f"File not found: {file_path}")
        return False
    
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        parser = etree.XMLParser(strip_cdata=False, recover=True)
        root = etree.fromstring(content, parser)
        if root is None:
            log.error(f"Failed to parse XML root element: {file_path}")
            return False
        
        nodes = root.xpath(xpath_expr)
        if not nodes:
            log.warning(f"Node not found for xpath: {xpath_expr}, skipping attribute update.")
            return True  # 节点不存在，跳过更新
        
        # 检查当前值
        current_value = nodes[0].get(attr_name)
        if current_value == attr_value:
            log.warning(f"Attribute already matches expected value: {desc} = {attr_value}")
            return True
        
        # 直接更新属性值
        nodes[0].set(attr_name, attr_value)
        
        # 保存文件
        tree = etree.ElementTree(root)
        tree.write(file_path, encoding='utf-8', xml_declaration=True, pretty_print=True)
        log.info(f"Update successful, {desc} -> {attr_value}")
        return True
        
    except Exception as e:
        log.error(f"Failed to update XML file: {file_path}, error: {e}")
        return False


# ==================== 校正配置函数 ====================


def cross_talk_calibration(file_path):
    """Crosstalk 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    _backup_if_node_exists(file_path, parent_tag, "CrosstalkPhantomPositionWithSmallWater")
    
    # 2. CrosstalkPhantomPositionWithSmallWater 配置
    target_name = "CrosstalkPhantomPositionWithSmallWater"
    _update_y_movement_range(file_path, target_name)
    _add_rawdata_nodes(file_path, target_name)
    
    # 3. CrosstalkWorkflowForTubeA 配置
    target_name = "CrosstalkWorkflowForTubeA"
    _add_rawdata_nodes(file_path, target_name)
    _update_node_value(file_path, parent_tag, target_name, "TableTolerance", "-50,50")
    
    # 4. CrosstalkWorkflowForTubeB 配置
    target_name = "CrosstalkWorkflowForTubeB"
    _add_rawdata_nodes(file_path, target_name)
    _update_node_value(file_path, parent_tag, target_name, "TableTolerance", "-50,50")


def detetor_z_spacing_calibration(file_path):
    """DetectorZSpacing 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    _backup_if_node_exists(file_path, parent_tag, "DetectorZSpacingPhantomPositionWithSteel")
    
    # 2. DetectorZSpacingPhantomPositionWithSteel 配置
    target_name = "DetectorZSpacingPhantomPositionWithSteel"
    _update_y_movement_range(file_path, target_name)
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
    
    # 3. DetectorZSpacingWorkflow 配置
    _add_child_node(file_path, parent_tag, "DetectorZSpacingWorkflow", "RawdataDescriptionPattern", RAWDATA_PATTERN)


def high_freq_cross_scatter_calibration(file_path):
    """HighFreqCrossScatter 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    _backup_if_node_exists(file_path, parent_tag, "CrossScatterPhantomPositionWithLargeWater")
    
    # 2. CrossScatterPhantomPositionWithLargeWater 配置
    target_name = "CrossScatterPhantomPositionWithLargeWater"
    _update_y_movement_range(file_path, target_name)
    # 删除节点：CheckPoints
    _delete_child_node(file_path, parent_tag, target_name, "CheckPoints")
    _add_rawdata_nodes(file_path, target_name)
    
    # 3. 其他 CrossScatter 节点配置
    cross_scatter_targets = [
        "CrossScatterScanningForSystemA",
        "CrossScatterScanningForSystemA_BladeVersion4.1",
        "CrossScatterScanningForSystemB",
        "CrossScatterScanningForSystemB_BladeVersion4.1"
    ]
    for target_name in cross_scatter_targets:
        # 修改节点 PhantomOffCenter 的值
        _update_node_value(file_path, parent_tag, target_name, "PhantomOffCenter", "0,0,0")
        _add_rawdata_nodes(file_path, target_name)
 
 
def high_freq_cross_scatter_protocol_calibration(file_path):
    """
    在 HighFreqCrossScatterProtocol.xml 文件中的 Protocol 节点添加 ScanTarget="LargeWater" 属性
    
    Args:
        file_path: XML 文件路径
    """
    xpath_expr = ".//Protocol"
    attribute_name = "ScanTarget"
    attribute_value = "LargeWater"
    
    # 检查属性是否已存在且值正确
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, attribute_value):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 添加或更新 ScanTarget 属性
        success = add_or_update_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, attribute_value)
        if success:
            log.info(f"XML file add/update attribute: Protocol {attribute_name}={attribute_value}.")
        else:
            log.error(f"XML file add/update attribute failed: Protocol {attribute_name}={attribute_value}.")
    else:
        log.warning(f"XML file already has attribute: Protocol {attribute_name}={attribute_value}.")


def focal_spot_calibration(file_path):
    """FocalSpot 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    _backup_if_node_exists(file_path, parent_tag, "FocalSpotPhantomWithSteel")
    # 2. 将 `FocalSpotPhantomWithSteel` 整个节点注释掉
    delete_xml_node_by_name(file_path, parent_tag, "FocalSpotPhantomWithSteel")
    # 3. 将<FocalSpotPosition Value="FocalSpotPosition" IsVisible="false">
    #    修改为 <FocalSpotPosition Value="FocalSpotPosition" IsVisible="true">
    _update_xml_attribute(file_path, ".//ParameterList//FocalSpotPosition", "IsVisible", "true",
                          "ParameterList/FocalSpotPosition IsVisible")

    # 4. 修改阈值 (FSBiasToleranceDictionary) 所有 KV 值的阈值统一修改为 `-10,10`，
    #    包括 FSXBiasTolerance 和 FSZBiasTolerance 两种类型
    xpath_expr = ".//FSBiasToleranceDictionary//Item"
    new_value = "-10,10"
    if not check_xml_node_values_by_xpath(file_path, xpath_expr, new_value):
        if update_xml_node_value_by_xpath(file_path, xpath_expr, new_value):
            log.info(f"Update successful, FSBiasToleranceDictionary, all Item nodes -> {new_value}")
        else:
            log.error(f"Update failed, FSBiasToleranceDictionary, all Item nodes -> {new_value}")
    else:
        log.warning(f"All Item nodes' values already matches expected value: {new_value}")

    # 5. 校正协议Step修改 (FocalSpotCalibrationForTubeA)
    #    增加：<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    target_name = "FocalSpotCalibrationForTubeA"
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)


def rotor_balance_calibration(file_path):
    """RotorBalance 校正配置"""
    parent_tag = "CalibrationStep"
    target_name = "RotorBalanceWorkflow"
    
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)


def reference_detector_temperature_gain_calibration(file_path):
    """RDTemperatureGain 校正配置"""
    parent_tag = "CalibrationStep"
    target_name = "RDTemperatureGainStepForTubeA"
    
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
    target_name = "RDTemperatureGainStepForTubeB"
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)

def mark_bad_channel_calibration(file_path):
    """BadChannel 校正配置"""
    parent_tag = "CalibrationStep"
    target_names = [
        "BadChannelForDetectorA",
        "BadChannelForDetectorB",
        "RDBadChannelForDetectorA",
        "RDBadChannelForDetectorB"
    ]
    
    # 1. 先备份校正配置文件
    bak_file(file_path)
    
    # 2. 为每个目标节点增加 RawdataDescriptionPattern
    for target_name in target_names:
        _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)


def angulation_calibration(file_path):
    """Angulation 校正配置"""
    parent_tag = "CalibrationStep"
    target_name = "Scanning"
    
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
    _add_child_node(file_path, parent_tag, target_name, "IsNeedRawdata", "True")


def hounsfield_calibration(file_path):
    """Hounsfield 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    _backup_if_node_exists(file_path, parent_tag, "HounsfieldPhantomPositionWithSmall")
    
    # 2. 摆模节点修改 (HounsfieldPhantomPositionWithSmall)
    target_name = "HounsfieldPhantomPositionWithSmall"
    _update_y_movement_range(file_path, target_name)
    _add_rawdata_nodes(file_path, target_name)
    
    # 3. 校正协议Step修改 (所有 HounsfieldScanning 类型的步骤)
    hounsfield_targets = [
        "HounsfieldScanningForTubeA",
        "HounsfieldScanningForTubeA_BladeVersion4.1",
        "HounsfieldScanningForTubeB",
        "HounsfieldScanningForTubeB_BladeVersion4.1"
    ]
    for target_name in hounsfield_targets:
        _add_rawdata_nodes(file_path, target_name)
        # 修改 TableTolerance 为 "1,90"
        _update_node_value(file_path, parent_tag, target_name, "TableTolerance", "1,90")


def beam_heardening_calibration(file_path):
    """BeamHardening 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    _backup_if_node_exists(file_path, parent_tag, "BeamHardeningPhantomPositionWithSmall")
    
    # 2. BeamHardeningPhantomPositionWithSmall 配置
    target_name = "BeamHardeningPhantomPositionWithSmall"
    _update_y_movement_range(file_path, target_name)
    _add_rawdata_nodes(file_path, target_name)

    # 3. 校正协议Step修改 (所有 BeamHardenScanning 类型的步骤)
    beam_harden_targets = [
        "BeamHardenScanningForTubeA",
        "BeamHardenScanningForTubeA_BladeVersion4.1",
        "BeamHardenScanningForTubeB",
        "BeamHardenScanningForTubeB_BladeVersion4.1"
    ]
    for target_name in beam_harden_targets:
        _add_rawdata_nodes(file_path, target_name)


def dynamic_rotor_balance_calibration(file_path):
    """DynamicBalance 校正配置"""
    parent_tag = "CalibrationStep"
    target_name = "DynamicBalanceWorkflow"
    
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    _add_rawdata_nodes(file_path, target_name)


def tube_mechanical_alignment_calibration(file_path):
    """TubeMechanicalAlignment 校正配置"""
    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentPhantomPositionWithSteel"
    
    # 1. 备份并添加 RawdataDescriptionPattern
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    # 2. 修改 CheckPoints 节点的值为 "0,0,0"
    _update_y_movement_range(file_path, target_name, best_value="0")
    child_tag = "CheckPoints"
    new_value = "0,0,0"
    if is_exist_nested_xml_node(file_path, parent_tag, target_name, child_tag):
        xpath_expr = f".//CalibrationStep[@Name='{target_name}']//CheckPoints"
        if not check_xml_node_values_by_xpath(file_path, xpath_expr, new_value):
            success = update_nested_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value)
            if success:
                log.info(f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            log.warning(f"Nodes' values already matches expected value: {target_name} {child_tag}.")
    else:
        log.error(f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")
    _add_rawdata_nodes(file_path, target_name)
    
    # 3. TubeMechanicalAlignmentScanningForTubeA 配置
    target_name = "TubeMechanicalAlignmentScanningForTubeA"
    # 更新阈值
    _update_node_value(file_path, parent_tag, target_name, "ToleranceTubeX", "-300,300")
    _update_node_value(file_path, parent_tag, target_name, "ToleranceTubeZ", "-300,300")
    # 更新 TubeX/Z PhantomPosition
    for child_tag in ["TubeXPhantomPosition", "TubeZPhantomPosition"]:
        if is_exist_nested_xml_node(file_path, parent_tag, target_name, child_tag):
            if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, "0"):
                success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, "0")
                if success:
                    log.info(f"Update successful, {parent_tag}, {target_name}, {child_tag}, 0")
                else:
                    log.error(f"Update failed, {parent_tag}, {target_name}, {child_tag}, 0")
            else:
                log.warning(f"Nodes' values already matches expected value: {target_name} {child_tag}.")
        else:
            log.error(f"Node not found, {parent_tag}, {target_name}, {child_tag}, 0")
    # 添加 RawdataDescriptionPattern
    _add_rawdata_nodes(file_path, target_name)
    
    # 4. 校正协议Step修改 TubeMechanicalAlignmentScanningForTubeB
    target_name = "TubeMechanicalAlignmentScanningForTubeB"
    _update_node_value(file_path, parent_tag, target_name, "TubeZPhantomPosition", "0")
        
        
def tube_angle_calibration(file_path):
    """TubeAngle 校正配置"""
    parent_tag = "CalibrationStep"
    target_name = "TubeAnglePhantomPositionWithSteel"
    
    # 1. 备份并添加 RawdataDescriptionPattern
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    # 2. 更新 YMovementRange 属性
    _update_y_movement_range(file_path, target_name)
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
    
    # 3. TubeAngleWorkflow 配置
    _add_child_node(file_path, parent_tag, "TubeAngleWorkflow", "RawdataDescriptionPattern", RAWDATA_PATTERN)


def parameter_file_for_phantom_calibration(file_path):
    """
    修改 ParameterfileForPhantom.xml 文件中的配置项
    - boun: 0.05 -> 0.2 (边界容差)
    - UniformZ: 1500 -> 999999999 (均匀性Z方向阈值)
    - AreaWaterbubble: 30 -> 999999999 (水模气泡面积阈值)
    """
    if not is_exist_file(file_path):
        log.error(f"File not exist: {file_path}")
        return
    
    # 1. 先备份校正配置文件
    bak_file(file_path)
    
    # 2. 修改 boun 配置项
    tag_name = "boun"
    new_value = "0.2"
    if not check_xml_node_by_tag_name(file_path, tag_name, new_value):
        if update_xml_node_by_tag_name(file_path, tag_name, new_value):
            log.info(f"Update successful, {tag_name} -> {new_value}")
        else:
            log.error(f"Update failed, {tag_name} -> {new_value}")
    else:
        log.warning(f"Node value already matches expected value: {tag_name} = {new_value}")
    
    # 3. 修改 UniformZ 配置项
    tag_name = "UniformZ"
    new_value = "999999999"
    if not check_xml_node_by_tag_name(file_path, tag_name, new_value):
        if update_xml_node_by_tag_name(file_path, tag_name, new_value):
            log.info(f"Update successful, {tag_name} -> {new_value}")
        else:
            log.error(f"Update failed, {tag_name} -> {new_value}")
    else:
        log.warning(f"Node value already matches expected value: {tag_name} = {new_value}")
    
    # 4. 修改 AreaWaterbubble 配置项
    tag_name = "AreaWaterbubble"
    new_value = "999999999"
    if not check_xml_node_by_tag_name(file_path, tag_name, new_value):
        if update_xml_node_by_tag_name(file_path, tag_name, new_value):
            log.info(f"Update successful, {tag_name} -> {new_value}")
        else:
            log.error(f"Update failed, {tag_name} -> {new_value}")
    else:
        log.warning(f"Node value already matches expected value: {tag_name} = {new_value}")


def air_calibration(file_path):
    """Air 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    bak_file(file_path)
    
    # 2. 为 AttachedFile 节点增加 RawdataDescriptionPattern
    file_names = ["ForeignCheckStep.xml", "AirStep.xml", "AirStep_BV4.1.xml"]
    for target_name in file_names:
        _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN, "AttachedFile")
    
    # 3. 为 BadChannel 节点增加 RawdataDescriptionPattern
    bad_channel_targets = [
        "BadChannelForDetectorA", "RDBadChannelForDetectorA",
        "BadChannelForDetectorB", "RDBadChannelForDetectorB"
    ]
    for target_name in bad_channel_targets:
        _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)


def couch_moving_direction_calibration(file_path):
    """CouchMovingDirection 校正配置"""
    parent_tag = "CalibrationStep"
    
    if not is_exist_xml_node(file_path, parent_tag, "RealTimeAirCalibration", "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    _add_child_node(file_path, parent_tag, "RealTimeAirCalibration", "RawdataDescriptionPattern", RAWDATA_PATTERN)
    _add_child_node(file_path, parent_tag, "CouchMovingDirectionWorkflow", "RawdataDescriptionPattern", RAWDATA_PATTERN)


def gantry_vertical_tilt_calibration(file_path):
    """GantryVerticalTilt 校正配置"""
    parent_tag = "CalibrationStep"
    
    if not is_exist_xml_node(file_path, parent_tag, "RealTimeAirCalibration", "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    _add_child_node(file_path, parent_tag, "RealTimeAirCalibration", "RawdataDescriptionPattern", RAWDATA_PATTERN)
    _add_child_node(file_path, parent_tag, "GantryVerticalTiltWorkflow", "RawdataDescriptionPattern", RAWDATA_PATTERN)


def spectral_nonlinearity_calibration(file_path):
    """Nonlinearity 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    if not is_exist_xml_node(file_path, parent_tag, "NonlinearityPhantomPositionWithSmallWater", "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    # 2. NonlinearityPhantomPositionWithSmallWater 配置
    target_name = "NonlinearityPhantomPositionWithSmallWater"
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
    _add_child_node(file_path, parent_tag, target_name, "IsNeedRawdata", "True")
    _add_child_node(file_path, parent_tag, target_name, "WaitingRawAddedMs", WAITING_RAW_MS)
    
    # 3. NonlinearityPhantomPositionWithLargeWater 配置
    target_name = "NonlinearityPhantomPositionWithLargeWater"
    _add_rawdata_nodes(file_path, target_name)
    _update_y_movement_range(file_path, target_name)
    
    # 4. NonlinearityWorkflow 配置 (A/B System)
    for system in ["ASystem", "BSystem"]:
        target_name = f"NonlinearityWorkflowFor{system}"
        _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
        _update_node_value(file_path, parent_tag, target_name, "TableTolerance", "-99999,99999")
        _update_node_value(file_path, parent_tag, target_name, "ParallelPipelineResourceList", "4")
        _add_child_node(file_path, parent_tag, target_name, "IsNeedRawdata", "True")
        _add_child_node(file_path, parent_tag, target_name, "WaitingRawAddedMs", WAITING_RAW_MS)


def off_focal_calibration(file_path):
    """OffFocal 校正配置"""
    parent_tag = "CalibrationStep"
    target_name = "OffFocalPhantomPositionWithSmallWater"
    
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    _add_rawdata_nodes(file_path, target_name)
    _add_rawdata_nodes(file_path, "OffFocalWorkflowForASystem")
    _add_rawdata_nodes(file_path, "OffFocalWorkflowForASystem_BladeVersion4.1")
    
    
def channel_position_calibration(file_path):
    """ChannelPosition 校正配置"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    _backup_if_node_exists(file_path, parent_tag, "ChannelPositionPhantomPositionWithPin")
    
    # 2. 修改 CalibrationType IsVisible 属性
    _update_xml_attribute(file_path, ".//ParameterList//CalibrationType", "IsVisible", "True", 
                          "ParameterList/CalibrationType IsVisible")
    
    # 3. 摆模节点修改（针模）- YMovementRange 保持不变，仅添加 rawdata 节点
    _add_rawdata_nodes(file_path, "ChannelPositionPhantomPositionWithPin")
    
    # 4. DetectorPositionX 校正协议 Step 修改
    _add_rawdata_nodes(file_path, "DetectorPositionXScanningDataPathA")
    _add_rawdata_nodes(file_path, "DetectorPositionXScanningDataPathB")
    
    # 5. 摆模节点修改（钢珠模）- 修改 YMovementRange 并添加 rawdata 节点
    target_name = "ChannelPositionPhantomPositionWithSteel"
    _update_y_movement_range(file_path, target_name)
    _add_rawdata_nodes(file_path, target_name)


def collimator_test_calibration(file_path):
    """CollimatorTest 校正配置"""
    parent_tag = "CalibrationStep"
    target_name = "CollimatorTestWithSliceShaderMethodForTubeA"

    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    _add_rawdata_nodes(file_path, target_name)


def collimator_z_calibration(file_path):
    """CollimatorZ 校正配置"""
    parent_tag = "CalibrationStep"
    if product_type == "U86":
        target_name = "CollimatorTestWithSliceShaderMethod"
    elif product_type in ["U66A", "U66B"]:
        target_name = "CollimatorZWorkflowForWiderBlade"
    
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
    _add_child_node(file_path, parent_tag, target_name, "IsNeedRawdata", "True")


def pre_calibration_of_cllomator_calibration(file_path):
    """PreCalibrationOfCollimator 校正配置"""
    parent_tag = "CalibrationStep"
    if product_type == "U86":
        target_name = "CollimatorTestWithSliceShaderMethod"
    elif product_type in ["U66A", "U66B"]:
        target_name = "PreCalibrationOfCollimatorWorkflowForWiderBlade"
    
    if not is_exist_xml_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern"):
        bak_file(file_path)
    
    _add_child_node(file_path, parent_tag, target_name, "RawdataDescriptionPattern", RAWDATA_PATTERN)
    _add_child_node(file_path, parent_tag, target_name, "IsNeedRawdata", "True")


def phantom_config(file_path):
    tag_name = "AreaWaterbubble"
    target_value = "999999999"
    if is_exist_file(file_path):
        if not check_xml_node_by_tag_name(file_path, tag_name, target_value):
            # 1. 先备份校正配置文件
            bak_file(file_path)
            success = update_xml_node_by_tag_name(file_path, tag_name, target_value)
            if success:
                log.info(f"XML file update node: {tag_name} {target_value}.")
            else:
                log.error("XML file update failed.")
        else:
            log.warning(f"XML file already has node: {tag_name} {target_value}.")

        tag_name = "UniformZ"
        target_value = "999999999"
        if not check_xml_node_by_tag_name(file_path, tag_name, target_value):
            success = update_xml_node_by_tag_name(file_path, tag_name, target_value)
            if success:
                log.info(f"XML file update node: {tag_name} {target_value}.")
            else:
                log.error("XML file update failed.")
        else:
            log.warning(f"XML file already has node: {tag_name} {target_value}.")
    else:
        log.error(f"XML file not exist: {file_path}.")


def system_geometry_calibration(file_path):
    """SystemGeometry 校正配置 (SID/SDD)"""
    parent_tag = "CalibrationStep"
    
    # 1. 备份校正配置文件
    bak_file(file_path)
    
    # 2. 摆模节点修改（小水模）SystemGeometryPhantomPositionWithSmallWater
    target_name = "SystemGeometryPhantomPositionWithSmallWater"
    _update_y_movement_range(file_path, target_name)
    _add_rawdata_nodes(file_path, target_name)
    
    # 3. SID校正协议Step修改 (SIDCalibrationWorkflow)
    target_name = "SIDCalibrationWorkflow"
    _update_target_range(file_path, target_name, "SIDRange", "1500")
    _add_rawdata_nodes(file_path, target_name)
    
    # 4. 摆模节点修改（钢珠模）SystemGeometryPhantomPositionWithCone
    target_name = "SystemGeometryPhantomPositionWithCone"
    _update_y_movement_range(file_path, target_name)
    _add_rawdata_nodes(file_path, target_name)
    
    # 5. SDD校正协议Step修改 (SDDCalibrationWorkflow)
    target_name = "SDDCalibrationWorkflow"
    _update_target_range(file_path, target_name, "SDDRange", "1200")
    _add_rawdata_nodes(file_path, target_name)


def image_geometry_calibration(file_path):
    """ImageGeometry（图像几何校正）配置"""
    # 1. 备份校正配置文件
    bak_file(file_path)

    # 2. 摆模节点修改（小水模 QA）ImageGeometryPhantomPositionWithSmallWaterQA
    target_name = "ImageGeometryPhantomPositionWithSmallWaterQA"
    _add_rawdata_nodes(file_path, target_name)

    # 3. 校正协议 Step 修改 ImageGeometryWorkflow
    target_name = "ImageGeometryWorkflow"
    _add_rawdata_nodes(file_path, target_name)


def opensim_calibration_config_for_UHD():
    # 1. OpenSim 执行校正前请先备份Acq和Recon校正表
    acq_table_path = r"D:\UIH\appdata\CT\SystemController\AcqCalibrationTable"
    recon_table_path = r"D:\UIH\appdata\CT\SystemController\ReconCalibrationTable"
    bak_file(acq_table_path)
    bak_file(recon_table_path)
    
    calibration_config_path = r"D:\UIH\appdata\CT\Service\Calibration"
    parameter_file_for_phantom_calibration_path = calibration_config_path + r"\Phantom\ParameterfileForPhantom.xml"
    air_calibration_path = calibration_config_path + r"\Air\Air.xml"
    mark_bad_channel_calibration_path = calibration_config_path + r"\Air\BadChannel.xml"
    couch_moving_direction_calibration_path = calibration_config_path + r"\CouchTilt\CouchTilt.xml"
    cross_talk_calibration_path = calibration_config_path + r"\Crosstalk\Crosstalk.xml"
    detetor_z_spacing_calibration_path = calibration_config_path + r"\DetectorZSpacing\DetectorZSpacing.xml"
    high_freq_cross_scatter_calibration_path = calibration_config_path + r"\HighFreqCrossScatter\HighFreqCrossScatter.xml"
    high_freq_cross_scatter_protocol_calibration_path = calibration_config_path + r"\HighFreqCrossScatter\HighFreqCrossScatterProtocol.xml"
    spectral_nonlinearity_calibration_path = calibration_config_path + r"\Nonlinearity\Nonlinearity.xml"
    off_focal_calibration_path = calibration_config_path + r"\OffFocal\OffFocal.xml"
    tube_mechanical_alignment_calibration_path = calibration_config_path + r"\TubeMechanicalAlignment\TubeMechanicalAlignment.xml"
    tube_angle_calibration_path = calibration_config_path + r"\TubeAngle\TubeAngle.xml"
    reference_detector_temperature_gain_calibration_path = calibration_config_path + r"\RDTemperatureGain\RDTemperatureGain.xml"
    collimator_test_calibration_path = calibration_config_path + r"\CollimatorZ\CollimatorTest.xml"
    dynamic_rotor_balance_calibration_path = calibration_config_path + r"\DynamicRotorBalance\DynamicRotorBalance.xml"
    focal_spot_calibration_path = calibration_config_path + r"\FocalSpot\FocalSpot.xml"
    beam_heardening_calibration_path = calibration_config_path + r"\BeamHardening\BeamHardening.xml"
    hounsfield_calibration_path = calibration_config_path + r"\Hounsfield\Hounsfield.xml"
    system_geometry_calibration_path = calibration_config_path + r"\SystemGeometry\SystemGeometry.xml"
    channel_position_calibration_path = calibration_config_path + r"\ChannelPosition\ChannelPosition.xml"
    image_geometry_calibration_path = calibration_config_path + r"\ImageGeometry\ImageGeometry.xml"
    

    parameter_file_for_phantom_calibration(parameter_file_for_phantom_calibration_path)
    air_calibration(air_calibration_path)
    mark_bad_channel_calibration(mark_bad_channel_calibration_path)
    couch_moving_direction_calibration(couch_moving_direction_calibration_path)
    cross_talk_calibration(cross_talk_calibration_path)
    detetor_z_spacing_calibration(detetor_z_spacing_calibration_path)
    high_freq_cross_scatter_calibration(high_freq_cross_scatter_calibration_path)
    high_freq_cross_scatter_protocol_calibration(high_freq_cross_scatter_protocol_calibration_path)
    spectral_nonlinearity_calibration(spectral_nonlinearity_calibration_path)
    off_focal_calibration(off_focal_calibration_path)
    tube_mechanical_alignment_calibration(tube_mechanical_alignment_calibration_path)
    tube_angle_calibration(tube_angle_calibration_path)
    reference_detector_temperature_gain_calibration(reference_detector_temperature_gain_calibration_path)
    collimator_test_calibration(collimator_test_calibration_path)
    dynamic_rotor_balance_calibration(dynamic_rotor_balance_calibration_path)
    focal_spot_calibration(focal_spot_calibration_path)
    beam_heardening_calibration(beam_heardening_calibration_path)
    hounsfield_calibration(hounsfield_calibration_path)
    system_geometry_calibration(system_geometry_calibration_path)
    channel_position_calibration(channel_position_calibration_path)
    image_geometry_calibration(image_geometry_calibration_path)
    
    
if __name__ == "__main__":
    machine_name = "OpenSim06"
    product_type = "UHD"
    opensim_calibration_config_for_UHD()
