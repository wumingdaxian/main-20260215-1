# 数据文件路径
STUDENT_DATA_FILE = "class_points.json"
USER_FILE = "users.xml"

# 日志配置
LOG_DIR = "log"
LOG_MAX_SIZE = 256 * 1024  # 256KB
LOG_FILE_PREFIX = "system_log_"

# 小组配置
GROUP_DIR = "group"
GROUP_META_FILE = f"{GROUP_DIR}/groups_meta.json"
MAX_GROUPS_DISPLAY = 9     # 界面默认显示9个小组，超出需通过菜单查看

# 积分配置
SCORE_DIR = "score"
SCORE_ITEM_META_FILE = "score_items.json"  # 项目栏配置文件
DEFAULT_SCORE_ITEMS = ["", "", "", "", "", "", "", "", "", "", "", "其他"]  # 12个默认项目（最后一个固定）

# 权限等级
ROLE_LEVELS = {
    "SystemAdministrator": 4,
    "Admin": 3,
    "User": 2,
    "Guest": 1
}