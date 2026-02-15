import hashlib
import xml.etree.ElementTree as ET
from xml.dom import minidom
import os
from utils.constants import USER_FILE, ROLE_LEVELS

class UserManager:
    def __init__(self, logger):
        self.logger = logger
        self.init_users()
    
    def init_users(self):
        """初始化用户文件"""
        if not os.path.exists(USER_FILE):
            root = ET.Element("users")
            system_user = ET.SubElement(root, "user")
            ET.SubElement(system_user, "username").text = "System"
            ET.SubElement(system_user, "password").text = self.sha256_encrypt("System123")
            ET.SubElement(system_user, "role").text = "SystemAdministrator"

            xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
            xml_str = '\n'.join([line for line in xml_str.split('\n') if line.strip()])
            with open(USER_FILE, 'w', encoding='utf-8') as f:
                f.write(xml_str)
    
    def sha256_encrypt(self, password):
        """SHA256加密"""
        sha256 = hashlib.sha256()
        sha256.update(password.encode('utf-8'))
        return sha256.hexdigest()
    
    def verify_user(self, username, password):
        """验证用户"""
        try:
            tree = ET.parse(USER_FILE)
            root = tree.getroot()
            for user in root.findall("user"):
                if user.find("username").text == username:
                    encrypted = self.sha256_encrypt(password)
                    if user.find("password").text == encrypted:
                        return True, user.find("role").text
            return False, ""
        except Exception as e:
            self.logger.write_log("系统", "验证用户", f"失败：{str(e)}")
            return False, ""
    
    def get_user_role(self, username):
        """获取用户角色"""
        try:
            tree = ET.parse(USER_FILE)
            for user in tree.getroot().findall("user"):
                if user.find("username").text == username:
                    return user.find("role").text
            return ""
        except Exception as e:
            self.logger.write_log("系统", "获取角色", f"失败：{str(e)}")
            return ""
    
    def register_user(self, app_username, app_password, new_username, new_password, new_role):
        """注册新用户"""
        # 验证申请人
        app_ok, app_role = self.verify_user(app_username, app_password)
        if not app_ok:
            self.logger.write_log(app_username, "注册账户", "失败：申请人信息错误")
            return False, "申请人信息错误"
        
        # 检查新用户名是否存在
        if self.get_user_role(new_username):
            self.logger.write_log(app_username, "注册账户", f"失败：用户名 {new_username} 已存在")
            return False, "用户名已存在"
        
        # 检查权限等级
        app_level = ROLE_LEVELS.get(app_role, 0)
        new_level = ROLE_LEVELS.get(new_role, 0)
        if new_level >= app_level:
            self.logger.write_log(app_username, "注册账户", f"失败：新等级 {new_role} 不低于申请人等级 {app_role}")
            return False, "新等级必须低于申请人等级"
        
        # 添加新用户
        try:
            tree = ET.parse(USER_FILE)
            root = tree.getroot()
            new_user = ET.SubElement(root, "user")
            ET.SubElement(new_user, "username").text = new_username
            ET.SubElement(new_user, "password").text = self.sha256_encrypt(new_password)
            ET.SubElement(new_user, "role").text = new_role

            xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
            xml_str = '\n'.join([line for line in xml_str.split('\n') if line.strip()])
            with open(USER_FILE, "w", encoding="utf-8") as f:
                f.write(xml_str)
            
            self.logger.write_log(app_username, "注册账户", f"成功注册新账户：{new_username}（{new_role}）")
            return True, "注册成功"
        except Exception as e:
            self.logger.write_log(app_username, "注册账户", f"失败：{str(e)}")
            return False, f"注册失败：{str(e)}"