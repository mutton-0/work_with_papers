# 飞书通知功能配置指南

## 快速配置

创建 `.feishu_config.json`：

```json
{
  "notification": {
    "enabled": true,
    "receive_id": "ou_YOUR_OPEN_ID",
    "receive_id_type": "open_id"
  }
}
```

## 获取open_id

使用飞书MCP工具查询：

```javascript
mcp__lark-mcp__contact_v3_user_batchGetId({
  data: {
    emails: ["your.email@company.com"]
  }
})
```

将返回的 `open_id` 填入配置文件即可。
