import os
from datetime import datetime
from utils.constants import LOG_DIR, LOG_MAX_SIZE, LOG_FILE_PREFIX

class Logger:
    def __init__(self):
        # 创建日志目录
        if not os.path.exists(LOG_DIR):
            os.makedirs(LOG_DIR)
        self.current_log_file = self._get_latest_log_file()
    
    def _get_latest_log_file(self):
        """获取最新的日志文件路径"""
        log_files = [f for f in os.listdir(LOG_DIR) if f.startswith(LOG_FILE_PREFIX) and f.endswith(".txt")]
        if not log_files:
            return f"{LOG_DIR}/{LOG_FILE_PREFIX}1.txt"
        
        # 按数字排序找到最新的
        log_files.sort(key=lambda x: int(x.replace(LOG_FILE_PREFIX, "").replace(".txt", "")))
        latest_file = f"{LOG_DIR}/{log_files[-1]}"
        
        # 检查文件大小
        if os.path.getsize(latest_file) >= LOG_MAX_SIZE:
            new_num = int(log_files[-1].replace(LOG_FILE_PREFIX, "").replace(".txt", "")) + 1
            return f"{LOG_DIR}/{LOG_FILE_PREFIX}{new_num}.txt"
        return latest_file
    
    def write_log(self, username, operation, detail=""):
        """写入日志"""
        try:
            # 检查是否需要切换日志文件
            if os.path.exists(self.current_log_file) and os.path.getsize(self.current_log_file) >= LOG_MAX_SIZE:
                self.current_log_file = self._get_latest_log_file()
            
            # 日志内容
            log_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_content = f"[{log_time}] 用户：{username} | 操作：{operation} | 详情：{detail}\n"
            
            # 写入文件
            with open(self.current_log_file, "a", encoding="utf-8") as f:
                f.write(log_content)
        except:
            # 日志写入失败不影响主程序运行
            pass