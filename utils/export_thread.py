from PySide6.QtCore import QThread, Signal
from core.data_service import DataService
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ExportThread(QThread):
    """Asynchronous export thread for CSV files"""
    
    # Signals
    progress_updated = Signal(int)
    export_finished = Signal(bool, str)  # success, message
    
    def __init__(self, file_path: str, filters: dict = None):
        super().__init__()
        self.file_path = file_path
        self.filters = filters or {}
        self.is_running = True
        
    def run(self):
        """Run the export process"""
        try:
            logger.info(f"开始导出数据到CSV文件: {self.file_path}")
            
            # Update progress
            self.progress_updated.emit(10)
            
            # Create data service instance
            data_service = DataService()
            
            # Update progress
            self.progress_updated.emit(30)
            
            # Export data
            success = data_service.export_to_csv(self.file_path, **self.filters)
            
            # Update progress
            self.progress_updated.emit(100)
            
            if success:
                message = f"成功导出数据到CSV文件: {self.file_path}"
                logger.info(message)
                self.export_finished.emit(True, message)
            else:
                message = "没有数据可以导出"
                logger.warning(message)
                self.export_finished.emit(False, message)
                
        except Exception as e:
            message = f"导出CSV文件失败: {str(e)}"
            logger.error(message)
            self.export_finished.emit(False, message)
            
    def stop(self):
        """Stop the export process"""
        self.is_running = False
