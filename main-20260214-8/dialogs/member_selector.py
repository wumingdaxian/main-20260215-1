import tkinter as tk
from tkinter import ttk, messagebox, Listbox, MULTIPLE

class MemberSelectorDialog:
    def __init__(self, parent, title, students, selected_sids=None, is_single=True):
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        self.top.geometry("500x400")
        self.top.transient(parent)
        self.top.grab_set()
        
        self.result = None
        self.is_single = is_single
        self.selected_sids = selected_sids if selected_sids else []
        
        # 筛选未分组学生
        self.ungrouped_students = {
            sid: info for sid, info in students.items() 
            if info.get("group", "未分配") == "未分配"
        }
        
        # 主框架
        main_frame = ttk.Frame(self.top, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左侧：未分组人员列表
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        ttk.Label(left_frame, text="未分组人员列表", font=("", 10, "bold")).pack(pady=5)
        
        # 列表框
        listbox_height = min(15, len(self.ungrouped_students) + 2)
        self.listbox = Listbox(left_frame, height=listbox_height, 
                              selectmode=tk.SINGLE if is_single else MULTIPLE)
        self.listbox.pack(fill=tk.BOTH, expand=True)
        
        # 填充列表
        self.student_list = list(self.ungrouped_students.items())
        for idx, (sid, info) in enumerate(self.student_list):
            self.listbox.insert(idx, f"{sid} - {info['name']}")
        
        # 右侧：操作区
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 手动添加
        ttk.Label(right_frame, text="手动添加（学号|姓名）：").pack(pady=10, anchor=tk.W)
        self.manual_entry = ttk.Entry(right_frame, width=20)
        self.manual_entry.pack(pady=5)
        
        ttk.Button(right_frame, text="添加", command=self.add_manual).pack(pady=5, fill=tk.X)
        
        # 分隔线
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # 已选人员
        ttk.Label(right_frame, text="已选人员：", font=("", 10, "bold")).pack(pady=5, anchor=tk.W)
        
        self.selected_listbox = Listbox(right_frame, height=8)
        self.selected_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 填充已选列表
        self.update_selected_list()
        
        # 按钮
        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="添加选中", command=self.add_selected).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="移除选中", command=self.remove_selected).pack(fill=tk.X, pady=2)
        
        # 确认/取消按钮
        confirm_frame = ttk.Frame(self.top)
        confirm_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Button(confirm_frame, text="确认", command=self.on_confirm).pack(side=tk.RIGHT, padx=5)
        ttk.Button(confirm_frame, text="取消", command=self.on_cancel).pack(side=tk.RIGHT)
    
    def update_selected_list(self):
        """更新已选列表"""
        self.selected_listbox.delete(0, tk.END)
        for sid in self.selected_sids:
            if sid in self.ungrouped_students:
                self.selected_listbox.insert(tk.END, f"{sid} - {self.ungrouped_students[sid]['name']}")
            else:
                self.selected_listbox.insert(tk.END, f"{sid} - 手动添加")
    
    def add_selected(self):
        """添加选中的人员"""
        selected_indices = self.listbox.curselection()
        if not selected_indices:
            return
        
        for idx in selected_indices:
            sid = self.student_list[idx][0]
            if self.is_single:
                self.selected_sids = [sid]
            elif sid not in self.selected_sids:
                self.selected_sids.append(sid)
        
        self.update_selected_list()
    
    def remove_selected(self):
        """移除选中的人员"""
        selected_indices = self.selected_listbox.curselection()
        if not selected_indices:
            return
        
        # 倒序删除避免索引变化
        for idx in sorted(selected_indices, reverse=True):
            if idx < len(self.selected_sids):
                del self.selected_sids[idx]
        
        self.update_selected_list()
    
    def add_manual(self):
        """手动添加人员"""
        input_text = self.manual_entry.get().strip()
        if not input_text:
            return
        
        # 解析学号|姓名
        parts = input_text.split("|")
        if len(parts) < 2:
            messagebox.showwarning("提示", "格式错误！请输入：学号|姓名")
            return
        
        sid = parts[0].strip()
        name = parts[1].strip()
        
        if not sid or not name:
            messagebox.showwarning("提示", "学号和姓名不能为空！")
            return
        
        # 检查是否已存在
        if sid in self.ungrouped_students:
            messagebox.showinfo("提示", f"学号 {sid} 已存在于未分组列表中！")
            return
        
        # 添加到已选列表
        if self.is_single:
            self.selected_sids = [sid]
        elif sid not in self.selected_sids:
            self.selected_sids.append(sid)
        
        # 临时保存到未分组学生（实际创建在确认后）
        self.ungrouped_students[sid] = {"name": name, "group": "未分配", "points": 0}
        self.update_selected_list()
        self.manual_entry.delete(0, tk.END)
    
    def on_confirm(self):
        """确认选择"""
        if self.is_single and not self.selected_sids:
            messagebox.showwarning("提示", "请至少选择/添加一名人员！")
            return
        
        self.result = self.selected_sids.copy()
        self.top.destroy()
    
    def on_cancel(self):
        """取消选择"""
        self.result = None
        self.top.destroy()