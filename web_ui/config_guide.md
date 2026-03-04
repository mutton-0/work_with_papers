# Web UI 配置指南

## 添加多个工作目录

编辑 `web_ui/config.json`：

```json
{
  "work_directories": {
    "本地": "/Users/mut/Documents/drl_sh/work_with_paper",
    "远程电脑1": "/Volumes/RemoteServer/work_with_paper",
    "远程电脑2": "/mnt/remote_share/work_with_paper",
    "SSH挂载": "/Users/mut/remote_mount/work_with_paper"
  },
  "default_directory": "本地",
  "feishu": {
    "enabled": true,
    "open_id": "ou_58d0096798aaa99071c5ba494c10f721"
  }
}
```

## 访问远程目录的方式

### 方式1：SSH文件系统挂载（推荐）

使用SSHFS挂载远程目录到本地：

```bash
# 安装SSHFS（macOS）
brew install macfuse sshfs

# 创建挂载点
mkdir -p ~/remote_mount

# 挂载远程目录
sshfs user@remote_host:/path/to/work_with_paper ~/remote_mount

# 然后在config.json中配置
"SSH挂载": "/Users/mut/remote_mount/work_with_paper"
```

### 方式2：SMB/NFS网络共享

如果远程电脑有SMB共享：

```bash
# 在Finder中连接服务器（Cmd+K）
# smb://remote_host/share

# 挂载后路径通常是
/Volumes/share/work_with_paper
```

### 方式3：直接在远程电脑上运行

在远程电脑上启动Web UI：

```bash
# SSH登录到远程电脑
ssh user@10.12.12.61

# 进入目录
cd /path/to/work_with_paper

# 启动Web UI
bash web_ui/start.sh 8502

# 访问地址：http://10.12.12.61:8502
```

## 当前情况诊断

如果手机无法访问但电脑可以：

1. **检查网络**：
   - 手机是否连接同一WiFi？
   - 是否在10.12.12.x网段？

2. **检查防火墙**：
   ```bash
   # 查看防火墙状态（需要sudo）
   sudo /usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate

   # 允许Python入站连接
   sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /usr/bin/python3
   sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp /usr/bin/python3
   ```

3. **使用内网穿透**（如果跨网段）：
   - 使用ngrok或frp进行端口转发

## 快速测试

在手机浏览器中尝试：

```
http://10.12.12.61:8502
```

如果不行，检查：
1. 电脑和手机的IP段是否一致
2. 路由器是否启用了AP隔离

## 重启Web UI

修改配置后重启：

```bash
# 查找并杀死进程
kill $(cat web_ui/streamlit.pid)

# 重新启动
bash web_ui/start.sh
```
