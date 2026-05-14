# 需求文档: OpenSim执行校正操作说明, https://uih.feishu.cn/wiki/LOSKwkaYyimbJNkI7HCcpENonQg
# 需求文档中 "注意事项" 未实现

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
from OpenSim.OpenSimCalibrationWorkFlowConfigForUHD import opensim_calibration_config_for_UHD
from OpenSim.OpenSimCalibrationWorkFlowConfigForU86 import opensim_calibration_config_for_U86

Log().initLogging()
log = logging.getLogger("UIH.default")

product_type = getProductTypeForMachineList()
machine_name = CTCIPipelineCommon.getLocalMachineName()


# ============= 辅助函数 ==================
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
    
    
    
# ============= 辅助函数 ==================


def filament_optimization_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "FilamentWorkflowStage1"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件路径下面的Filament.xml文件
        bak_file(file_path)
        # 2. 修改Filament.xml文件，校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 2. 修改Filament.xml文件，校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    target_name = "FilamentWorkflowStage2"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def gear_ratio_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "GearRatioCalibration"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if is_exist_file(file_path):
        if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
            # 1. 先备份校正配置文件路径下面的GearRatio.xml文件
            bak_file(file_path)
            # 2. 修改GearRatio.xml文件，校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
            success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
            if success:
                log.info(f"XML file add node: {target_name} {child_tag}.")
            else:
                log.error(f"XML file add failed: {target_name} {child_tag}.")
        else:
            log.warning(f"XML file already has node: {target_name} {child_tag}.")
    else:
        log.error(f"XML file not exist: {file_path}. For example, U86 has no GearRatio.xml file.")


def cross_talk_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "CrosstalkPhantomPositionWithSmallWater"
    if is_exist_xml_node_by_name(file_path, parent_tag, target_name):
        # 1. 先备份校正配置文件路径D:\UIH\appdata\CT\Service\Calibration\Crosstalk下面的Crosstalk.xml文件
        bak_file(file_path)
        # 2. 修改Crosstalk.xml文件，注释摆模节点
        # todo: step2 
        # delete_xml_node_by_name(file_path, parent_tag, target_name)
    else:
        log.warning(f"XML file hasn't node: {target_name}.")
        
    # 2. 修改Crosstalk.xml文件，校正协议Step增加以下节点
    # <RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    target_name = "CrosstalkPhantomPositionWithSmallWater"
    _update_y_movement_range(file_path, target_name)
        
    target_name = "CrosstalkPhantomPositionWithSmallWater"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 3. 修改Crosstalk.xml文件，校正协议Step增加以下节点
    # <RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    target_name = "CrosstalkWorkflow"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 4. 修改校正配置文件阈值（阈值可以根据校正结果调整，建议直接改大点儿，比如±50）
    parent_tag = "CalibrationStep"
    target_name = "CrosstalkWorkflow"
    child_tag = "TableTolerance"
    new_value = "-50,50"
    if is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            # 这里表示节点存在且值已经等于 new_value, 不需要修改
            log.warning(
                f"Node value already matches expected value, {parent_tag}, {target_name}, {child_tag}, {new_value}")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")


def focal_spot_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "FocalSpotPhantomWithSteel"
    if is_exist_xml_node_by_name(file_path, parent_tag, target_name):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 修改FocalSpot.xml文件，注释摆模节点
        # delete_xml_node_by_name(file_path, parent_tag, target_name)
    else:
        log.warning(f"XML file hasn't node: {target_name}.")
        
    _update_y_movement_range(file_path, target_name, best_value="0")
        
    target_name = "FocalSpotPhantomWithSteel"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 3. 修改FocalSpot.xml文件，校正协议Step增加以下节点（需要先检查是否已经存在该节点，若存在，不需要额外增加）
    # <RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    target_name = "FocalSpotCalibration"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 4. 修改校正配置文件阈值（阈值可以根据校正结果调整，建议直接改大点儿，比如±50）
    parent_tag = "CalibrationStep"
    target_name = "FocalSpotCalibration"
    child_tag = "FSCVXTolerance"
    new_value = "-999999,999999"
    if is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            # 这里表示节点存在且值已经等于 new_value, 不需要修改
            log.warning(
                f"Node value already matches expected value, {parent_tag}, {target_name}, {child_tag}, {new_value}")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")

    parent_tag = "CalibrationStep"
    target_name = "FocalSpotCalibration"
    child_tag = "FSCVZTolerance"
    new_value = "-999999,999999"
    if is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            # 这里表示节点存在且值已经等于 new_value, 不需要修改
            log.warning(
                f"Node value already matches expected value, {parent_tag}, {target_name}, {child_tag}, {new_value}")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")

    # 更新所有 Item 节点的值为 -100, 100
    xpath_expr = "//FSBiasToleranceDictionary//Item"
    new_value = "-100,100"
    if not check_xml_node_values_by_xpath(file_path, xpath_expr, new_value):
        success = update_xml_node_value_by_xpath(file_path, xpath_expr, new_value)
        if success:
            log.info(f"xpath_expr: {xpath_expr}, new_value: {new_value}")
        else:
            log.error("Failed to update Item nodes' values")
    else:
        log.warning(f"All Item nodes' values already matches expected value: {new_value}")


def rotor_balance_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "RotorBalanceWorkflow"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"

    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def reference_detector_temperature_gain_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "RDTemperatureGainStep"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"

    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file update failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def mark_bad_channel_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "RDBadChannelStep.xml"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    attribute_name = "AttachedFile"

    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value, attribute_name)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    target_name = "BadChannelStep.xml"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
        # 2. 正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value, attribute_name)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def angulation_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "Scanning"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"

    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "Scanning"
    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # . 正协议Step增加以下节点<IsNeedRawdata>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def hounsfield_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "HounsfieldPhantomPositionWithSmall"
    if is_exist_xml_node_by_name(file_path, parent_tag, target_name):
        # 1. 先备份校正配置文件路径D:\UIH\appdata\CT\Service\Calibration\Crosstalk下面的Crosstalk.xml文件
        bak_file(file_path)
        # 2. 修改Crosstalk.xml文件，注释摆模节点
        # delete_xml_node_by_name(file_path, parent_tag, target_name)
    else:
        log.warning(f"XML file hasn't node: {target_name}.")

    # 2. 修改Hounsfield.xml文件，小水模摆模节点增加节点
    # <RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    parent_tag = "CalibrationStep"
    target_name = "HounsfieldPhantomPositionWithSmall"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "HounsfieldScanning"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 3. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 4. 修改Hounsfield.xml文件，修改校正协议Step中阈值
    parent_tag = "CalibrationStep"
    target_name = "HounsfieldScanning"
    child_tag = "TableTolerance"
    new_value = "1,90"
    if is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            log.warning(f"Nodes' values already matches expected value: {target_name} {child_tag}.")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")


def beam_heardening_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "BeamHardeningPhantomPositionWithSmall"

    if is_exist_xml_node_by_name(file_path, parent_tag, target_name):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 删除摆模节点
        # delete_xml_node_by_name(file_path, parent_tag, target_name)
    else:
        log.warning(f"XML file hasn't node: {target_name}.")
    
    # 2. 修改BeamHardening.xml文件，小水模摆模节点偏心修改为0，同时增加节点
    # <RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    _update_y_movement_range(file_path, target_name)
    
    parent_tag = "CalibrationStep"
    target_name = "BeamHardeningPhantomPositionWithSmall"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 3. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "BeamHardenScanning"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 3. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def dynamic_rotor_balance_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "DynamicBalanceWorkflow"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"

    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")
    
    parent_tag = "CalibrationStep"
    target_name = "DynamicBalanceWorkflow"
    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")
        
    parent_tag = "CalibrationStep"
    target_name = "DynamicBalanceWorkflow"
    child_tag = "WaitingRawAddedMs"
    child_value = "900000"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def tube_mechanical_alignment_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentPhantomPositionWithSteel"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"

    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentPhantomPositionWithSteel"
    child_tag = "CheckPoints"
    new_value = "0,0"
    if is_exist_nested_xml_node(file_path, parent_tag, target_name, child_tag):
        # 要检查 CheckPoints 节点的值是否等于 "0,0"，你可以使用以下方式：方案1：精确路径
        xpath_expr = ".//CalibrationStep[@Name='TubeAlignmentPhantomPositionWithSteel']//CheckPoints"
        # 方案2：通用路径（如果你想要查找所有的 CheckPoints 节点）
        # xpath_expr = "//CheckPoints"
        # 方案3：更具体的路径（基于父结构）
        # xpath_expr = ".//CalibrationStep[@Name='TubeAlignmentPhantomPositionWithSteel']//ComponentPhantomRequirements//CheckPoints"
        if not check_xml_node_values_by_xpath(file_path, xpath_expr, new_value):
            # 2. 修改TubeMechanicalAlignment.xml文件，摆模节点偏心修改为0
            success = update_nested_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            log.warning(f"Nodes' values already matches expected value: {target_name} {child_tag}.")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")

    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentPhantomPositionWithSteel"
    child_tag = "YMovementRange"
    attribute_name = "Low"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentPhantomPositionWithSteel"
    child_tag = "YMovementRange"
    attribute_name = "High"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentPhantomPositionWithSteel"
    child_tag = "YMovementRange"
    attribute_name = "BestValue"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    # 3. 修改TubeMechanicalAlignment.xml文件，校正协议Step X和Z Position改为0
    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentScanning"
    child_tag = "TubeXPhantomPosition"
    new_value = "0"
    attribute_name = "Type"
    if is_exist_nested_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            log.warning(f"Nodes' values already matches expected value: {target_name} {child_tag}.")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")

    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentScanning"
    child_tag = "TubeZPhantomPosition"
    new_value = "0"
    attribute_name = "Type"
    if is_exist_nested_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            log.warning(f"Nodes' values already matches expected value: {target_name} {child_tag}.")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")

    # 4. 修改TubeMechanicalAlignment.xml文件，
    # 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentScanning"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    attribute_name = "Type"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
        # 2. 修改Filament.xml文件，
        # 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value, attribute_name)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 5. 修改校正配置文件阈值（阈值可以根据校正结果调整，建议直接改大点儿）
    parent_tag = "CalibrationStep"
    target_name = "TubeAlignmentScanning"
    child_tag = "ToleranceTubeX"
    new_value = "-110,110"
    attribute_name = "Type"
    if is_exist_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value, attribute_name)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            log.warning(f"Nodes' values already matches expected value: {target_name} {child_tag}.")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")


def air_calibration(file_path):
    parent_tag = "CalibrationStep"
    file_names = [
        "ForeignCheckStep.xml",
        "BadChannelStep.xml",
        "RDBadChannelStep.xml",
        "AirStep.xml",
        "AirStep_FastKvSwitch.xml"
    ]
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    attribute_name = "AttachedFile"
    number = 1
    for target_name in file_names:
        if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag, attribute_name):
            # 1. 先备份校正配置文件
            if number == 1:
                bak_file(file_path)
                number = 0
            # 2. 校正协议Step增加以下节点
            # <RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
            success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value, attribute_name)
            if success:
                log.info(f"XML file add node: {target_name} {child_tag}.")
            else:
                log.error(f"XML file add failed, {target_name} {child_tag}.")
        else:
            log.warning(f"XML file already has node: {target_name} {child_tag}.")


def couch_moving_direction_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "RealTimeAirCalibration"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"

    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件路径下面的Filament.xml文件
        bak_file(file_path)
        # 2. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 2. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    if product_type in ["U66A", "U66B", "U86"]:
        target_name = "CouchMovingDirectionWorkflow"
    # elif product_type in ["U66B"]:
    #     target_name = "CouchMovingDirectionWorkflowForLowCapCouch"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def gantry_vertical_tilt_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "RealTimeAirCalibration"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"

    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件路径下面的Filament.xml文件
        bak_file(file_path)
        # 2. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 2. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    target_name = "GantryVerticalTiltWorkflow"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def spectral_nonlinearity_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "NonlinearityPhantomPositionWithSmallWater"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 2. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityPhantomPositionWithSmallWater"
    child_tag = "YMovementRange"
    attribute_name = "Low"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityPhantomPositionWithSmallWater"
    child_tag = "YMovementRange"
    attribute_name = "High"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    # 3. 小水模扫描协议Step增加以下两个节点，同时修改阈值
    # <RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    # <IsNeedRawdata>True</IsNeedRawdata>
    parent_tag = "CalibrationStep"
    target_name = "NonlinearityThinnerImageWorkflow"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityThinnerImageWorkflow"
    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")
    
    parent_tag = "CalibrationStep"
    target_name = "NonlinearityThinnerImageWorkflow"
    child_tag = "WaitingRawAddedMs"
    child_value = "900000"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityThinnerImageWorkflow"
    child_tag = "TableTolerance"
    new_value = "-9999999,9999999"
    if is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        if not check_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value):
            success = update_xml_node_value(file_path, parent_tag, target_name, child_tag, new_value)
            if success:
                log.info(
                    f"Update successful, {parent_tag}, {target_name}, {child_tag}, {new_value}")
            else:
                log.error(
                    f"Update failed, {parent_tag}, {target_name}, {child_tag}, {new_value}")
        else:
            log.warning(
                f"Nodes' values already matches expected value: {target_name}, {child_tag}, {new_value}.")
    else:
        log.error(
            f"Node not found, {parent_tag}, {target_name}, {child_tag}, {new_value}")

    # 4. 修改Nonlinearity.xml文件，大水模摆模节点偏心修改为0，
    # 同时增加节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    parent_tag = "CalibrationStep"
    target_name = "NonlinearityPhantomPositionWithLargeWater"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityPhantomPositionWithLargeWater"
    child_tag = "YMovementRange"
    attribute_name = "Low"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityPhantomPositionWithLargeWater"
    child_tag = "YMovementRange"
    attribute_name = "High"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    # 5. Name="NonlinearityOffsetPhantomPositionWithSmallPhantom" Type="PlacePhantomScanning"
    #      Name="NonlinearityOffsetWorkflow" Type="ScanningStep"
    # 以上两个Step增加节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    # <IsNeedRawdata>True</IsNeedRawdata>
    parent_tag = "CalibrationStep"
    target_name = "NonlinearityOffsetPhantomPositionWithSmallPhantom"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityOffsetPhantomPositionWithSmallPhantom"
    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")
        
    parent_tag = "CalibrationStep"
    target_name = "NonlinearityOffsetPhantomPositionWithSmallPhantom"
    child_tag = "WaitingRawAddedMs"
    child_value = "900000"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityOffsetWorkflow"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "NonlinearityOffsetWorkflow"
    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")
    
    parent_tag = "CalibrationStep"
    target_name = "NonlinearityOffsetWorkflow"
    child_tag = "WaitingRawAddedMs"
    child_value = "900000"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def detector_position_calibration(file_path):
    parent_tag = "CalibrationStep"
    target_name = "ChannelPositionPhantomPositionWithPin"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 3. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 2. 修改ChannelPosition.xml文件，X和Z改成可配置执行
    parent_tag = "ParameterList"
    child_tag = "CalibrationType"
    attribute_name = "IsVisible"
    new_value = "True"
    xpath_expr = f".//ParameterList//CalibrationType"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {parent_tag}, {child_tag}, {attribute_name}, {new_value}.")

    # 4. 修改ChannelPosition.xml文件，
    # 校正协议Step增加以下两个节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    # <IsNeedRawdata>True</IsNeedRawdata>
    parent_tag = "CalibrationStep"
    target_name = "DetectorPositionXScanning"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    target_name = "DetectorPositionXScanning"
    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")
    
    parent_tag = "CalibrationStep"
    target_name = "DetectorPositionXScanning"
    child_tag = "WaitingRawAddedMs"
    child_value = "900000"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    # 5. 修改ChannelPosition.xml文件，Steel摆模节点偏心改成0，
    # 同时增加节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
    parent_tag = "CalibrationStep"
    target_name = "ChannelPositionPhantomPositionWithSteel"
    child_tag = "YMovementRange"
    attribute_name = "Low"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    parent_tag = "CalibrationStep"
    target_name = "ChannelPositionPhantomPositionWithSteel"
    child_tag = "YMovementRange"
    attribute_name = "High"
    new_value = "0"
    xpath_expr = f".//CalibrationStep[@Name='{target_name}']//YMovementRange"
    if not check_xml_node_attribute_by_xpath(file_path, xpath_expr, attribute_name, new_value):
        if update_xml_attribute_value_by_xpath(file_path, xpath_expr, attribute_name, new_value):
            log.info(
                f"Update successful, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
        else:
            log.error(
                f"Update failed, {parent_tag}, {target_name}, {child_tag}, {attribute_name}, {new_value}")
    else:
        log.warning(
            f"Nodes' values already matches expected value: {target_name}, {child_tag}, {attribute_name}, {new_value}.")

    parent_tag = "CalibrationStep"
    target_name = "ChannelPositionPhantomPositionWithSteel"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def collimator_test_calibration(file_path):
    parent_tag = "CalibrationStep"
    if product_type == "U86":
        target_name = "CollimatorTestWithSliceShaderMethod"
    elif product_type in ["U66A", "U66B"]:
        target_name = "CollimatorTestWorkflow"
    # elif product_type == "U66B":
    #     target_name = "CollimatorTestWithSliceShaderMethodFroBlade1.0"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 3. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    parent_tag = "CalibrationStep"
    child_tag = "WaitingRawAddedMs"
    child_value = "900000"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def collimator_z_calibration(file_path):
    parent_tag = "CalibrationStep"
    if product_type == "U86":
        target_name = "CollimatorTestWithSliceShaderMethod"
    elif product_type in ["U66A", "U66B"]:
        target_name = "CollimatorZWorkflowForWiderBlade"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 3. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


def pre_calibration_of_cllomator_calibration(file_path):
    parent_tag = "CalibrationStep"
    if product_type == "U86":
        target_name = "CollimatorTestWithSliceShaderMethod"
    elif product_type in ["U66A", "U66B"]:
        target_name = "PreCalibrationOfCollimatorWorkflowForWiderBlade"
    # elif product_type == "U66B":
    #     target_name = "CollimatorTestWithSliceShaderMethodFroBlade1.0"
    child_tag = "RawdataDescriptionPattern"
    child_value = "Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        # 1. 先备份校正配置文件
        bak_file(file_path)
        # 3. 校正协议Step增加以下节点<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")

    child_tag = "IsNeedRawdata"
    child_value = "True"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error(f"XML file add failed: {target_name} {child_tag}.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")
        
    parent_tag = "CalibrationStep"
    child_tag = "WaitingRawAddedMs"
    child_value = "900000"
    if not is_exist_xml_node(file_path, parent_tag, target_name, child_tag):
        success = add_xml_node(file_path, parent_tag, target_name, child_tag, child_value)
        if success:
            log.info(f"XML file add node: {target_name} {child_tag}.")
        else:
            log.error("XML file add failed.")
    else:
        log.warning(f"XML file already has node: {target_name} {child_tag}.")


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
            
        tag_name = "boun"
        target_value = "0.2"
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


def only_big_phantom_config(file_path):
    pass


def opensim_calibration_config():
    calibration_config_path = r"D:\UIH\appdata\CT\Service\Calibration"
    filament_calibration_path = calibration_config_path + r"\Filament\Filament.xml"
    gear_ratio_calibration_path = calibration_config_path + r"\GearRatio\GearRatio.xml"
    cross_talk_calibration_path = calibration_config_path + r"\Crosstalk\Crosstalk.xml"
    focal_spot_calibration_path = calibration_config_path + r"\FocalSpot\FocalSpot.xml"
    rotor_balance_calibration_path = calibration_config_path + r"\RotorBalance\RotorBalance.xml"
    reference_detector_temperature_gain_calibration_path = calibration_config_path + r"\RDTemperatureGain\RDTemperatureGain.xml"
    mark_bad_channel_calibration_path = calibration_config_path + r"\Air\BadChannel.xml"
    angulation_calibration_path = calibration_config_path + r"\Angulation\Angulation.xml"
    hounsfield_calibration_path = calibration_config_path + r"\Hounsfield\Hounsfield.xml"
    beam_heardening_calibration_path = calibration_config_path + r"\BeamHardening\BeamHardening.xml"
    dynamic_rotor_balance_calibration_path = calibration_config_path + r"\DynamicRotorBalance\DynamicRotorBalance.xml"
    tube_mechanical_alignment_calibration_path = calibration_config_path + r"\TubeMechanicalAlignment\TubeMechanicalAlignment.xml"
    air_calibration_path = calibration_config_path + r"\Air\Air.xml"
    couch_moving_direction_calibration_path = calibration_config_path + r"\CouchTilt\CouchTilt.xml"
    gantry_vertical_tilt_calibration_path = calibration_config_path + r"\GantryVerticalTilt\GantryVerticalTilt.xml"
    spectral_nonlinearity_calibration_path = calibration_config_path + r"\Nonlinearity\Nonlinearity.xml"
    detector_position_calibration_path = calibration_config_path + r"\ChannelPosition\ChannelPosition.xml"
    collimator_test_calibration_path = calibration_config_path + r"\CollimatorZ\CollimatorTest.xml"
    collimator_z_calibration_path = calibration_config_path + r"\CollimatorZ\CollimatorZ.xml"
    pre_calibration_of_cllomator_calibration_path = calibration_config_path + r"\CollimatorZ\PreCalibrationOfCollimator.xml"
    phantom_config_path = calibration_config_path + r"\Phantom\ParameterfileForPhantom.xml"
    only_big_phantom_config_path = calibration_config_path + r"\CalibrationParameter_PhantomCommonInfo.xml"

    # filament_optimization_calibration(filament_calibration_path)
    # gear_ratio_calibration(gear_ratio_calibration_path)
    cross_talk_calibration(cross_talk_calibration_path)
    # focal_spot_calibration(focal_spot_calibration_path)
    # rotor_balance_calibration(rotor_balance_calibration_path)
    reference_detector_temperature_gain_calibration(reference_detector_temperature_gain_calibration_path)
    mark_bad_channel_calibration(mark_bad_channel_calibration_path)
    # angulation_calibration(angulation_calibration_path)
    hounsfield_calibration(hounsfield_calibration_path)
    beam_heardening_calibration(beam_heardening_calibration_path)
    dynamic_rotor_balance_calibration(dynamic_rotor_balance_calibration_path)
    tube_mechanical_alignment_calibration(tube_mechanical_alignment_calibration_path)
    air_calibration(air_calibration_path)
    couch_moving_direction_calibration(couch_moving_direction_calibration_path)
    gantry_vertical_tilt_calibration(gantry_vertical_tilt_calibration_path)
    spectral_nonlinearity_calibration(spectral_nonlinearity_calibration_path)
    detector_position_calibration(detector_position_calibration_path)
    collimator_test_calibration(collimator_test_calibration_path)
    # collimator_z_calibration(collimator_z_calibration_path)
    pre_calibration_of_cllomator_calibration(pre_calibration_of_cllomator_calibration_path)
    phantom_config(phantom_config_path)
    only_big_phantom_config(only_big_phantom_config_path)


def opensim_calibration_workflow_config(machine_name):
    log.info(f"product_type: {product_type}")
    config_switch_calibration = config["switch_calibration"]
    log.info(f"config_switch_calibration: {config_switch_calibration}.")
    config_machine_enble = config["machine_name"][machine_name]
    log.info(f"config_machine_enble: {config_machine_enble}.")

    if config_switch_calibration:   # 校正功能的开关
        if config_machine_enble:    # 机器上的开关
            log.info("OpenSim calibration config.")
            if product_type in ["U66A", "U66B"]:
                opensim_calibration_config()
            elif product_type == "U86":
                opensim_calibration_config_for_U86()
            elif product_type == "UHD":
                opensim_calibration_config_for_UHD()
            else:
                log.error("product_type error.")
                raise ValueError("product_type error.")
    else:
        log.warning(f"config_switch_calibration: {config_switch_calibration}")


if __name__ == "__main__":
    machine_name = "OpenSim06"
    product_type = "UHD"
    opensim_calibration_workflow_config(machine_name)
