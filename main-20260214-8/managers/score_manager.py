import json
import os
from datetime import datetime, date
import uuid
from utils.constants import SCORE_DIR, SCORE_ITEM_META_FILE, DEFAULT_SCORE_ITEMS
import tkinter as tk

class ScoreManager:
    def __init__(self, logger):
        self.logger = logger
        self.init_dirs()
        self.score_items = self.load_score_items()
    
    def init_dirs(self):
        """初始化积分目录"""
        if not os.path.exists(SCORE_DIR):
            os.makedirs(SCORE_DIR)
    
    def load_score_items(self):
        """加载积分项目栏配置"""
        try:
            if os.path.exists(SCORE_ITEM_META_FILE):
                with open(SCORE_ITEM_META_FILE, "r", encoding="utf-8") as f:
                    items = json.load(f)
                    # 确保最后一项是"其他"且至少12项
                    if len(items) < 12:
                        items += [""] * (12 - len(items))
                    items[-1] = "其他"  # 强制最后一项为其他
                    return items
            # 默认返回12项
            return DEFAULT_SCORE_ITEMS.copy()
        except Exception as e:
            self.logger.write_log("系统", "加载积分项目栏", f"失败：{str(e)}")
            return DEFAULT_SCORE_ITEMS.copy()
    
    def save_score_items(self, items):
        """保存积分项目栏配置"""
        try:
            # 数据校验：最后一项强制为"其他"，至少12项
            if len(items) < 12:
                items += [""] * (12 - len(items))
            items[-1] = "其他"
            
            with open(SCORE_ITEM_META_FILE, "w", encoding="utf-8") as f:
                json.dump(items, f, ensure_ascii=False, indent=4)
            
            self.score_items = items
            return True
        except Exception as e:
            self.logger.write_log("系统", "保存积分项目栏", f"失败：{str(e)}")
            return False
    
    def get_score_file_name(self, selected_date):
        """生成积分文件名：[日期]+[创建时间]+[总id].json"""
        # 日期格式：YYYYMMDD
        date_str = selected_date.strftime("%Y%m%d")
        # 创建时间戳：HHMMSS
        create_time = datetime.now().strftime("%H%M%S")
        # 唯一ID（简化为uuid前8位）
        unique_id = str(uuid.uuid4())[:8]
        # 组合文件名
        return f"{date_str}+{create_time}+{unique_id}.json"
    
    def validate_date(self, selected_date):
        """验证日期：不能选择未来日期"""
        today = date.today()
        if selected_date > today:
            return False, "不能选择未来的日期！"
        return True, ""
    
    def save_score_record(self, username, selected_date, student_sid, item_scores, total_score):
        """保存积分记录"""
        # 日期验证
        valid, msg = self.validate_date(selected_date)
        if not valid:
            return False, msg
        
        # 构建积分记录
        record = {
            "date": selected_date.strftime("%Y-%m-%d"),
            "student_sid": student_sid,
            "student_name": "",  # 后续可从学生数据中补充
            "group_name": "",    # 后续可从学生数据中补充
            "item_scores": item_scores,  # 各项目积分列表
            "total_score": total_score,
            "create_user": username,
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "uuid": str(uuid.uuid4())
        }
        
        # 获取文件名并保存
        file_name = self.get_score_file_name(selected_date)
        file_path = os.path.join(SCORE_DIR, file_name)
        
        try:
            # 读取现有记录（如果文件已存在）
            records = []
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    records = json.load(f)
            
            # 添加新记录
            records.append(record)
            
            # 保存文件
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(records, f, ensure_ascii=False, indent=4)
            
            self.logger.write_log(username, "保存积分记录", 
                                 f"学生：{student_sid} | 日期：{selected_date} | 总分：{total_score} | 文件：{file_name}")
            return True, f"积分记录保存成功！文件：{file_name}"
        except Exception as e:
            self.logger.write_log(username, "保存积分记录", f"失败：{str(e)}")
            return False, f"保存失败：{str(e)}"
    
    def get_student_score_records(self, student_sid, filter_date=None):
        """获取学生的积分记录"""
        records = []
        try:
            # 遍历所有积分文件
            for file_name in os.listdir(SCORE_DIR):
                if not file_name.endswith(".json"):
                    continue
                
                file_path = os.path.join(SCORE_DIR, file_name)
                with open(file_path, "r", encoding="utf-8") as f:
                    file_records = json.load(f)
                    for record in file_records:
                        if record.get("student_sid") == student_sid:
                            # 日期筛选
                            if filter_date:
                                record_date = datetime.strptime(record["date"], "%Y-%m-%d").date()
                                if record_date != filter_date:
                                    continue
                            records.append(record)
            
            return True, records
        except Exception as e:
            self.logger.write_log("系统", "获取学生积分记录", f"失败：{str(e)}")
            return False, []
    
    def get_daily_total_scores(self, selected_date):
        """获取指定日期的所有积分记录汇总"""
        total_records = {}
        date_str = selected_date.strftime("%Y-%m-%d")
        
        try:
            # 遍历所有积分文件
            for file_name in os.listdir(SCORE_DIR):
                if not file_name.endswith(".json"):
                    continue
                
                # 检查文件名中的日期前缀
                file_date_str = file_name.split("+")[0]
                if len(file_date_str) == 8:
                    try:
                        file_date = datetime.strptime(file_date_str, "%Y%m%d").date()
                        if file_date != selected_date:
                            continue
                    except:
                        continue
                
                file_path = os.path.join(SCORE_DIR, file_name)
                with open(file_path, "r", encoding="utf-8") as f:
                    file_records = json.load(f)
                    for record in file_records:
                        if record.get("date") == date_str:
                            sid = record["student_sid"]
                            if sid not in total_records:
                                total_records[sid] = {
                                    "name": record.get("student_name", ""),
                                    "group": record.get("group_name", ""),
                                    "total_score": 0,
                                    "item_scores": [0]*len(self.score_items),
                                    "records": []
                                }
                            # 累加积分
                            total_records[sid]["total_score"] += record["total_score"]
                            total_records[sid]["records"].append(record)
                            
                            # 累加项目积分
                            for i, score in enumerate(record["item_scores"]):
                                if i < len(total_records[sid]["item_scores"]):
                                    total_records[sid]["item_scores"][i] += score
            
            return True, total_records
        except Exception as e:
            self.logger.write_log("系统", "获取日期积分汇总", f"失败：{str(e)}")
            return False, {}
    
    def show_all_score_items(self, parent):
        """显示所有积分项目栏（用于菜单查看）"""
        # 创建弹窗显示所有项目栏
        item_win = tk.Toplevel(parent)
        item_win.title("所有积分项目栏")
        item_win.geometry("400x500")
        item_win.transient(parent)
        
        # 列表框显示
        listbox = tk.Listbox(item_win, font=("", 12))
        listbox.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        for i, item in enumerate(self.score_items):
            display_name = item if item else f"项目{i+1}"
            if i == len(self.score_items)-1:
                display_name += "（固定）"
            listbox.insert(i, f"{i+1}. {display_name}")
        
        # 操作按钮
        btn_frame = tk.Frame(item_win)
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(btn_frame, text="关闭", command=item_win.destroy).pack(side=tk.RIGHT)