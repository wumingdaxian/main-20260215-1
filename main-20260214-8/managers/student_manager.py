import json
import os
from datetime import datetime
import uuid
from tkinter import filedialog, messagebox
from utils.constants import STUDENT_DATA_FILE, GROUP_DIR, GROUP_META_FILE

class StudentManager:
    def __init__(self, logger, group_manager):
        self.logger = logger
        self.group_manager = group_manager
        self.students = self.load_students()
    
    def load_students(self):
        """加载学生数据"""
        try:
            if os.path.exists(STUDENT_DATA_FILE):
                with open(STUDENT_DATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            return {}
        except Exception as e:
            self.logger.write_log("系统", "加载学生数据", f"失败：{str(e)}")
            return {}
    
    def save_students(self):
        """保存学生数据"""
        try:
            with open(STUDENT_DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.students, f, ensure_ascii=False, indent=4)
            
            # 更新所有相关小组的数据
            if self.group_manager:
                for group_name in self.group_manager.load_groups():
                    group_data = self.group_manager.load_group_data(group_name)
                    self.group_manager.save_group_data(group_name, group_data)
                
            return True
        except Exception as e:
            self.logger.write_log("系统", "保存学生数据", f"失败：{str(e)}")
            return False
    
    def add_student(self, username, name, sid, group, user_uuid, remark):
        """添加学生"""
        # 检查学号是否已存在
        if sid in self.students:
            self.logger.write_log(username, "添加学生", f"失败：学号 {sid} 已存在")
            return False, f"学号 {sid} 已存在！"
        
        # 自动生成UUID
        if not user_uuid:
            user_uuid = str(uuid.uuid4())
        
        # 构建学生信息
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.students[sid] = {
            "name": name,
            "points": 0,
            "group": group,
            "uuid": user_uuid,
            "remark": remark,
            "update_time": current_time,
            "sid": sid  # 保存学号便于后续使用
        }

        # 更新小组数据（如果不是未分配）
        if group != "未分配" and self.group_manager and group in self.group_manager.load_groups():
            group_data = self.group_manager.load_group_data(group)
            if sid not in group_data["students"]:
                group_data["students"].append(sid)
                self.group_manager.save_group_data(group, group_data)

        # 保存数据
        if self.save_students():
            self.logger.write_log(username, "添加学生", f"成功添加学生：{name}（学号：{sid}，组别：{group}）")
            return True, f"学生 {name} 添加成功！"
        else:
            self.logger.write_log(username, "添加学生", f"失败：保存数据失败 - {name}（{sid}）")
            return False, "添加失败：保存数据失败！"
    
    def modify_points(self, username, sid, value):
        """修改学生积分（旧版接口，兼容原有逻辑）"""
        if sid not in self.students:
            self.logger.write_log(username, "修改积分", f"失败：学生 {sid} 不存在")
            return False, f"学号 {sid} 的学生数据不存在！"
        
        # 更新积分
        info = self.students[sid]
        old_points = info["points"]
        info["points"] = round(old_points + value, 1)
        info["update_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 更新小组总积分
        if self.group_manager:
            group = info.get("group", "未分配")
            if group != "未分配" and group in self.group_manager.load_groups():
                group_data = self.group_manager.load_group_data(group)
                self.group_manager.save_group_data(group, group_data)
        
        if self.save_students():
            self.logger.write_log(username, "修改积分", f"{info['name']}（{sid}）：{old_points} → {info['points']}（增减{value}）")
            return True, f"积分已更新为：{info['points']}"
        else:
            self.logger.write_log(username, "修改积分", f"失败：保存数据失败 - {info['name']}（{sid}）")
            return False, "修改积分失败：保存数据失败！"
    
    def delete_student(self, username, sid):
        """删除学生"""
        if sid not in self.students:
            return False, f"学号 {sid} 的学生数据不存在！"
        
        name = self.students[sid]["name"]
        group = self.students[sid].get("group", "未分配")
        
        # 从小组中移除
        if self.group_manager and group != "未分配" and group in self.group_manager.load_groups():
            group_data = self.group_manager.load_group_data(group)
            if sid in group_data["students"]:
                group_data["students"].remove(sid)
                self.group_manager.save_group_data(group, group_data)
        
        # 删除学生
        del self.students[sid]
        
        if self.save_students():
            self.logger.write_log(username, "删除学生", f"成功删除：{name}（{sid}）")
            return True, f"学生 {name} 已删除"
        else:
            self.logger.write_log(username, "删除学生", f"失败：保存数据失败 - {name}（{sid}）")
            return False, "删除失败：保存数据失败！"
    
    def export_to_txt(self, username):
        """导出学生信息到TXT"""
        if not self.students:
            return False, "暂无学生数据可导出！"
        
        # 选择保存路径
        file_path = filedialog.asksaveasfilename(
            title="导出学生信息",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if not file_path:
            self.logger.write_log(username, "导出学生信息", "取消导出")
            return False, "取消导出"
        
        try:
            # 构建导出内容
            content = "学号|姓名|组别|UUID|积分|备注|最后更新时间\n"
            content += "="*80 + "\n"
            for sid, info in self.students.items():
                line = (
                    f"{sid}|{info.get('name', '')}|{info.get('group', '未分配')}|"
                    f"{info.get('uuid', '')}|{info.get('points', 0)}|{info.get('remark', '无')}|"
                    f"{info.get('update_time', '')}\n"
                )
                content += line
            
            # 写入文件
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            self.logger.write_log(username, "导出学生信息", f"成功导出 {len(self.students)} 条学生信息到：{file_path}")
            return True, f"成功导出 {len(self.students)} 条学生信息！"
        except Exception as e:
            self.logger.write_log(username, "导出学生信息", f"失败：{str(e)}")
            return False, f"导出失败：{str(e)}"
    
    def import_from_txt(self, username):
        """从TXT导入学生信息"""
        # 选择文件
        file_path = filedialog.askopenfilename(
            title="导入学生信息",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if not file_path:
            self.logger.write_log(username, "导入学生信息", "取消导入")
            return False, "取消导入"
        
        try:
            imported_count = 0
            updated_count = 0
            
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            
            # 跳过表头
            for i, line in enumerate(lines[1:]):
                if line.strip() == "" or line.strip() == "="*80:
                    continue
                
                parts = line.strip().split("|")
                if len(parts) < 4:
                    continue
                
                sid = parts[0].strip()
                name = parts[1].strip() if len(parts) > 1 else ""
                group = parts[2].strip() if len(parts) > 2 else "未分配"
                user_uuid = parts[3].strip() if len(parts) > 3 else str(uuid.uuid4())
                points = float(parts[4].strip()) if len(parts) > 4 and parts[4].strip() else 0
                remark = parts[5].strip() if len(parts) > 5 else ""
                update_time = parts[6].strip() if len(parts) > 6 else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                if sid and name:
                    if sid in self.students:
                        # 更新现有学生
                        self.students[sid].update({
                            "name": name,
                            "group": group,
                            "uuid": user_uuid,
                            "points": points,
                            "remark": remark,
                            "update_time": update_time
                        })
                        updated_count += 1
                    else:
                        # 添加新学生
                        self.students[sid] = {
                            "name": name,
                            "points": points,
                            "group": group,
                            "uuid": user_uuid,
                            "remark": remark,
                            "update_time": update_time,
                            "sid": sid
                        }
                        imported_count += 1
            
            # 保存数据
            if self.save_students():
                self.logger.write_log(username, "导入学生信息", 
                                     f"成功导入：新增{imported_count}条，更新{updated_count}条，文件：{file_path}")
                return True, f"导入完成！新增{imported_count}条，更新{updated_count}条"
            else:
                return False, "导入失败：保存数据失败！"
                
        except Exception as e:
            self.logger.write_log(username, "导入学生信息", f"失败：{str(e)}")
            return False, f"导入失败：{str(e)}"
    
    def get_stats(self, filter_group=None):
        """获取积分统计信息"""
        if not self.students:
            return False, "暂无学生数据！"
        
        total_students = len(self.students)
        total_points = 0
        group_stats = {}
        
        for sid, info in self.students.items():
            group = info.get("group", "未分配")
            points = info.get("points", 0)
            
            # 筛选逻辑
            if filter_group:
                if filter_group == "未分组人员" and group != "未分配":
                    continue
                elif filter_group != "未分组人员" and group != filter_group:
                    continue
            
            total_points += points
            
            # 小组统计
            if group not in group_stats:
                group_stats[group] = {"count": 0, "total_points": 0}
            group_stats[group]["count"] += 1
            group_stats[group]["total_points"] += points
        
        # 构建统计信息
        stats_text = f"=== 积分统计信息 ===\n"
        stats_text += f"统计范围：{filter_group if filter_group else '全部'}\n"
        stats_text += f"总人数：{total_students}\n"
        stats_text += f"总积分：{round(total_points, 1)}\n"
        stats_text += f"人均积分：{round(total_points/max(total_students, 1), 1)}\n\n"
        
        stats_text += "=== 小组统计 ===\n"
        for group, data in group_stats.items():
            avg = round(data["total_points"]/max(data["count"], 1), 1)
            stats_text += f"{group}：{data['count']}人 | 总积分：{round(data['total_points'], 1)} | 人均：{avg}\n"
        
        return True, stats_text