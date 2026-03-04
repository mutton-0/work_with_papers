#!/usr/bin/env python3
"""
feishu_api.py
飞书API集成（直接调用REST API，不依赖MCP）

功能：
- 上传Markdown到飞书
- 添加文档权限
- 发送消息通知
"""

import requests
import json
import os


class FeishuAPI:
    def __init__(self, app_id=None, app_secret=None):
        """
        初始化飞书API客户端

        Args:
            app_id: 飞书应用ID
            app_secret: 飞书应用密钥
        """
        self.app_id = app_id or os.getenv("FEISHU_APP_ID")
        self.app_secret = app_secret or os.getenv("FEISHU_APP_SECRET")
        self.tenant_access_token = None

        if self.app_id and self.app_secret:
            self._get_tenant_access_token()

    def _get_tenant_access_token(self):
        """获取tenant_access_token"""
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"

        payload = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }

        response = requests.post(url, json=payload)
        result = response.json()

        if result.get("code") == 0:
            self.tenant_access_token = result["tenant_access_token"]
            return True
        else:
            print(f"获取token失败: {result}")
            return False

    def import_markdown(self, file_name, markdown_content):
        """
        导入Markdown到飞书

        Args:
            file_name: 文件名
            markdown_content: Markdown内容

        Returns:
            文档URL或None
        """
        if not self.tenant_access_token:
            return {"success": False, "error": "未授权"}

        url = "https://open.feishu.cn/open-apis/docx/v1/documents/import"

        headers = {
            "Authorization": f"Bearer {self.tenant_access_token}",
            "Content-Type": "application/json"
        }

        payload = {
            "file_name": file_name,
            "markdown": markdown_content
        }

        try:
            response = requests.post(url, headers=headers, json=payload)
            result = response.json()

            if result.get("code") == 0:
                doc_token = result["data"]["token"]
                doc_url = f"https://my.feishu.cn/docx/{doc_token}"

                return {
                    "success": True,
                    "url": doc_url,
                    "token": doc_token
                }
            else:
                return {
                    "success": False,
                    "error": result.get("msg", "未知错误")
                }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def add_permission(self, doc_token, member_id, perm="full_access"):
        """
        添加文档权限

        Args:
            doc_token: 文档token
            member_id: 用户open_id
            perm: 权限类型（view/edit/full_access）
        """
        if not self.tenant_access_token:
            return False

        url = f"https://open.feishu.cn/open-apis/drive/v1/permissions/{doc_token}/members"

        headers = {
            "Authorization": f"Bearer {self.tenant_access_token}",
            "Content-Type": "application/json"
        }

        payload = {
            "member_type": "openid",
            "member_id": member_id,
            "perm": perm
        }

        params = {"type": "docx"}

        try:
            response = requests.post(url, headers=headers, json=payload, params=params)
            result = response.json()

            return result.get("code") == 0

        except Exception as e:
            print(f"添加权限失败: {e}")
            return False

    def send_message(self, receive_id, title, content_md, doc_url=None):
        """
        发送消息卡片

        Args:
            receive_id: 接收者open_id
            title: 消息标题
            content_md: 消息内容（Markdown）
            doc_url: 文档链接（可选）
        """
        if not self.tenant_access_token:
            return False

        url = "https://open.feishu.cn/open-apis/im/v1/messages"

        headers = {
            "Authorization": f"Bearer {self.tenant_access_token}",
            "Content-Type": "application/json"
        }

        # 构建消息卡片
        card_content = {
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {"tag": "plain_text", "content": title},
                "template": "green"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": content_md
                    }
                }
            ]
        }

        # 如果有文档链接，添加按钮
        if doc_url:
            card_content["elements"].append({
                "tag": "action",
                "actions": [{
                    "tag": "button",
                    "text": {"tag": "plain_text", "content": "查看文档"},
                    "type": "default",
                    "url": doc_url
                }]
            })

        payload = {
            "receive_id": receive_id,
            "msg_type": "interactive",
            "content": json.dumps(card_content, ensure_ascii=False)
        }

        params = {"receive_id_type": "open_id"}

        try:
            response = requests.post(url, headers=headers, json=payload, params=params)
            result = response.json()

            return result.get("code") == 0

        except Exception as e:
            print(f"发送消息失败: {e}")
            return False


# 单例模式
_feishu_client = None


def get_feishu_client():
    """获取飞书API客户端（单例）"""
    global _feishu_client

    if _feishu_client is None:
        # 从环境变量或配置文件读取
        config_file = os.path.join(os.path.dirname(__file__), "config.json")

        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                app_id = config.get("feishu", {}).get("app_id")
                app_secret = config.get("feishu", {}).get("app_secret")
        else:
            app_id = None
            app_secret = None

        _feishu_client = FeishuAPI(app_id, app_secret)

    return _feishu_client
