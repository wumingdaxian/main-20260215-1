import json
import os
import uuid
from datetime import datetime
from tkinter import messagebox, simpledialog
from dialogs.group_editor import GroupEditDialog
from utils.constants import GROUP_DIR, GROUP_META_FILE, MAX_GROUPS_DISPLAY
import tkinter as tk

class GroupManager:
    def __init__(self, logger, student_manager):
        self.logger = logger
        self.student_manager = student_manager
        self.init_dirs()
        self.init_group_meta()
    
    def init_dirs(self):
        """初始化小组目录"""
        if not os.path.exists(GROUP_DIR):
            os.makedirs(GROUP_DIR)
    
    def init_group_meta(self):
        """初始化小组元数据文件"""
        if not os.path.exists(GROUP_META_FILE):
            with open(GROUP_META_FILE, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=4)
    
    def load_groups(self):
        """加载小组列表"""
        try:
            with open(GROUP_META_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            self.logger.write_log("系统", "加载小组列表", f"失败：{str(e)}")
            return []
    
    def save_groups(self, lst):
        """保存小组列表"""
        try:
            with open(GROUP_META_FILE, "w", encoding="utf-8") as f:
                json.dump(lst, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            self.logger.write_log("系统", "保存小组列表", f"失败：{str(e)}")
            return False
    
    def get_group_file_path(self, group_name):
        """获取小组文件路径"""
        safe_name = group_name.replace("/", "_").replace("\\", "_").replace(":", "_").replace("*", "_").replace("?", "_").replace('"', "_").replace("<", "_").replace(">", "_").replace("|", "_")
        return os.path.join(GROUP_DIR, f"{safe_name}.json")
    
    def load_group_data(self, group_name):
        """加载指定小组的详细数据"""
        file_path = self.get_group_file_path(group_name)
        if not os.path.exists(file_path):
            # 初始化小组数据
            group_data = {
                "name": group_name,
                "display_name": group_name,
                "group_id": "",
                "leader_sid": "",
                "students": [],
                "remark": "",
                "uuid": str(uuid.uuid4()),
                "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_points": 0,
                "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.save_group_data(group_name, group_data)
            return group_data
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            self.logger.write_log("系统", f"加载小组数据-{group_name}", f"失败：{str(e)}")
            return {
                "name": group_name,
                "display_name": group_name,
                "group_id": "",
                "leader_sid": "",
                "students": [],
                "remark": "",
                "uuid": str(uuid.uuid4()),
                "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_points": 0,
                "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
    
    def save_group_data(self, group_name, group_data):
        """保存指定小组的详细数据"""
        file_path = self.get_group_file_path(group_name)
        try:
            group_data["update_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # 更新小组总积分
            total_points = 0
            for sid in group_data["students"]:
                if sid in self.student_manager.students:
                    total_points += self.student_manager.students[sid]["points"]
            group_data["total_points"] = round(total_points, 1)
            
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(group_data, f, ensure_ascii=False, indent=4)
            
            # 更新学生的组别信息
            for sid in group_data["students"]:
                if sid in self.student_manager.students:
                    self.student_manager.students[sid]["group"] = group_name
                    self.student_manager.students[sid]["update_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            self.student_manager.save_students()
            return True
        except Exception as e:
            self.logger.write_log("系统", f"保存小组数据-{group_name}", f"失败：{str(e)}")
            return False
    
    def create_group(self, parent, username):
        """创建新小组"""
        groups = self.load_groups()
        
        # 打开小组编辑对话框
        dialog = GroupEditDialog(
            parent,
            "创建新小组",
            self.student_manager.students,
            groups,
            group_data=None
        )
        parent.wait_window(dialog.top)
        
        if dialog.result:
            group_data = dialog.result
            group_name = group_data["display_name"]
            
            # 检查小组名称是否已存在
            if group_name in groups:
                messagebox.showwarning("提示", f"小组 {group_name} 已存在！")
                return False
            
            # 添加到小组列表
            groups.append(group_name)
            if self.save_groups(groups):
                # 保存小组数据
                self.save_group_data(group_name, group_data)
                self.logger.write_log(username, "创建小组", f"成功创建小组：{group_name}（ID：{group_data['group_id']}）")
                messagebox.showinfo("成功", f"小组 {group_name} 创建成功！")
                return True
            else:
                self.logger.write_log(username, "创建小组", "失败：保存小组列表失败")
                messagebox.showerror("错误", "创建小组失败！")
                return False
        return False
    
    def edit_group(self, parent, username):
        """修改小组"""
        # 选择要编辑的小组
        groups = self.load_groups()
        if not groups:
            messagebox.showwarning("提示", "暂无小组可编辑！")
            return False
        
        # 显示所有小组（包括超出显示数量的）
        group_list = "\n".join([f"{i+1}. {g}" for i, g in enumerate(groups)])
        group_name = simpledialog.askstring("选择小组", f"请输入要编辑的小组名称：\n{group_list}")
        if not group_name or group_name not in groups:
            self.logger.write_log(username, "修改小组", "取消编辑：未选择有效小组")
            return False
        
        # 加载小组数据
        group_data = self.load_group_data(group_name)
        
        # 打开编辑对话框
        dialog = GroupEditDialog(
            parent,
            f"编辑小组 - {group_name}",
            self.student_manager.students,
            groups,
            group_data=group_data
        )
        parent.wait_window(dialog.top)
        
        if dialog.result:
            new_group_data = dialog.result
            new_group_name = new_group_data["display_name"]
            
            # 如果小组名称修改了
            if new_group_name != group_name:
                # 1. 更新小组列表
                groups.remove(group_name)
                if new_group_name not in groups:
                    groups.append(new_group_name)
                    self.save_groups(groups)
                
                # 2. 重命名小组文件
                old_file = self.get_group_file_path(group_name)
                new_file = self.get_group_file_path(new_group_name)
                if os.path.exists(old_file) and not os.path.exists(new_file):
                    os.rename(old_file, new_file)
            
            # 保存小组数据
            self.save_group_data(new_group_name, new_group_data)
            self.logger.write_log(username, "修改小组", f"成功修改小组：{group_name} → {new_group_name}")
            messagebox.showinfo("成功", f"小组 {new_group_name} 修改成功！")
            return True
        return False
    
    def delete_group(self, username):
        """删除小组"""
        # 选择要删除的小组
        groups = self.load_groups()
        if not groups:
            messagebox.showwarning("提示", "暂无小组可删除！")
            return False
        
        # 显示所有小组
        group_list = "\n".join([f"{i+1}. {g}" for i, g in enumerate(groups)])
        group_name = simpledialog.askstring("选择小组", f"请输入要删除的小组名称：\n{group_list}")
        if not group_name or group_name not in groups:
            self.logger.write_log(username, "删除小组", "取消删除：未选择有效小组")
            return False
        
        # 确认删除
        if not messagebox.askyesno("确认删除", f"确定要删除小组【{group_name}】吗？"):
            return False
        
        # 选择是否保留成员
        keep_members = messagebox.askyesno("成员处理", "是否保留小组成员（转为未分组）？\n选择「否」将同时删除小组成员数据")
        
        try:
            # 1. 处理小组成员
            group_data = self.load_group_data(group_name)
            if keep_members:
                # 转为未分组
                for sid in group_data["students"]:
                    if sid in self.student_manager.students:
                        self.student_manager.students[sid]["group"] = "未分配"
                        self.student_manager.students[sid]["update_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            else:
                # 删除成员
                for sid in group_data["students"]:
                    if sid in self.student_manager.students:
                        del self.student_manager.students[sid]
            
            # 2. 删除小组文件
            group_file = self.get_group_file_path(group_name)
            if os.path.exists(group_file):
                os.remove(group_file)
            
            # 3. 更新小组列表
            groups.remove(group_name)
            self.save_groups(groups)
            
            # 4. 保存学生数据
            self.student_manager.save_students()
            
            self.logger.write_log(username, "删除小组", f"成功删除小组：{group_name}（保留成员：{keep_members}）")
            messagebox.showinfo("成功", f"小组 {group_name} 删除成功！")
            return True
            
        except Exception as e:
            self.logger.write_log(username, "删除小组", f"失败：{group_name} - {str(e)}")
            messagebox.showerror("错误", f"删除小组失败：{str(e)}")
            return False
    
    def show_all_groups(self, parent):
        """显示所有小组（用于菜单查看）"""
        groups = self.load_groups()
        if not groups:
            messagebox.showinfo("提示", "暂无小组数据！")
            return
        
        # 创建弹窗显示所有小组
        group_win = tk.Toplevel(parent)
        group_win.title("所有小组列表")
        group_win.geometry("300x400")
        group_win.transient(parent)
        
        # 列表框显示
        listbox = tk.Listbox(group_win, font=("", 12))
        listbox.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        for i, group in enumerate(groups):
            listbox.insert(i, f"{i+1}. {group}")
        
        # 操作按钮
        btn_frame = tk.Frame(group_win)
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(btn_frame, text="关闭", command=group_win.destroy).pack(side=tk.RIGHT)