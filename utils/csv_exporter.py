from PySide6.QtCore import QThread, Signal
from core.data_service import DataService
import logging

logger = logging.getLogger(__name__)

class CSVExporter(QThread):
    """异步导出CSV文件的线程类"""
    # 信号定义
    progress_updated = Signal(int)  # 进度更新信号，参数为进度百分比
    export_finished = Signal(bool, str)  # 导出完成信号，参数为是否成功和文件路径
    export_failed = Signal(str)  # 导出失败信号，参数为错误信息
    
    def __init__(self, file_path, filters=None):
        super().__init__()
        self.file_path = file_path
        self.filters = filters or {}
        self.is_running = True
        
    def run(self):
        """线程执行函数"""
        try:
            logger.info(f"开始导出CSV文件: {self.file_path}")
            
            # 发送开始进度信号
            self.progress_updated.emit(0)
            
            # 创建数据服务实例
            with DataService() as data_service:
                # 获取符合条件的交易数据
                transactions, total = data_service.get_transactions(**self.filters)
                
                if not transactions:
                    self.export_finished.emit(False, self.file_path)
                    return
                
                # 模拟导出进度
                self.progress_updated.emit(20)
                
                # 导出到CSV
                success = data_service.export_to_csv(self.file_path, **self.filters)
                
                self.progress_updated.emit(100)
                
                if success:
                    logger.info(f"成功导出{len(transactions)}条记录到CSV文件: {self.file_path}")
                    self.export_finished.emit(True, self.file_path)
                else:
                    logger.warning("导出CSV文件失败: 没有数据可以导出")
                    self.export_finished.emit(False, self.file_path)
                    
        except Exception as e:
            logger.error(f"导出CSV文件失败: {str(e)}")
            self.export_failed.emit(str(e))
    
    def stop(self):
        """停止导出线程"""
        self.is_running = False
        self.wait()
