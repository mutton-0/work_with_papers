# 🤖 VLA论文分析平台 Web UI

基于Streamlit构建的交互式论文分析平台，提供友好的Web界面操作所有功能。

---

## ✨ 功能特点

### 1. 📄 论文分析 (task_auto)
- 输入arXiv链接或PDF URL
- 选择目标目录（task_1_vla/task_2_encoder/task_3_train_process）
- 可选参数：
  - ☑️ 对比分析 (-comp, -only-comp, -comp-deep-only)
  - ☑️ 上传飞书 (-upload)
  - 🎚️ 图片DPI调整
- 一键执行，实时查看输出

### 2. 📊 任务追踪 (task1/2/3)
- Task 1: HuggingFace VLM排行榜Top 5追踪
- Task 2: Vision Encoder架构追踪
- Task 3: 训练流程技术追踪
- 支持单个任务或全部任务执行

### 3. ☁️ 飞书上传
- 查看上传队列状态
- 批量准备文档（提取Figure、转换格式）
- 管理队列（刷新、扫描、清空）
- 显示上传进度和文档链接

### 4. 🔍 对比分析 (task_comp)
- 输入技术关键词
- 联网搜索并对比
- 生成对比文档

### 5. 📈 状态查看
- 显示各Task的论文数量和完成进度
- 查看最近分析的论文
- 快速打开HTML查看

---

## 🚀 快速开始

### 方式1：本地部署

```bash
# 1. Clone仓库
git clone https://devops.momenta.works/Momenta/parking/_git/work_with_paper
cd work_with_paper

# 2. 安装依赖
pip3 install -r web_ui/requirements.txt

# 3. 启动（默认端口8502）
bash web_ui/start.sh

# 或指定端口
bash web_ui/start.sh 8888
```

### 方式2：直接访问

如果已在服务器上部署，直接访问：
```
http://10.9.60.202:8502
```

---

## 📖 使用说明

### 论文分析流程

1. **进入「论文分析」Tab**
2. **输入PDF链接**：
   ```
   https://arxiv.org/abs/2601.02456
   https://arxiv.org/abs/2312.14238
   ```
3. **选择目标目录**：如 `task_1_vla`
4. **可选参数**：
   - ☑️ 勾选"对比分析"（如果有多个论文）
   - ☑️ 勾选"上传飞书"（自动上传）
5. **点击「开始分析」**
6. **等待完成**，查看结果

### 飞书上传流程

1. **进入「飞书上传」Tab**
2. **查看队列**：显示待上传的文档
3. **点击「执行上传」**
4. **按照提示**：
   - 打开浏览器中的HTML文件
   - 复制粘贴到飞书
   - 返回输入文档链接
5. **完成**：收到飞书通知

---

## ⚙️ 配置

### 飞书通知

编辑 `.feishu_config.json`：

```json
{
  "notification": {
    "enabled": true,
    "receive_id": "ou_YOUR_OPEN_ID",
    "receive_id_type": "open_id"
  }
}
```

或在Web UI侧边栏直接配置。

---

## 🛠️ 技术栈

- **前端框架**: Streamlit
- **后端处理**: Python + Bash脚本
- **PDF处理**: PyMuPDF
- **Markdown转换**: python-markdown
- **飞书集成**: 飞书MCP API

---

## 📁 目录结构

```
web_ui/
├── app.py              # 主应用
├── requirements.txt    # Python依赖
├── start.sh            # 启动脚本
└── README.md           # 本文档
```

---

## 🔧 开发

### 本地调试

```bash
# 启动开发模式（自动重载）
streamlit run web_ui/app.py --server.port 8502
```

### 添加新功能

编辑 `web_ui/app.py`，在对应的Tab中添加新的UI组件和逻辑。

---

## 📊 截图

（待添加实际运行截图）

---

## 🐛 故障排查

### 问题1：端口被占用

```bash
# 查找占用端口的进程
lsof -i :8502

# 杀死进程
kill -9 <PID>

# 或使用其他端口
bash web_ui/start.sh 8888
```

### 问题2：依赖安装失败

```bash
# 使用国内镜像
pip3 install -r web_ui/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题3：无法外部访问

确保：
1. 使用 `--server.address 0.0.0.0`
2. 防火墙开放对应端口
3. 使用正确的IP地址

---

## 📝 更新日志

### v1.0 (2026-03-04)
- ✅ 初始版本
- ✅ 论文分析功能
- ✅ 飞书上传集成
- ✅ 任务追踪
- ✅ 状态查看

---

**维护者**: Claude Code
**最后更新**: 2026-03-04
