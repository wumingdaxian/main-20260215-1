import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, date
import calendar

class StudentDetailDialog:
    def __init__(self, parent, title, student_data, score_manager, student_manager, group_manager):
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        self.top.geometry("800x600")
        self.top.transient(parent)
        self.top.grab_set()
        
        self.student_data = student_data
        self.score_manager = score_manager
        self.student_manager = student_manager
        self.group_manager = group_manager
        self.score_items = score_manager.score_items
        self.sid = student_data.get("sid", "")
        
        # 初始化变量
        self.selected_date = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.item_score_vars = [tk.DoubleVar(value=0.0) for _ in self.score_items]
        self.total_score_var = tk.DoubleVar(value=0.0)
        
        # 主框架
        main_notebook = ttk.Notebook(self.top)
        main_notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 1. 基本信息标签页
        info_frame = ttk.Frame(main_notebook)
        main_notebook.add(info_frame, text="基本信息")
        self.init_info_frame(info_frame)
        
        # 2. 积分记录标签页
        score_frame = ttk.Frame(main_notebook)
        main_notebook.add(score_frame, text="积分记录")
        self.init_score_frame(score_frame)
        
        # 3. 积分添加标签页
        add_score_frame = ttk.Frame(main_notebook)
        main_notebook.add(add_score_frame, text="添加积分")
        self.init_add_score_frame(add_score_frame)
        
        # 绑定项目积分变化事件
        for var in self.item_score_vars:
            var.trace('w', self.calculate_total_score)
    
    def calculate_total_score(self, *args):
        """计算总积分"""
        total = sum(var.get() for var in self.item_score_vars)
        self.total_score_var.set(round(total, 1))
    
    def init_info_frame(self, parent):
        """初始化基本信息框架"""
        # 表单框架
        form_frame = ttk.Frame(parent, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 基本信息
        ttk.Label(form_frame, text="基本信息", font=("", 12, "bold")).pack(pady=10)
        
        # 学号（只读）
        ttk.Label(form_frame, text="学号：").grid(row=0, column=0, sticky=tk.W, pady=8)
        sid_entry = ttk.Entry(form_frame, width=30)
        sid_entry.grid(row=0, column=1, pady=8)
        sid_entry.insert(0, self.student_data.get("sid", ""))
        sid_entry.config(state="readonly")
        
        # 姓名
        ttk.Label(form_frame, text="姓名：").grid(row=1, column=0, sticky=tk.W, pady=8)
        self.name_var = tk.StringVar(value=self.student_data.get("name", ""))
        name_entry = ttk.Entry(form_frame, textvariable=self.name_var, width=30)
        name_entry.grid(row=1, column=1, pady=8)
        
        # 组别
        ttk.Label(form_frame, text="组别：").grid(row=2, column=0, sticky=tk.W, pady=8)
        groups = ["未分配"] + self.group_manager.load_groups()
        self.group_var = tk.StringVar(value=self.student_data.get("group", "未分配"))
        group_combobox = ttk.Combobox(form_frame, textvariable=self.group_var, values=groups, state="readonly", width=28)
        group_combobox.grid(row=2, column=1, pady=8)
        
        # UUID
        ttk.Label(form_frame, text="UUID：").grid(row=3, column=0, sticky=tk.W, pady=8)
        self.uuid_var = tk.StringVar(value=self.student_data.get("uuid", ""))
        uuid_entry = ttk.Entry(form_frame, textvariable=self.uuid_var, width=30)
        uuid_entry.grid(row=3, column=1, pady=8)
        
        # 备注
        ttk.Label(form_frame, text="备注：").grid(row=4, column=0, sticky=tk.NW, pady=8)
        self.remark_text = tk.Text(form_frame, width=28, height=6)
        self.remark_text.grid(row=4, column=1, pady=8)
        self.remark_text.insert("1.0", self.student_data.get("remark", ""))
        
        # 保存按钮
        def save_info():
            """保存基本信息"""
            sid = self.student_data.get("sid", "")
            if not sid:
                messagebox.showwarning("提示", "学号不能为空！")
                return
            
            # 更新学生数据
            self.student_data["name"] = self.name_var.get().strip()
            self.student_data["group"] = self.group_var.get().strip()
            self.student_data["uuid"] = self.uuid_var.get().strip()
            self.student_data["remark"] = self.remark_text.get("1.0", tk.END).strip()
            self.student_data["update_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 保存到学生管理器
            self.student_manager.students[sid] = self.student_data
            self.student_manager.save_students()
            
            messagebox.showinfo("成功", "基本信息保存成功！")
        
        ttk.Button(form_frame, text="保存信息", command=save_info).grid(row=5, column=0, columnspan=2, pady=15)
    
    def init_score_frame(self, parent):
        """初始化积分记录框架"""
        # 日期选择
        date_frame = ttk.Frame(parent)
        date_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(date_frame, text="选择日期：").pack(side=tk.LEFT, padx=5)
        self.date_entry = ttk.Entry(date_frame, textvariable=self.selected_date, width=12)
        self.date_entry.pack(side=tk.LEFT, padx=5)
        
        # 日历选择按钮
        def show_calendar():
            try:
                selected_date = datetime.strptime(self.selected_date.get(), "%Y-%m-%d").date()
            except:
                selected_date = date.today()
            
            cal_win = tk.Toplevel(self.top)
            cal_win.title("选择日期")
            cal_win.geometry("300x250")
            cal_win.transient(self.top)
            
            # 年份/月份选择
            year_var = tk.IntVar(value=selected_date.year)
            month_var = tk.IntVar(value=selected_date.month)
            
            ttk.Frame(cal_win, height=10).pack()
            ttk.Label(cal_win, text=f"选择日期 - {selected_date.year}年{selected_date.month}月").pack()
            
            # 日历显示
            cal_text = tk.Text(cal_win, height=8, width=20, font=("Courier", 12))
            cal_text.pack(pady=10)
            cal_text.insert("1.0", calendar.month(selected_date.year, selected_date.month))
            cal_text.config(state="disabled")
            
            # 确认按钮
            def confirm():
                try:
                    day = simpledialog.askinteger("输入日期", f"请输入{selected_date.year}年{selected_date.month}月的日期：", 
                                                minvalue=1, maxvalue=31)
                    if day:
                        selected = date(selected_date.year, selected_date.month, day)
                        if selected > date.today():
                            messagebox.showwarning("提示", "不能选择未来日期！")
                            return
                        self.selected_date.set(selected.strftime("%Y-%m-%d"))
                        cal_win.destroy()
                except:
                    messagebox.showwarning("提示", "无效日期！")
            
            ttk.Button(cal_win, text="确认", command=confirm).pack(pady=5)
        
        ttk.Button(date_frame, text="日历选择", command=show_calendar).pack(side=tk.LEFT, padx=5)
        ttk.Button(date_frame, text="查询记录", command=self.load_score_records).pack(side=tk.LEFT, padx=5)
        
        # 积分记录表格
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 滚动条
        scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        
        # 表格列：日期、各项目积分、总分、创建时间
        columns = ["日期"] + self.score_items + ["总分", "创建时间"]
        self.score_tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings",
            yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set
        )
        
        # 设置表头
        for col in columns:
            self.score_tree.heading(col, text=col)
            self.score_tree.column(col, width=80 if col in ["日期", "总分", "创建时间"] else 60)
        
        scroll_y.config(command=self.score_tree.yview)
        scroll_x.config(command=self.score_tree.xview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.score_tree.pack(fill=tk.BOTH, expand=True)
        
        # 初始加载记录
        self.load_score_records()
    
    def load_score_records(self):
        """加载积分记录"""
        # 清空表格
        for item in self.score_tree.get_children():
            self.score_tree.delete(item)
        
        try:
            # 解析选择的日期
            selected_date = datetime.strptime(self.selected_date.get(), "%Y-%m-%d").date()
        except:
            messagebox.showwarning("提示", "日期格式错误！")
            return
        
        # 获取学生积分记录
        success, records = self.score_manager.get_student_score_records(self.sid, selected_date)
        if not success:
            messagebox.showwarning("提示", "获取积分记录失败！")
            return
        
        # 填充表格
        for record in records:
            values = [record["date"]]
            values += [str(score) for score in record["item_scores"]]
            values += [str(record["total_score"]), record["create_time"]]
            self.score_tree.insert("", "end", values=values)
    
    def init_add_score_frame(self, parent):
        """初始化积分添加框架"""
        # 日期选择
        date_frame = ttk.Frame(parent)
        date_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(date_frame, text="积分日期：").pack(side=tk.LEFT, padx=5)
        self.add_date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        date_entry = ttk.Entry(date_frame, textvariable=self.add_date_var, width=12)
        date_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(date_frame, text="日历选择", command=lambda: self.show_calendar(self.add_date_var)).pack(side=tk.LEFT, padx=5)
        
        # 项目积分输入框
        items_frame = ttk.Frame(parent, padding="20")
        items_frame.pack(fill=tk.BOTH, expand=True)
        
        # 网格布局：每行4个项目
        row, col = 0, 0
        for i, (item_name, var) in enumerate(zip(self.score_items, self.item_score_vars)):
            if col >= 4:
                col = 0
                row += 1
            
            frame = ttk.Frame(items_frame)
            frame.grid(row=row, column=col, padx=5, pady=5, sticky=tk.W)
            
            ttk.Label(frame, text=f"{item_name or f'项目{i+1}'}：", width=10).pack(side=tk.LEFT)
            ttk.Entry(frame, textvariable=var, width=10).pack(side=tk.LEFT)
            
            col += 1
        
        # 总分显示
        row += 1
        total_frame = ttk.Frame(items_frame)
        total_frame.grid(row=row, column=0, columnspan=4, pady=10)
        
        ttk.Label(total_frame, text="总积分：", font=("", 10, "bold")).pack(side=tk.LEFT, padx=5)
        ttk.Label(total_frame, textvariable=self.total_score_var, font=("", 10, "bold")).pack(side=tk.LEFT, padx=5)
        
        # 提交按钮
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=20, pady=20)
        
        ttk.Button(btn_frame, text="提交积分", command=self.submit_score).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="重置", command=self.reset_score_input).pack(side=tk.RIGHT, padx=5)
    
    def show_calendar(self, date_var):
        """通用日历选择函数"""
        try:
            current_date = datetime.strptime(date_var.get(), "%Y-%m-%d").date()
        except:
            current_date = date.today()
        
        cal_win = tk.Toplevel(self.top)
        cal_win.title("选择日期")
        cal_win.geometry("300x250")
        cal_win.transient(self.top)
        
        ttk.Label(cal_win, text=f"{current_date.year}年{current_date.month}月日历").pack(pady=10)
        
        # 显示日历
        cal_text = tk.Text(cal_win, height=8, width=20, font=("Courier", 12))
        cal_text.pack(pady=5)
        cal_text.insert("1.0", calendar.month(current_date.year, current_date.month))
        cal_text.config(state="disabled")
        
        # 确认选择
        def confirm():
            try:
                day = simpledialog.askinteger("输入日期", "请输入日期：", minvalue=1, maxvalue=31)
                if day:
                    selected = date(current_date.year, current_date.month, day)
                    if selected > date.today():
                        messagebox.showwarning("提示", "不能选择未来日期！")
                        return
                    date_var.set(selected.strftime("%Y-%m-%d"))
                    cal_win.destroy()
            except:
                messagebox.showwarning("提示", "无效日期！")
        
        ttk.Button(cal_win, text="确认", command=confirm).pack(pady=10)
    
    def reset_score_input(self):
        """重置积分输入"""
        for var in self.item_score_vars:
            var.set(0.0)
        self.total_score_var.set(0.0)
    
    def submit_score(self):
        """提交积分记录"""
        try:
            # 验证日期
            selected_date = datetime.strptime(self.add_date_var.get(), "%Y-%m-%d").date()
            if selected_date > date.today():
                messagebox.showwarning("提示", "不能选择未来日期！")
                return
            
            # 获取项目积分
            item_scores = [round(var.get(), 1) for var in self.item_score_vars]
            total_score = self.total_score_var.get()
            
            if total_score == 0:
                if not messagebox.askyesno("确认", "总积分为0，是否继续提交？"):
                    return
            
            # 补充学生信息
            student_name = self.student_data.get("name", "")
            group_name = self.student_data.get("group", "未分配")
            
            # 保存积分记录
            success, msg = self.score_manager.save_score_record(
                self.student_manager.logger.current_user,  # 当前登录用户
                selected_date,
                self.sid,
                item_scores,
                total_score
            )
            
            if success:
                messagebox.showinfo("成功", msg)
                self.reset_score_input()
                # 更新学生总积分
                self.student_data["points"] = round(self.student_data.get("points", 0) + total_score, 1)
                self.student_manager.save_students()
                # 刷新积分记录
                self.selected_date.set(self.add_date_var.get())
                self.load_score_records()
            else:
                messagebox.showwarning("提示", msg)
                
        except Exception as e:
            messagebox.showerror("错误", f"提交失败：{str(e)}")