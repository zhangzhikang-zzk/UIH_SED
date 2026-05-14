Common.py                   业务相关: 获取产品信息, 部分 xml 文件的增删改查操作(后续将迁移至 XMLManager.py)
FileManager.py              文件操作, 如copy, 备份,
XMLManager.py               xml文件操作, 如增删改查

CSimulatorConfig.py         业务相关: OpenSim平台来自RDM\Recon的特殊处理, 设计文档： https://uih.feishu.cn/docx/RZ3Wd8xPVo9MYdx4BKscNj91nce
CSimulatorConfigForTT.py    业务相关: OpenSim平台来自RDM\Recon的特殊处理, 设计文档： https://uih.feishu.cn/docx/RZ3Wd8xPVo9MYdx4BKscNj91nce
field_types.yaml            业务相关: OpenSim平台来自RDM\Recon的特殊处理, 配合CSimulatorConfig.py 使用
platform_config.yaml        业务相关: OpenSim平台来自RDM\Recon的特殊处理, 配合CSimulatorConfig.py 使用
PlatformConfigManager.py    业务相关: OpenSim平台来自RDM\Recon的特殊处理, 配合CSimulatorConfig.py 使用

setCurrentMachineName.py    业务相关: 为了VVAutoTest执行自动化, 识别是云平台

OpenSimCalibrationWorkFlowConfig.py 业务相关: 校正工作流的配置项
OpenSimConfig.py            业务相关: OpenSim所有的配置项