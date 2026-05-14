Recon PC 的OS为Linux 系统.
IP: 192.168.0.201
登录账户: root
密码: 123456


远程copy文件工具: E:\AUTO-CI\AutoClient\Tools\pscp.exe
远程执行命令工具: E:\AUTO-CI\AutoClient\Tools\plink.exe


实现copy功能:
举例:
src = \\testdataserver\CTVersion\OpenSim\Common\LocalFile
dst = /home/uih/UIH
注意: dst 不存在要创建目录; 保持文件层级结构; 同名文件要覆盖拷贝; 要做好异常处理. 既要支持拷贝目录, 也要支持拷贝文件.
需要实现copy的目录:
src1 = \\testdataserver\CTVersion\OpenSim\Common\LocalFile
dst1 = /home/uih/UIH
src2 = \\testdataserver\CTVersion\OpenSim\Common\Simulator
dst2 = /home/uih/UIH/bin/Simulator
src3 = \\testdataserver\CTVersion\OpenSim\{product_type}\appdata/CT/Recon/ReconMonitor/ReconMonitorConfig.xml
dst3 = /home/uih/UIH/appdata/CT/Recon/ReconMonitor/ReconMonitorConfig.xml
src4 = \\testdataserver\CTVersion\OpenSim\{product_type}\appdata\CT\Recon\RDM\RDMConfig.ini
dst4 = /home/uih/UIH/appdata/CT/Recon/RDM/RDMConfig.ini
src5 = \\testdataserver\CTVersion\OpenSim\{product_type}\LocalFile\DetAngle
dst5 = /home/uih/UIH/LocalFile/DetAngle
src6 = \\testdataserver\CTVersion\OpenSim\{product_type}\CI_RDM
dst6 = /home/uih/CI_RDM/GenData
src7 = \\testdataserver\CTVersion\OpenSim\Common\UnityRDMGenData
dst7 = /home/uih/UIH/bin
参考多线程拷贝; from Tools.copyCalibrationTable import set_air_calibration_to_rdm_pc_of_linux_concurrent 


预留两个方法;
拷贝之前: 关闭Recon SW. pkill -9 Mcsf; sleep 2s
拷贝之后: 启动Recon SW. cd home/uih/UIH/bin; ./startup_reconpc1.sh


检查192.168.0.201 是否为linux系统, 通过ping 的方式, 根据返回的结果判断. 可以使用方法:from Tools.copyCalibrationTable import check_OS_type


工作流: 检查192.168.0.201 是否为linux系统, 关闭Recon SW, 拷贝文件, 启动Recon SW.


测试: 实现对OpenSimConfigForUHD.py 的测试.

log 文件: log = logging.getLogger("UIH.OpenSimLog")


