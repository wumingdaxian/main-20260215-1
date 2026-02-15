import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import uuid
import re
import os
from datetime import datetime
from dialogs.member_selector import MemberSelectorDialog
from utils.constants import GROUP_DIR
import json

class GroupEditDialog:
    def __init__(self, parent, title, students, groups_meta, group_data=None):
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        self.top.geometry("600x500")
        self.top.transient(parent)
        self.top.grab_set()
        
        self.result = None
        self.is_edit = group_data is not None
        self.students = students
        self.groups_meta = groups_meta
        
        # 默认值
        self.default_data = {
            "display_name": "",
            "group_id": "",
            "leader_sid": "",
            "member_sids": [],
            "remark": "",
            "uuid": str(uuid.uuid4())
        }
        
        if self.is_edit:
            self.default_data.update({
                "display_name": group_data.get("display_name", group_data.get("name", "")),
                "group_id": group_data.get("group_id", ""),
                "leader_sid": group_data.get("leader_sid", ""),
                "member_sids": group_data.get("students", []),
                "remark": group_data.get("remark", ""),
                "uuid": group_data.get("uuid", str(uuid.uuid4()))
            })
        
        # 主框架
        main_frame = ttk.Frame(self.top, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 表单框架
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.X, pady=10)
        
        # 1. 小组显示名称（必填）
        self.display_name_var = tk.StringVar(value=self.default_data["display_name"])
        ttk.Label(form_frame, text="小组显示名称 *：").grid(row=0, column=0, sticky=tk.W, pady=8)
        ttk.Entry(form_frame, textvariable=self.display_name_var, width=40).grid(row=0, column=1, pady=8)
        
        # 2. 小组ID（必填）
        self.group_id_var = tk.StringVar(value=self.default_data["group_id"])
        ttk.Label(form_frame, text="小组ID *：").grid(row=1, column=0, sticky=tk.W, pady=8)
        ttk.Entry(form_frame, textvariable=self.group_id_var, width=40).grid(row=1, column=1, pady=8)
        
        # 3. 小组组长（必填）
        self.leader_var = tk.StringVar(value=self.default_data["leader_sid"])
        ttk.Label(form_frame, text="小组组长 *：").grid(row=2, column=0, sticky=tk.W, pady=8)
        leader_frame = ttk.Frame(form_frame)
        leader_frame.grid(row=2, column=1, pady=8, sticky=tk.W)
        ttk.Entry(leader_frame, textvariable=self.leader_var, width=35, state="readonly").pack(side=tk.LEFT)
        ttk.Button(leader_frame, text="选择", command=self.select_leader).pack(side=tk.LEFT, padx=5)
        
        # 4. 小组成员
        self.members_var = tk.StringVar(value=", ".join(self.default_data["member_sids"]))
        ttk.Label(form_frame, text="小组成员：").grid(row=3, column=0, sticky=tk.W, pady=8)
        member_frame = ttk.Frame(form_frame)
        member_frame.grid(row=3, column=1, pady=8, sticky=tk.W)
        ttk.Entry(member_frame, textvariable=self.members_var, width=35, state="readonly").pack(side=tk.LEFT)
        ttk.Button(member_frame, text="选择", command=self.select_members).pack(side=tk.LEFT, padx=5)
        
        # 5. UUID（必填，可生成）
        self.uuid_var = tk.StringVar(value=self.default_data["uuid"])
        ttk.Label(form_frame, text="UUID *：").grid(row=4, column=0, sticky=tk.W, pady=8)
        uuid_frame = ttk.Frame(form_frame)
        uuid_frame.grid(row=4, column=1, pady=8, sticky=tk.W)
        ttk.Entry(uuid_frame, textvariable=self.uuid_var, width=30).pack(side=tk.LEFT)
        ttk.Button(uuid_frame, text="生成UUID", command=self.generate_uuid).pack(side=tk.LEFT, padx=5)
        
        # 6. 备注
        ttk.Label(form_frame, text="备注：").grid(row=5, column=0, sticky=tk.NW, pady=8)
        self.remark_text = tk.Text(form_frame, width=40, height=6)
        self.remark_text.grid(row=5, column=1, pady=8)
        self.remark_text.insert("1.0", self.default_data["remark"])
        
        # 按钮框架
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(btn_frame, text="保存", command=self.on_save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self.on_cancel).pack(side=tk.RIGHT)
    
    def generate_uuid(self):
        """生成UUID"""
        self.uuid_var.set(str(uuid.uuid4()))
    
    def select_leader(self):
        """选择组长"""
        dialog = MemberSelectorDialog(
            self.top, 
            "选择小组组长", 
            self.students,
            selected_sids=[self.leader_var.get()] if self.leader_var.get() else None,
            is_single=True
        )
        self.top.wait_window(dialog.top)
        
        if dialog.result:
            leader_sid = dialog.result[0]
            self.leader_var.set(leader_sid)
            
            # 如果组长不在成员列表中，自动添加
            current_members = self.members_var.get().split(", ") if self.members_var.get() else []
            if leader_sid not in current_members:
                current_members.append(leader_sid)
                self.members_var.set(", ".join(current_members))
    
    def select_members(self):
        """选择成员"""
        current_members = self.members_var.get().split(", ") if self.members_var.get() else []
        current_members = [sid for sid in current_members if sid.strip()]
        
        dialog = MemberSelectorDialog(
            self.top, 
            "选择小组成员", 
            self.students,
            selected_sids=current_members,
            is_single=False
        )
        self.top.wait_window(dialog.top)
        
        if dialog.result:
            self.members_var.set(", ".join(dialog.result))
    
    def validate_input(self):
        """验证输入"""
        display_name = self.display_name_var.get().strip()
        group_id = self.group_id_var.get().strip()
        leader_sid = self.leader_var.get().strip()
        uuid_val = self.uuid_var.get().strip()
        
        # 必填项检查
        if not display_name:
            messagebox.showwarning("提示", "小组显示名称不能为空！")
            return False
        
        if not group_id:
            messagebox.showwarning("提示", "小组ID不能为空！")
            return False
        
        # 小组ID格式检查（字母、数字、下划线）
        if not re.match(r'^[a-zA-Z0-9_]+$', group_id):
            messagebox.showwarning("提示", "小组ID只能包含字母、数字和下划线！")
            return False
        
        # 小组ID唯一性检查（编辑模式下排除自身）
        if not self.is_edit:
            # 检查所有小组ID
            for group_name in self.groups_meta:
                group_file = self.get_group_file_path(group_name)
                if os.path.exists(group_file):
                    with open(group_file, "r", encoding="utf-8") as f:
                        group_data = json.load(f)
                        if group_data.get("group_id") == group_id:
                            messagebox.showwarning("提示", f"小组ID {group_id} 已存在！")
                            return False
        else:
            # 编辑模式：检查其他小组
            old_group_id = self.default_data.get("group_id", "")
            if group_id != old_group_id:
                for group_name in self.groups_meta:
                    group_file = self.get_group_file_path(group_name)
                    if os.path.exists(group_file):
                        with open(group_file, "r", encoding="utf-8") as f:
                            group_data = json.load(f)
                            if group_data.get("group_id") == group_id:
                                messagebox.showwarning("提示", f"小组ID {group_id} 已存在！")
                                return False
        
        if not leader_sid:
            messagebox.showwarning("提示", "请选择小组组长！")
            return False
        
        if not uuid_val:
            messagebox.showwarning("提示", "UUID不能为空！")
            return False
        
        return True
    
    def get_group_file_path(self, group_name):
        """获取小组文件路径"""
        safe_name = group_name.replace("/", "_").replace("\\", "_").replace(":", "_").replace("*", "_").replace("?", "_").replace('"', "_").replace("<", "_").replace(">", "_").replace("|", "_")
        return os.path.join(GROUP_DIR, f"{safe_name}.json")
    
    def on_save(self):
        """保存小组信息"""
        if not self.validate_input():
            return
        
        # 收集数据
        member_sids = [sid.strip() for sid in self.members_var.get().split(", ") if sid.strip()]
        
        # 确保组长在成员列表中
        leader_sid = self.leader_var.get().strip()
        if leader_sid not in member_sids:
            member_sids.append(leader_sid)
        
        # 创建/更新学生（手动添加的人员）
        for sid in member_sids:
            if sid not in self.students:
                # 查找姓名
                name = ""
                # 1. 检查是否在未分组临时数据中
                try:
                    for temp_sid, temp_info in MemberSelectorDialog.__dict__.get('ungrouped_students', {}).items():
                        if temp_sid == sid:
                            name = temp_info.get("name", "")
                            break
                except:
                    pass
                # 2. 如果还是空，手动输入
                if not name:
                    name = simpledialog.askstring("补充信息", f"学号 {sid} 不存在，请输入姓名：")
                    if not name:
                        messagebox.showwarning("提示", "姓名不能为空，保存失败！")
                        return
                
                # 创建学生
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.students[sid] = {
                    "name": name,
                    "points": 0,
                    "group": self.display_name_var.get().strip() if not self.is_edit else self.students.get(sid, {}).get("group", "未分配"),
                    "uuid": str(uuid.uuid4()),
                    "remark": "自动创建：小组分配",
                    "update_time": current_time
                }
        
        # 构建小组数据
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        group_data = {
            "name": self.display_name_var.get().strip(),
            "display_name": self.display_name_var.get().strip(),
            "group_id": self.group_id_var.get().strip(),
            "leader_sid": leader_sid,
            "students": member_sids,
            "remark": self.remark_text.get("1.0", tk.END).strip(),
            "uuid": self.uuid_var.get().strip(),
            "create_time": self.default_data.get("create_time", current_time),
            "update_time": current_time,
            "total_points": 0
        }
        
        # 计算总积分
        total_points = 0
        for sid in member_sids:
            if sid in self.students:
                total_points += self.students[sid]["points"]
        group_data["total_points"] = round(total_points, 1)
        
        self.result = group_data
        self.top.destroy()
    
    def on_cancel(self):
        """取消操作"""
        self.result = None
        self.top.destroy()