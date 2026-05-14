# Lynx OpenSim 执行校正配置修改说明

## 注意事项
1. OpenSim 执行校正前请先备份Acq和Recon校正表，校正执行完后需要恢复
2. 确保OpenSim 校正配置正确；配置路径：`D:\UIH\LocalFile\config.xml`（单机系统在ConsolePC，分机系统在ReconPC 201）
3. 校正配置文件修改不需要重启软件，重新进校正矩阵界面修改即生效

## 校正配置文件路径
- 校正配置文件路径：`D:\UIH\appdata\CT\Service\Calibration`

---

## 一、前期配置修改

### 1.1 config.xml 修改
**文件路径**: `D:\UIH\LocalFile\config.xml`（ReconPC 201上）

| 配置项                | 修改前 | 修改后 | 说明     |
| --------------------- | ------ | ------ | -------- |
| `<level>`             | 2      | 0      | 正投方式 |
| `<compression_ratio>` | 5      | 1      | 压缩比   |

**修改后内容**:
```xml
<configuration>
    <projection>
        <level>0</level>
        <compression_ratio>1</compression_ratio>
        <is_debug>1</is_debug>
    </projection>
</configuration>
```

### 1.2 ParameterfileForPhantom.xml 修改（摆模节点配置）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\Phantom\ParameterfileForPhantom.xml`

| 配置项              | 修改前 | 修改后    | 说明             |
| ------------------- | ------ | --------- | ---------------- |
| `<boun>`            | 0.05   | 0.2       | 边界容差         |
| `<UniformZ>`        | 1500   | 999999999 | 均匀性Z方向阈值  |
| `<AreaWaterbubble>` | 30     | 999999999 | 水模气泡面积阈值 |

> **注意**: 这些值尽可能大，直接改成9个9

---

## 二、各校正项详细操作

### 2.1 Air Calibration（空气校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\Air\Air.xml`

**修改内容**:
1. 先备份 Air.xml 文件
2. 在所有 `<CalibrationStep>` 节点中增加以下节点：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

**需要添加的Step位置**:
- `BadChannelForDetectorA`
- `RDBadChannelForDetectorA`
- `BadChannelForDetectorB`
- `RDBadChannelForDetectorB`
- `AirCalibration`

---

### 2.2 BadChannel（坏通道标记）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\Air\BadChannel.xml`

**修改内容**:
1. 先备份 BadChannel.xml 文件
2. 在所有 `<CalibrationStep>` 节点中增加以下节点：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

**需要添加的Step位置**:
- `BadChannelForDetectorA`
- `BadChannelForDetectorB`
- `RDBadChannelForDetectorA`
- `RDBadChannelForDetectorB`

---

**重要执行说明**:

**1. BadChannel 和 RDBadChannel 需要分开执行**:
- **执行 BadChannel 校正时**:
  - 需要注释配置文件中的以下两个 CalibrationStep：
    - `RDBadChannelForDetectorA`
    - `RDBadChannelForDetectorB`
  
- **执行 RDBadChannel 校正时**:
  - 需要注释配置文件中的以下两个 CalibrationStep：
    - `BadChannelForDetectorA`
    - `BadChannelForDetectorB`

**注释方法**: 使用 XML 注释语法将整个 `<CalibrationStep>` 节点包裹：
```xml
<!--
<CalibrationStep>
  ...
</CalibrationStep>
-->
```

**2. DetectorA 和 DetectorB 需要分开执行**:
- 无论是执行 BadChannel 还是 RDBadChannel，DetectorA 和 DetectorB 都需要分开执行
- **操作方法**: 从校正矩阵界面的 **Config 界面**选择对应的探测器
- 每次执行只选择一个探测器（DetectorA 或 DetectorB）

---

### 2.3 CouchTilt（床倾斜校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\CouchTilt\CouchTilt.xml`

**修改内容**:
1. 先备份 CouchTilt.xml 文件
2. 在以下 CalibrationStep 节点中增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

**需要添加的Step位置**:
- `RealTimeAirCalibration`
- `CouchMovingDirectionWorkflow`

> **注意**: 不能注释掉摆模节点

---

### 2.4 CrossTalk（串扰校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\Crosstalk\Crosstalk.xml`

**修改内容**:
1. 先备份 Crosstalk.xml 文件
2. **摆模节点修改** (`CrosstalkPhantomPositionWithSmallWater`):
   - 修改 `<YMovementRange Low="-220" High="-220">` 为 `<YMovementRange Low="0" High="0">`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

3. **校正协议Step修改** (`CrosstalkWorkflowForTubeA` 和 `CrosstalkWorkflowForTubeB`):
   - 修改 `<TableTolerance>-0.2,0.2</TableTolerance>` 为 `<TableTolerance>-50,50</TableTolerance>`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

> **注意**: TubeA 和 TubeB 两个步骤都需要修改

---

### 2.5 DetectorZSpacing（探测器Z方向间距校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\DetectorZSpacing\DetectorZSpacing.xml`

**修改内容**:
1. 先备份 DetectorZSpacing.xml 文件
2. **摆模节点修改** (`DetectorZSpacingPhantomPositionWithSteel`):
   - 修改 `<YMovementRange Low="-260" High="-260" BestValueKind="Middle"/>` 为 `<YMovementRange Low="0" High="0" BestValueKind="Middle"/>`
   - 在 `<CalibrationTypeNum>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

3. **校正协议Step修改** (`DetectorZSpacingWorkflow`):
   - 在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

---

### 2.6 HighFreqCrossScatter（高频散射校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\HighFreqCrossScatter\`

#### 2.6.1 HighFreqCrossScatter.xml 修改
1. 先备份文件
2. **摆模节点修改** (`CrossScatterPhantomPositionWithLargeWater`):
   - 修改 `<YMovementRange Low="-130" High="0">` 为 `<YMovementRange Low="0" High="0">`
   - 注释掉 `<CheckPoints>-130,-90,-50,0</CheckPoints>` 改为：
```xml
<!-- <CheckPoints>-130,-90,-50,0</CheckPoints> -->
```
   - 在 `<CalibrationTypeNum>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

3. **校正协议Step修改** (所有 `HighFreqCrossScatterScanning` 类型的步骤):
   - `CrossScatterScanningForSystemA` (TubeA, Blade4.0)
   - `CrossScatterScanningForSystemA_BladeVersion4.1` (TubeA, Blade4.1)
   - `CrossScatterScanningForSystemB` (TubeB, Blade4.0)
   - `CrossScatterScanningForSystemB_BladeVersion4.1` (TubeB, Blade4.1)
   
   修改 `<PhantomOffCenter>-50,-90,-130</PhantomOffCenter>` 为：
```xml
<PhantomOffCenter>0,0,0</PhantomOffCenter>
```
   
   在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

> **注意**: 所有4个校正协议步骤（TubeA/TubeB 各2个版本）都需要修改

#### 2.6.2 HighFreqCrossScatterProtocol.xml 修改
- 在 `<Protocol>` 节点中增加 `ScanTarget="LargeWater"` 属性

**修改后**:
```xml
<Protocol ScanType="ScanType_RotNon_XrayOn_CouchStatic" RawDataType="Bit24Raw" SamplesPerSecond="1200" ScanTarget="LargeWater" FocalSpotSize="Large" FocalSpotPosition="XDFS" ScanTime="1" RevolutionTime="0" AcqMode="BaseOnTime">
```

---

### 2.7 Nonlinearity（非线性校正）——涉及大小水模摆模
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\Nonlinearity\Nonlinearity.xml`

**修改内容**:
1. 先备份 Nonlinearity.xml 文件
2. **小水模摆模节点修改** (所有 `NonlinearityPhantomPositionWithSmallWater`):
   - 修改 `<YMovementRange Low="-152" High="-45">` 为 `<YMovementRange Low="0" High="0">`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

3. **大水模摆模节点修改** (`NonlinearityPhantomPositionWithLargeWater`):
   - 修改 `<YMovementRange Low="-80" High="-45">` 为 `<YMovementRange Low="0" High="0">`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

4. **校正协议Step修改** (`NonlinearityWorkflowForASystem`, `NonlinearityWorkflowForBSystem` 等):
   - 修改 `<TableTolerance>-0.2,0.2</TableTolerance>` 为 `<TableTolerance>-99999,99999</TableTolerance>`
   - 修改 `<ParallelPipelineResourceList>8</ParallelPipelineResourceList>` 为 `<ParallelPipelineResourceList>4</ParallelPipelineResourceList>`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

---

### 2.8 OffFocal（离焦校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\OffFocal\OffFocal.xml`

**修改内容**:
1. 先备份 OffFocal.xml 文件
2. **摆模节点修改** (`OffFocalPhantomPositionWithSmallWater`):
   - 摆模偏心已默认为0，无需修改
   - 在 `<CalibrationTypeNum>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

3. **校正协议Step修改** (所有 `OffFocalScanning` 类型的步骤):
   - `OffFocalWorkflowForASystem` (TubeA, Blade4.0)
   - `OffFocalWorkflowForASystem_BladeVersion4.1` (TubeA, Blade4.1)
   
   在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

> **注意**: TubeB 相关步骤（`OffFocalWorkflowForBSystem` 和 `OffFocalWorkflowForBSystem_BladeVersion4.1`）通过 Base 继承，无需单独修改

---

### 2.9 TubeMechanicalAlignment（球管机械校正）——涉及钢珠模摆模
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\TubeMechanicalAlignment\TubeMechanicalAlignment.xml`

**修改内容**:
1. 先备份文件
2. **摆模节点修改** (`TubeAlignmentPhantomPositionWithSteel`):
   - 修改 `<YMovementRange Low="-190" High="-80" BestValueKind="Specified" BestValue="-190"/>` 为 `<YMovementRange Low="0" High="0" BestValueKind="Specified" BestValue="0"/>`
   - 修改 `<CheckPoints>-190,-130,-80</CheckPoints>` 为 `<CheckPoints>0,0,0</CheckPoints>`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

3. **校正协议Step修改** (`TubeMechanicalAlignmentScanningForTubeA`):
   - 修改 `<ToleranceTubeX>-0.13,0.13</ToleranceTubeX>` 为 `<ToleranceTubeX>-300,300</ToleranceTubeX>`
   - 修改 `<ToleranceTubeZ>-0.1,0.1</ToleranceTubeZ>` 为 `<ToleranceTubeZ>-300,300</ToleranceTubeZ>`
   - 修改 `<TubeXPhantomPosition>-80</TubeXPhantomPosition>` 为 `<TubeXPhantomPosition>0</TubeXPhantomPosition>`
   - 修改 `<TubeZPhantomPosition>-190</TubeZPhantomPosition>` 为 `<TubeZPhantomPosition>0</TubeZPhantomPosition>`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

4. **校正协议Step修改** (`TubeMechanicalAlignmentScanningForTubeB`):
   - 修改 `<TubeZPhantomPosition>-130</TubeZPhantomPosition>` 为 `<TubeZPhantomPosition>0</TubeZPhantomPosition>`

---

### 2.10 TubeAngle（球管角度校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\TubeAngle\TubeAngle.xml`

**修改内容**:
1. 先备份文件
2. **摆模节点修改** (`TubeAnglePhantomPositionWithSteel`):
   - 修改 `<YMovementRange Low="-80" High="-80">` 为 `<YMovementRange Low="0" High="0">`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

3. **校正协议Step修改** (`TubeAngleWorkflow`):
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

---

### 2.11 Rotor Balance Calibration（转子平衡校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\RotorBalance\RotorBalance.xml`

**配置说明**:
- ✅ **无需修改配置**
- 此校正项执行前无需修改任何配置文件
- 直接从校正矩阵界面执行即可

---

### 2.12 Rotor Speed Accuracy Calibration（转子速度精度校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\RotorSpeedAccuracy\RotorSpeedAccuracy.xml`

**配置说明**:
- ✅ **无需修改配置**
- 此校正项执行前无需修改任何配置文件
- 直接从校正矩阵界面执行即可

---

### 2.13 Filament Optimization Calibration（灯丝优化校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\Filament\Filament.xml`

**配置说明**:
- ✅ **无需修改配置**
- 此校正项执行前无需修改任何配置文件
- 直接从校正矩阵界面执行即可

---

### 2.14 RDTemperatureGain（读出温度增益校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\RDTemperatureGain\RDTemperatureGain.xml`

**修改内容**:
1. 先备份 RDTemperatureGain.xml 文件
2. 在以下 `<CalibrationStep>` 节点中增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

**需要添加的Step位置**:
- `RDTemperatureGainStepForTubeA`
- `RDTemperatureGainStepForTubeB`

> **注意**: 两个 CalibrationStep 都需要添加此节点

---

### 2.15 CollimatorZ（准直器Z方向校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\CollimatorZ\CollimatorTest.xml`

**修改内容**:
1. 先备份 CollimatorTest.xml 文件
2. 在以下 `<CalibrationStep>` 节点中增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

**需要添加的Step位置**:
- `CollimatorTestWithSliceShaderMethodForTubeA`

> **注意**: 只在 TubeA 的步骤中添加，TubeB 相关步骤通过 Base 继承

---

### 2.16 DynamicRotorBalance（动态转子平衡校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\DynamicRotorBalance\DynamicRotorBalance.xml`

**修改内容**:
1. 先备份 DynamicRotorBalance.xml 文件
2. 在以下 `<CalibrationStep>` 节点中增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

**需要添加的Step位置**:
- `DynamicBalanceWorkflow`

---

### 2.17 FocalSpot（焦点校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\FocalSpot\FocalSpot.xml`

**修改内容**:
1. 先备份 FocalSpot.xml 文件
2. **注释摆模节点**: 将 `FocalSpotPhantomWithSteel` 整个节点注释掉
   - 使用 XML 注释语法：`<!-- ... -->`

3. **修改可见性**: 
   - 找到 `<FocalSpotPosition Value="FocalSpotPosition" IsVisible="false">`
   - 修改为 `<FocalSpotPosition Value="FocalSpotPosition" IsVisible="true">`

4. **修改阈值** (`FSBiasToleranceDictionary`):
   - 所有 KV 值的阈值统一修改为 `-10,10`
   - 包括 FSXBiasTolerance 和 FSZBiasTolerance 两种类型

5. **校正协议Step修改** (`FocalSpotCalibrationForTubeA`):
   - 在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
```

> **注意**: TubeB 步骤通过 Base 继承，无需单独修改

---

### 2.18 BeamHardening（束硬化校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\BeamHardening\BeamHardening.xml`

**修改内容**:
1. 先备份 BeamHardening.xml 文件
2. **摆模节点修改** (`BeamHardeningPhantomPositionWithSmall`):
   - 修改 `<YMovementRange Low="-220" High="-220">` 为 `<YMovementRange Low="0" High="0">`
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

3. **校正协议Step修改** (所有 `BeamHardenScanning` 类型的步骤):
   - `BeamHardenScanningForTubeA`
   - `BeamHardenScanningForTubeA_BladeVersion4.1`
   - `BeamHardenScanningForTubeB`
   - `BeamHardenScanningForTubeB_BladeVersion4.1`
   
   在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

> **注意**: TubeA 和 TubeB 以及两个 BladeVersion 的步骤都需要修改

---

### 2.19 Hounsfield（Hounsfield校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\Hounsfield\Hounsfield.xml`

**修改内容**:
1. 先备份 Hounsfield.xml 文件
2. **摆模节点修改** (`HounsfieldPhantomPositionWithSmall`):
   - 修改 `<YMovementRange Low="0" High="0">` (已经是0，无需修改)
   - 增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

3. **校正阈值修改**:
   - 修改 `<TableTolerance>8,9</TableTolerance>` 为 `<TableTolerance>1,90</TableTolerance>`

4. **校正协议Step修改** (所有 `HounsfieldScanning` 类型的步骤):
   - `HounsfieldScanningForTubeA`
   - `HounsfieldScanningForTubeA_BladeVersion4.1`
   - `HounsfieldScanningForTubeB`
   - `HounsfieldScanningForTubeB_BladeVersion4.1`
   
   在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

   并修改 `<TableTolerance>8,9</TableTolerance>` 为 `<TableTolerance>1,90</TableTolerance>`

> **注意**: TubeA 和 TubeB 以及两个 BladeVersion 的步骤都需要修改

---

### 2.20 SystemGeometry（系统几何校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\SystemGeometry\SystemGeometry.xml`

**修改内容**:
1. 先备份 SystemGeometry.xml 文件

2. **摆模节点修改（小水模）** (`SystemGeometryPhantomPositionWithSmallWater`):
   - 修改 `<YMovementRange Low="0" High="0" BestValueKind="Middle"/>` (已经是0，无需修改)
   - 在 `<CalibrationTypeNum>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

3. **SID校正协议Step修改** (`SIDCalibrationWorkflow`):
   - 修改 `<TargetRange Alias="SIDRange">8</TargetRange>` 为 `<TargetRange Alias="SIDRange">1500</TargetRange>`
   - 在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

4. **摆模节点修改（钢珠模）** (`SystemGeometryPhantomPositionWithCone`):
   - 修改 `<YMovementRange Low="0" High="0" BestValueKind="Middle"/>` (已经是0，无需修改)
   - 在 `<CalibrationTypeNum>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

5. **SDD校正协议Step修改** (`SDDCalibrationWorkflow`):
   - 修改 `<TargetRange Alias="SDDRange">10</TargetRange>` 为 `<TargetRange Alias="SDDRange">1200</TargetRange>`
   - 在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

> **注意**: SystemGeometry 包含 SID 和 SDD 两个子校正项，涉及小水模和钢珠模两种摆模

---

### 2.21 ChannelPosition（通道位置校正）
**文件路径**: `D:\UIH\appdata\CT\Service\Calibration\ChannelPosition\ChannelPosition.xml`

**修改内容**:
1. 先备份 ChannelPosition.xml 文件

2. **可见性修改**:
   - 修改 `<CalibrationType IsVisible="false">` 为 `<CalibrationType IsVisible="True">`

3. **摆模节点修改（针模）** (`ChannelPositionPhantomPositionWithPin`):
   - 修改 `<YMovementRange Low="-220" High="-220" BestValueKind="Middle"/>` (保持不变)
   - 在 `<CalibrationTypeNum>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

4. **DetectorPositionX 校正协议Step修改**:
   - `DetectorPositionXScanningDataPathA`
   - `DetectorPositionXScanningDataPathB`
   
   在 `<DependencyTables>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

5. **摆模节点修改（钢珠模）** (`ChannelPositionPhantomPositionWithSteel`):
   - 修改 `<YMovementRange Low="-260" High="-260" BestValueKind="Middle"/>` 为 `<YMovementRange Low="0" High="0" BestValueKind="Middle"/>`
   - 在 `<CalibrationTypeNum>` 后增加：
```xml
<RawdataDescriptionPattern>Service_{ScanTarget}_OffCenter0_DMSCenter_Tilt0</RawdataDescriptionPattern>
<IsNeedRawdata>True</IsNeedRawdata>
<WaitingRawAddedMs>900000</WaitingRawAddedMs>
```

> **注意**: 
> - ChannelPosition 包含 DetectorPositionX 和 DetectorPositionZ 两个子校正项
> - DetectorPositionX 使用针模（SP_GiantPIN），摆模偏心保持 -220
> - DetectorPositionZ 使用钢珠模（SP_STEELCONE_STEEL），摆模偏心改为 0
> - DetectorPositionZ 的校正协议 Step 通过 Base 继承，无需单独修改

---

## 三、修改配置汇总表

| 校正项                  | 摆模偏心改为0   | 增加RawdataDescriptionPattern | 增加IsNeedRawdata | 修改阈值            | 其他修改                          |
| ----------------------- | --------------- | ----------------------------- | ----------------- | ------------------- | --------------------------------- |
| Air                     | N/A             | ✅ 所有Step                    | ❌                 | ❌                   | -                                 |
| BadChannel              | N/A             | ✅ 所有Step                    | ❌                 | ❌                   | -                                 |
| CouchTilt               | ❌ 不能修改      | ✅                             | ❌                 | ❌                   | -                                 |
| CrossTalk               | ✅ 小水模        | ✅                             | ✅                 | ✅ ±50               | -                                 |
| DetectorZSpacing        | ✅ 钢珠模        | ✅                             | ❌                 | ❌                   | -                                 |
| HighFreqCrossScatter    | ✅ 大水模        | ✅                             | ✅                 | ❌                   | Protocol增加ScanTarget            |
| Nonlinearity            | ✅ 大小水模      | ✅                             | ✅                 | ✅ ±99999            | ParallelPipelineResourceList改为4 |
| OffFocal                | N/A（已为0）    | ✅                             | ✅                 | ❌                   | -                                 |
| TubeMechanicalAlignment | ✅ 钢珠模        | ✅                             | ✅                 | ✅ ±300              | PhantomPosition改为0              |
| TubeAngle               | ✅ 钢珠模        | ✅                             | ❌                 | ❌                   | -                                 |
| RotorBalance            | N/A             | ❌ 无需修改                    | ❌                 | ❌                   | 无需修改配置                      |
| RotorSpeedAccuracy      | N/A             | ❌ 无需修改                    | ❌                 | ❌                   | 无需修改配置                      |
| FilamentOptimization    | N/A             | ❌ 无需修改                    | ❌                 | ❌                   | 无需修改配置                      |
| RDTemperatureGain       | N/A             | ✅                             | ❌                 | ❌                   | -                                 |
| CollimatorZ             | N/A             | ✅                             | ✅                 | ❌                   | -                                 |
| DynamicRotorBalance     | N/A             | ✅                             | ✅                 | ❌                   | -                                 |
| FocalSpot               | N/A             | ✅                             | ❌                 | ✅ ±10               | 注释摆模节点/可见性改true         |
| BeamHardening           | ✅ 小水模        | ✅                             | ✅                 | ❌                   | -                                 |
| Hounsfield              | N/A（已为0）    | ✅                             | ✅                 | ✅ 1,90              | -                                 |
| SystemGeometry          | N/A（已为0）    | ✅                             | ✅                 | ✅ SID:1500/SDD:1200 | 涉及小水模和钢珠模                |
| ChannelPosition         | ✅ 钢珠模（仅Z） | ✅                             | ✅                 | ❌                   | 针模保持-220/可见性改true         |
---

## 四、执行校正流程
1. 按照上述说明修改各校正配置文件
2. 进入校正矩阵界面正常执行各校正项
3. 校正完成后**恢复**所有配置文件到原始状态

---

*文档生成时间: 2026年3月30日*
*数据来源: @Lynx校正配置修改项 文件夹*
