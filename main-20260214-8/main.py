import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os
import uuid
from datetime import datetime, date

# 导入自定义模块
from utils.logger import Logger
from utils.constants import MAX_GROUPS_DISPLAY
from managers.user_manager import UserManager
from managers.group_manager import GroupManager
from managers.student_manager import StudentManager
from managers.score_manager import ScoreManager
from dialogs.student_detail import StudentDetailDialog
from dialogs.item_editor import ItemEditorDialog

class ClassPointsSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("班级积分管理系统")
        self.root.geometry("1200x700")
        self.root.resizable(True, True)

        # 初始化核心组件
        self.logger = Logger()
        self.user_manager = UserManager(self.logger)
        self.score_manager = ScoreManager(self.logger)
        
        # 初始化管理器（解决循环依赖）
        self.student_manager = StudentManager(self.logger, None)
        self.group_manager = GroupManager(self.logger, self.student_manager)
        self.student_manager.group_manager = self.group_manager
        
        # 初始化变量
        self.current_user = "未知用户"
        self.current_role = "Guest"
        self.group_buttons = []
        self.current_group = tk.StringVar(value="未分组人员")

        # 创建菜单栏
        self.create_menu()
        
        # 显示初始选择界面
        self.show_main_choice_interface()

    # ===================== 菜单栏创建 =====================
    def create_menu(self):
        """创建顶部菜单栏"""
        menubar = tk.Menu(self.root)
        
        # 1. 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="退出系统", command=self.exit_system)
        menubar.add_cascade(label="文件", menu=file_menu)
        
        # 2. 查看菜单
        view_menu = tk.Menu(menubar, tearoff=0)
        
        # 小组子菜单
        group_menu = tk.Menu(view_menu, tearoff=0)
        group_menu.add_command(label="查看所有小组", command=lambda: self.group_manager.show_all_groups(self.root))
        view_menu.add_cascade(label="小组", menu=group_menu)
        
        # 项目栏子菜单
        item_menu = tk.Menu(view_menu, tearoff=0)
        item_menu.add_command(label="查看所有项目栏", command=lambda: self.score_manager.show_all_score_items(self.root))
        item_menu.add_command(label="编辑项目栏配置", command=self.edit_score_items)
        view_menu.add_cascade(label="项目栏", menu=item_menu)
        
        menubar.add_cascade(label="查看", menu=view_menu)
        
        # 3. 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="关于系统", command=self.show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)
        
        # 设置菜单栏
        self.root.config(menu=menubar)
    
    def edit_score_items(self):
        """编辑积分项目栏配置"""
        from dialogs.item_editor import ItemEditorDialog
        dialog = ItemEditorDialog(self.root, "积分项目栏配置", self.score_manager)
        self.root.wait_window(dialog.top)
        # 刷新界面
        if hasattr(self, 'tree'):
            self.refresh_student(self.current_group.get())
    
    def show_about(self):
        """显示关于信息"""
        about_text = """班级积分管理系统 v2.0
功能特性：
1. 支持日期化积分记录（不可选未来日期）
2. 可扩展小组数量（超过9个可通过菜单查看）
3. 自定义积分项目栏（默认12项，最后一项固定为"其他"）
4. 点击姓名查看/编辑学生详细信息
5. 积分记录统一存储在score文件夹的JSON文件中
"""
        messagebox.showinfo("关于系统", about_text)
    
    def exit_system(self):
        """退出系统"""
        if messagebox.askyesno("确认退出", "确定要退出系统吗？"):
            self.root.quit()

    # ===================== 登录/注册界面 =====================
    def show_main_choice_interface(self):
        """显示初始选择界面"""
        for widget in self.root.winfo_children():
            if widget != self.root.nametowidget(self.root['menu']):
                widget.destroy()

        f = ttk.Frame(self.root, padding="80")
        f.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        ttk.Label(f, text="班级积分管理系统 v2.0", font=("Arial",18,"bold")).grid(row=0,column=0,columnspan=2,pady=30)
        ttk.Button(f, text="登录系统", width=20, command=self.show_login_interface).grid(row=1,column=0,columnspan=2,pady=10)
        ttk.Button(f, text="注册账户", width=20, command=self.show_register_interface).grid(row=2,column=0,columnspan=2,pady=10)

    def show_login_interface(self):
        """显示登录界面"""
        for widget in self.root.winfo_children():
            if widget != self.root.nametowidget(self.root['menu']):
                widget.destroy()

        f = ttk.Frame(self.root, padding="50")
        f.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        ttk.Label(f, text="系统登录", font=("Arial",16,"bold")).grid(row=0,column=0,columnspan=2,pady=20)

        ttk.Label(f, text="用户名：").grid(row=1,column=0,sticky=tk.W,pady=10)
        self.login_user = tk.StringVar()
        ttk.Entry(f, textvariable=self.login_user, width=25).grid(row=1,column=1,pady=10)

        ttk.Label(f, text="密码：").grid(row=2,column=0,sticky=tk.W,pady=10)
        self.login_pwd = tk.StringVar()
        self.show_pwd = tk.BooleanVar(value=False)
        pf = ttk.Frame(f)
        pf.grid(row=2,column=1,pady=10)
        self.pwd_entry = ttk.Entry(pf, textvariable=self.login_pwd, show="*", width=22)
        self.pwd_entry.pack(side=tk.LEFT)
        ttk.Checkbutton(pf, text="显示", variable=self.show_pwd, command=self.toggle_pwd).pack(side=tk.LEFT,padx=5)

        bf = ttk.Frame(f)
        bf.grid(row=3,column=0,columnspan=2,pady=20)
        ttk.Button(bf, text="登录", width=10, command=self.login).pack(side=tk.LEFT,padx=5)
        ttk.Button(bf, text="返回", width=10, command=self.show_main_choice_interface).pack(side=tk.LEFT,padx=5)

    def toggle_pwd(self):
        """切换密码显示/隐藏"""
        self.pwd_entry.config(show="" if self.show_pwd.get() else "*")

    def show_register_interface(self):
        """显示注册界面"""
        for widget in self.root.winfo_children():
            if widget != self.root.nametowidget(self.root['menu']):
                widget.destroy()

        f = ttk.Frame(self.root, padding="40")
        f.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        ttk.Label(f, text="账户注册", font=("Arial",16,"bold")).grid(row=0,column=0,columnspan=2,pady=20)

        ttk.Label(f, text="=== 申请人信息 ===", font=("",10,"bold")).grid(row=1,column=0,columnspan=2,pady=8)
        ttk.Label(f, text="申请人用户名：").grid(row=2,column=0,sticky=tk.W,pady=5)
        self.app_user = tk.StringVar()
        ttk.Entry(f, textvariable=self.app_user, width=25).grid(row=2,column=1,pady=5)

        ttk.Label(f, text="申请人密码：").grid(row=3,column=0,sticky=tk.W,pady=5)
        self.app_pwd = tk.StringVar()
        self.app_show = tk.BooleanVar(value=False)
        af = ttk.Frame(f)
        af.grid(row=3,column=1,pady=5)
        self.app_pwd_entry = ttk.Entry(af, textvariable=self.app_pwd, show="*", width=22)
        self.app_pwd_entry.pack(side=tk.LEFT)
        ttk.Checkbutton(af, text="显示", variable=self.app_show,
                        command=lambda: self.app_pwd_entry.config(show="" if self.app_show.get() else "*")).pack(side=tk.LEFT,padx=5)

        ttk.Label(f, text="=== 新账户信息 ===", font=("",10,"bold")).grid(row=4,column=0,columnspan=2,pady=8)
        ttk.Label(f, text="新用户名：").grid(row=5,column=0,sticky=tk.W,pady=5)
        self.new_user = tk.StringVar()
        ttk.Entry(f, textvariable=self.new_user, width=25).grid(row=5,column=1,pady=5)

        ttk.Label(f, text="新密码：").grid(row=6,column=0,sticky=tk.W,pady=5)
        self.new_pwd = tk.StringVar()
        self.new_show = tk.BooleanVar(value=False)
        nf = ttk.Frame(f)
        nf.grid(row=6,column=1,pady=5)
        self.new_pwd_entry = ttk.Entry(nf, textvariable=self.new_pwd, show="*", width=22)
        self.new_pwd_entry.pack(side=tk.LEFT)
        ttk.Checkbutton(nf, text="显示", variable=self.new_show,
                        command=lambda: self.new_pwd_entry.config(show="" if self.new_show.get() else "*")).pack(side=tk.LEFT,padx=5)

        ttk.Label(f, text="账户等级：").grid(row=7,column=0,sticky=tk.W,pady=5)
        self.role_var = tk.StringVar()
        cb = ttk.Combobox(f, textvariable=self.role_var, state="readonly", width=23)
        cb['values'] = ["SystemAdministrator","Admin","User","Guest"]
        cb.grid(row=7,column=1,pady=5)
        cb.current(3)

        bf = ttk.Frame(f)
        bf.grid(row=8,column=0,columnspan=2,pady=20)
        ttk.Button(bf, text="注册", width=10, command=self.register).pack(side=tk.LEFT,padx=5)
        ttk.Button(bf, text="返回", width=10, command=self.show_main_choice_interface).pack(side=tk.LEFT,padx=5)

    def login(self):
        """处理登录"""
        u = self.login_user.get().strip()
        p = self.login_pwd.get().strip()
        if not u or not p:
            messagebox.showwarning("提示","用户名密码不能为空")
            return
        ok, role = self.user_manager.verify_user(u,p)
        if ok:
            # 更新当前用户信息
            self.current_user = u
            self.current_role = role
            # 记录登录日志
            self.logger.write_log(u, "登录系统", f"登录成功，角色：{role}")
            self.show_main_interface(u, role)
        else:
            self.logger.write_log(u, "登录系统", "登录失败：用户名或密码错误")
            messagebox.showerror("错误","用户名或密码错误")

    def register(self):
        """处理注册"""
        app_u = self.app_user.get().strip()
        app_p = self.app_pwd.get().strip()
        new_u = self.new_user.get().strip()
        new_p = self.new_pwd.get().strip()
        new_r = self.role_var.get().strip()

        if not all([app_u,app_p,new_u,new_p,new_r]):
            messagebox.showwarning("提示","信息不能为空")
            return

        # 调用用户管理器注册
        success, msg = self.user_manager.register_user(app_u, app_p, new_u, new_p, new_r)
        if success:
            messagebox.showinfo("成功", msg)
            self.show_login_interface()
        else:
            messagebox.showerror("错误", msg)

    # ===================== 主界面 =====================
    def show_main_interface(self, username, role):
        """显示系统主界面"""
        for widget in self.root.winfo_children():
            if widget != self.root.nametowidget(self.root['menu']):
                widget.destroy()

        # 1. 顶部状态栏
        self.status_label = ttk.Label(
            self.root, 
            text=f"当前用户：{username} | 等级：{role} | 当前小组：{self.current_group.get()}",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_label.pack(fill=tk.X, padx=5, pady=2)

        # 2. 左侧小组按钮区
        left_frame = ttk.Frame(self.root, width=200)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        # 小组标题
        ttk.Label(left_frame, text="小组管理", font=("",12,"bold")).pack(pady=10)

        # 未分组按钮
        ttk.Button(
            left_frame, 
            text="未分组人员", 
            width=15,
            command=lambda: self.select_group("未分组人员")
        ).pack(pady=3)

        # 小组按钮（默认显示MAX_GROUPS_DISPLAY个，超出需通过菜单查看）
        group_btn_frame = ttk.Frame(left_frame)
        group_btn_frame.pack(pady=5, fill=tk.X)
        self.group_buttons = []
        for i in range(MAX_GROUPS_DISPLAY):
            btn = ttk.Button(group_btn_frame, text="", width=15)
            btn.pack(pady=2)
            self.group_buttons.append(btn)

        # 小组操作按钮
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        ttk.Button(left_frame, text="创建小组", width=15, command=lambda: self.group_manager.create_group(self.root, username)).pack(pady=3)
        ttk.Button(left_frame, text="编辑小组", width=15, command=lambda: self.group_manager.edit_group(self.root, username)).pack(pady=3)
        ttk.Button(left_frame, text="删除小组", width=15, command=lambda: self.group_manager.delete_group(username)).pack(pady=3)

        # 3. 右侧主操作区
        main_frame = ttk.Frame(self.root)
        main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 操作按钮区
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(btn_frame, text="添加学生", command=self.add_stu).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="删除学生", command=self.del_stu).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="刷新列表", command=lambda: self.refresh_student(self.current_group.get())).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="导出数据", command=self.export_data).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="导入数据", command=self.import_data).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="积分统计", command=self.show_stats).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="退出登录", command=self.show_main_choice_interface).pack(side=tk.RIGHT, padx=2)

        # 学生列表树状视图（只显示姓名+各项目积分+总计）
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        # 滚动条
        scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)

        # 构建表格列：姓名 + 各项目栏 + 总计
        score_items = self.score_manager.score_items
        columns = ["姓名"] + [item if item else f"项目{i+1}" for i, item in enumerate(score_items)] + ["总计"]
        
        # 树状表格
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        # 配置滚动条
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        # 设置表头和列宽
        for i, col in enumerate(columns):
            self.tree.heading(col, text=col)
            if col == "姓名":
                self.tree.column(col, width=100)
            elif col == "总计":
                self.tree.column(col, width=80)
            else:
                self.tree.column(col, width=70)

        # 绑定点击事件（查看学生详情）
        self.tree.bind('<Double-1>', self.on_student_click)
        self.tree.bind('<Button-3>', self.on_student_right_click)  # 右键菜单

        self.tree.pack(fill=tk.BOTH, expand=True)

        # 更新小组按钮和学生列表
        self.update_group_buttons()
        self.refresh_student(self.current_group.get())

    # ===================== 学生列表交互 =====================
    def on_student_click(self, event):
        """点击学生姓名查看详情"""
        sel = self.tree.selection()
        if not sel:
            return
        
        try:
            # 获取选中项数据
            item_data = self.tree.item(sel[0])["values"]
            # 从学生数据中查找sid（通过姓名匹配，实际项目建议用唯一标识）
            student_sid = None
            for sid, info in self.student_manager.students.items():
                if info["name"] == item_data[0]:
                    student_sid = sid
                    break
            
            if student_sid:
                # 打开学生详情对话框
                dialog = StudentDetailDialog(
                    self.root,
                    f"学生详情 - {item_data[0]}",
                    self.student_manager.students[student_sid],
                    self.score_manager,
                    self.student_manager,
                    self.group_manager
                )
                self.root.wait_window(dialog.top)
                # 刷新列表
                self.refresh_student(self.current_group.get())
        except Exception as e:
            messagebox.showerror("错误", f"打开详情失败：{str(e)}")
    
    def on_student_right_click(self, event):
        """右键菜单"""
        try:
            sel = self.tree.identify_row(event.y)
            if sel:
                self.tree.selection_set(sel)
                # 创建右键菜单
                menu = tk.Menu(self.root, tearoff=0)
                menu.add_command(label="查看/编辑详情", command=self.on_student_click)
                menu.add_command(label="删除学生", command=self.del_stu)
                menu.post(event.x_root, event.y_root)
        except:
            pass

    # ===================== 小组按钮管理 =====================
    def update_group_buttons(self):
        """更新小组按钮显示"""
        groups = self.group_manager.load_groups()
        for i in range(MAX_GROUPS_DISPLAY):
            txt = groups[i] if i < len(groups) else ""
            self.group_buttons[i].config(text=txt)
            # 绑定点击事件
            if txt:
                self.group_buttons[i].config(command=lambda g=txt: self.select_group(g))
            else:
                self.group_buttons[i].config(command=lambda: None)

    def select_group(self, g):
        """选择小组"""
        if not g:
            return
        self.current_group.set(g)
        self.status_label.config(text=f"当前用户：{self.current_user} | 等级：{self.current_role} | 当前小组：{g}")
        self.logger.write_log(self.current_user, "选择小组", f"选中小组：{g}")
        
        # 刷新学生列表
        self.refresh_student(g)

    # ===================== 学生列表管理 =====================
    def refresh_student(self, filter_group=None):
        """刷新学生列表（只显示姓名+各项目积分+总计）"""
        # 清空现有数据
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        # 获取今日积分汇总
        today = date.today()
        success, daily_scores = self.score_manager.get_daily_total_scores(today)
        
        # 筛选并显示学生
        for sid, info in self.student_manager.students.items():
            group = info.get("group", "未分配")
            # 筛选逻辑
            if filter_group:
                if filter_group == "未分组人员":
                    if group != "未分配":
                        continue
                else:
                    if group != filter_group:
                        continue
            
            # 准备行数据
            row_data = [info["name"]]
            
            # 获取该学生今日各项目积分
            item_scores = daily_scores.get(sid, {}).get("item_scores", [0]*len(self.score_manager.score_items))
            # 补充空项目
            while len(item_scores) < len(self.score_manager.score_items):
                item_scores.append(0)
            
            # 添加各项目积分
            row_data += [str(round(score, 1)) for score in item_scores]
            
            # 添加总计
            total_score = daily_scores.get(sid, {}).get("total_score", 0)
            row_data.append(str(round(total_score, 1)))
            
            # 插入到表格
            self.tree.insert("","end",values=row_data, tags=(sid,))

    # ===================== 添加学生界面 =====================
    def add_stu(self):
        """打开添加学生的窗口"""
        # 创建新窗口
        add_window = tk.Toplevel(self.root)
        add_window.title("添加学生")
        add_window.geometry("450x350")
        add_window.transient(self.root)
        add_window.grab_set()

        # 创建表单框架
        form_frame = ttk.Frame(add_window, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)

        # 1. 姓名（必填）
        ttk.Label(form_frame, text="姓名 *：", font=("", 10)).grid(row=0, column=0, sticky=tk.W, pady=8)
        name_var = tk.StringVar()
        name_entry = ttk.Entry(form_frame, textvariable=name_var, width=30)
        name_entry.grid(row=0, column=1, pady=8)

        # 2. 学号（必填）
        ttk.Label(form_frame, text="学号 *：", font=("", 10)).grid(row=1, column=0, sticky=tk.W, pady=8)
        sid_var = tk.StringVar()
        sid_entry = ttk.Entry(form_frame, textvariable=sid_var, width=30)
        sid_entry.grid(row=1, column=1, pady=8)

        # 3. 组别
        ttk.Label(form_frame, text="组别：", font=("", 10)).grid(row=2, column=0, sticky=tk.W, pady=8)
        group_var = tk.StringVar(value="未分配")
        # 获取所有小组 + 未分配选项
        groups = self.group_manager.load_groups()
        group_options = ["未分配"] + groups
        group_combobox = ttk.Combobox(form_frame, textvariable=group_var, values=group_options, state="readonly", width=28)
        group_combobox.grid(row=2, column=1, pady=8)
        group_combobox.current(0)

        # 4. UUID
        ttk.Label(form_frame, text="UUID：", font=("", 10)).grid(row=3, column=0, sticky=tk.W, pady=8)
        uuid_var = tk.StringVar()
        uuid_entry = ttk.Entry(form_frame, textvariable=uuid_var, width=30)
        uuid_entry.grid(row=3, column=1, pady=8)
        # 生成UUID按钮
        def generate_uuid():
            uuid_var.set(str(uuid.uuid4()))
        ttk.Button(form_frame, text="生成UUID", command=generate_uuid, width=10).grid(row=3, column=2, padx=5)

        # 5. 备注
        ttk.Label(form_frame, text="备注：", font=("", 10)).grid(row=4, column=0, sticky=tk.NW, pady=8)
        remark_text = tk.Text(form_frame, width=28, height=5)
        remark_text.grid(row=4, column=1, pady=8)

        # 提交按钮
        def submit_student():
            """提交学生信息"""
            # 获取输入值
            name = name_var.get().strip()
            sid = sid_var.get().strip()
            group = group_var.get().strip()
            user_uuid = uuid_var.get().strip()
            remark = remark_text.get("1.0", tk.END).strip()

            # 必填项校验
            if not name:
                messagebox.showwarning("提示", "姓名不能为空！")
                name_entry.focus()
                return
            if not sid:
                messagebox.showwarning("提示", "学号不能为空！")
                sid_entry.focus()
                return

            # 调用学生管理器添加学生
            success, msg = self.student_manager.add_student(
                self.current_user, name, sid, group, user_uuid, remark
            )
            if success:
                messagebox.showinfo("成功", msg)
                add_window.destroy()
                self.refresh_student(self.current_group.get())
            else:
                messagebox.showwarning("提示", msg)

        # 按钮框架
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=5, column=0, columnspan=3, pady=15)
        ttk.Button(btn_frame, text="提交", command=submit_student, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=add_window.destroy, width=12).pack(side=tk.LEFT, padx=5)

    # ===================== 学生操作 =====================
    def del_stu(self):
        """删除学生"""
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("提示","请先选择学生")
            return
        
        try:
            item_data = self.tree.item(sel[0])["values"]
            student_name = item_data[0]
            
            # 查找对应的sid
            student_sid = None
            for sid, info in self.student_manager.students.items():
                if info["name"] == student_name:
                    student_sid = sid
                    break
            
            if not student_sid:
                messagebox.showwarning("提示", "未找到该学生的详细信息！")
                return
            
            # 确认删除
            if not messagebox.askyesno("确认删除", f"确定要删除学生【{student_name}（{student_sid}）】吗？"):
                self.logger.write_log(self.current_user, "删除学生", f"取消删除：{student_name}（{student_sid}）")
                return
            
            # 调用学生管理器删除学生
            success, msg = self.student_manager.delete_student(self.current_user, student_sid)
            if success:
                messagebox.showinfo("成功", msg)
                self.refresh_student(self.current_group.get())
            else:
                messagebox.showerror("错误", msg)
        except Exception as e:
            self.logger.write_log(self.current_user, "删除学生", f"失败：{str(e)}")
            messagebox.showerror("错误", f"删除学生失败：{str(e)}")

    def export_data(self):
        """导出学生数据"""
        success, msg = self.student_manager.export_to_txt(self.current_user)
        if success:
            messagebox.showinfo("成功", msg)
        else:
            messagebox.showwarning("提示", msg)

    def import_data(self):
        """导入学生数据"""
        success, msg = self.student_manager.import_from_txt(self.current_user)
        if success:
            # 刷新小组按钮和学生列表
            self.update_group_buttons()
            self.refresh_student(self.current_group.get())
            messagebox.showinfo("成功", msg)
        else:
            messagebox.showwarning("提示", msg)

    def show_stats(self):
        """显示积分统计"""
        success, msg = self.student_manager.get_stats(self.current_group.get())
        if success:
            messagebox.showinfo("积分统计", msg)
        else:
            messagebox.showwarning("提示", msg)

# ===================== 程序入口 =====================
if __name__ == "__main__":
    root = tk.Tk()
    app = ClassPointsSystem(root)
    root.mainloop()