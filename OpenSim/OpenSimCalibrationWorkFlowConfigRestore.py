import logging
import CTCIPipelineCommon
from OpenSim.FileManager import *
from Util.Logger import Log

Log().initLogging()
log = logging.getLogger("UIH.default")


def opensim_calibration_config_restore():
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
    phantom_config_path = calibration_config_path + r"\Phantom\ParameterfileForPhantom.xml"
    only_big_phantom_config_path = calibration_config_path + r"\CalibrationParameter_PhantomCommonInfo.xml"

    # 定义所有配置文件路径列表
    config_files = [
        filament_calibration_path,
        gear_ratio_calibration_path,
        cross_talk_calibration_path,
        focal_spot_calibration_path,
        rotor_balance_calibration_path,
        reference_detector_temperature_gain_calibration_path,
        mark_bad_channel_calibration_path,
        angulation_calibration_path,
        hounsfield_calibration_path,
        beam_heardening_calibration_path,
        dynamic_rotor_balance_calibration_path,
        tube_mechanical_alignment_calibration_path,
        air_calibration_path,
        couch_moving_direction_calibration_path,
        gantry_vertical_tilt_calibration_path,
        spectral_nonlinearity_calibration_path,
        detector_position_calibration_path,
        collimator_test_calibration_path,
        phantom_config_path,
        only_big_phantom_config_path
    ]

    # 检查所有备份文件是否存在
    all_backup_exists = True
    missing_backups = []

    for config_file in config_files:
        backup_file = config_file + "_bak"
        if not is_exist_file(backup_file):
            all_backup_exists = False
            missing_backups.append(config_file)

    if all_backup_exists:
        # 删除所有源文件
        for config_file in config_files:
            if is_exist_file(config_file):
                delete_file(config_file)

        # 重命名备份文件为源文件名
        for config_file in config_files:
            backup_file = config_file + "_bak"
            rename_file(backup_file, config_file)

        log.info("All configuration files restored successfully.")
    else:
        log.error("The following backup files do not exist, restoring is not allowed:")
        for missing_backup in missing_backups:
            log.error(f"Missing backup: {missing_backup}_bak")


if __name__ == "__main__":
    # print(f"Copy completed with return code ")
    # machine_name = CTCIPipelineCommon.getLocalMachineName()
    # log.info(f"machine_name: {machine_name}")
    opensim_calibration_config_restore()
