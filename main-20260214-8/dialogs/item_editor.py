import tkinter as tk
from tkinter import ttk, messagebox

class ItemEditorDialog:
    def __init__(self, parent, title, score_manager):
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        self.top.geometry("600x400")
        self.top.transient(parent)
        self.top.grab_set()
        
        self.score_manager = score_manager
        self.score_items = score_manager.score_items.copy()
        self.item_vars = [tk.StringVar(value=item) for item in self.score_items]
        
        # 最后一项强制为"其他"
        self.item_vars[-1].set("其他")
        self.item_vars[-1].trace('w', self.lock_last_item)
        
        # 主框架
        main_frame = ttk.Frame(self.top, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        ttk.Label(main_frame, text="积分项目栏配置（最后一项固定为\"其他\"）", font=("", 12, "bold")).pack(pady=10)
        
        # 项目输入框
        items_frame = ttk.Frame(main_frame)
        items_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 网格布局：每行4个
        for i, var in enumerate(self.item_vars):
            row = i // 4
            col = i % 4
            
            frame = ttk.Frame(items_frame)
            frame.grid(row=row, column=col, padx=8, pady=5, sticky=tk.W)
            
            ttk.Label(frame, text=f"项目{i+1}：", width=8).pack(side=tk.LEFT)
            entry = ttk.Entry(frame, textvariable=var, width=15)
            entry.pack(side=tk.LEFT)
            
            # 最后一项禁用编辑
            if i == len(self.item_vars) - 1:
                entry.config(state="readonly")
        
        # 按钮框架
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=20)
        
        # 添加项目按钮
        ttk.Button(btn_frame, text="添加项目栏", command=self.add_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="删除最后一项", command=self.remove_item).pack(side=tk.LEFT, padx=5)
        
        # 保存/取消按钮
        ttk.Button(btn_frame, text="保存配置", command=self.save_config).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self.top.destroy).pack(side=tk.RIGHT, padx=5)
    
    def lock_last_item(self, *args):
        """锁定最后一项为"其他" """
        self.item_vars[-1].set("其他")
    
    def add_item(self):
        """添加新项目栏"""
        self.item_vars.insert(-1, tk.StringVar(value=""))  # 在最后一项前插入
        self.score_items.insert(-1, "")
        
        # 刷新界面
        for widget in self.top.winfo_children():
            widget.destroy()
        self.__init__(self.top.master, self.top.title(), self.score_manager)
    
    def remove_item(self):
        """删除最后一项（保留至少12项）"""
        if len(self.item_vars) <= 12:
            messagebox.showwarning("提示", "至少保留12个项目栏（含固定的\"其他\"）！")
            return
        
        # 移除倒数第二项（最后一项是其他）
        self.item_vars.pop(-2)
        self.score_items.pop(-2)
        
        # 刷新界面
        for widget in self.top.winfo_children():
            widget.destroy()
        self.__init__(self.top.master, self.top.title(), self.score_manager)
    
    def save_config(self):
        """保存项目栏配置"""
        # 收集配置
        new_items = [var.get().strip() for var in self.item_vars]
        # 最后一项强制为"其他"
        new_items[-1] = "其他"
        
        # 保存配置
        success = self.score_manager.save_score_items(new_items)
        if success:
            messagebox.showinfo("成功", "项目栏配置保存成功！")
            self.top.destroy()
        else:
            messagebox.showerror("错误", "保存配置失败！")