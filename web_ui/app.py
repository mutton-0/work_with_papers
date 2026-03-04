#!/usr/bin/env python3
"""
VLA论文分析平台 Web UI
基于Streamlit构建，提供友好的交互界面

运行：
    streamlit run web_ui/app.py --server.port 8502
"""

import streamlit as st
import subprocess
import os
import json
import sys
from pathlib import Path
from datetime import datetime

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

# 导入飞书API
try:
    from feishu_api import get_feishu_client
except ImportError:
    get_feishu_client = None

# 设置页面配置
st.set_page_config(
    page_title="📚 VLA论文分析平台",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 加载配置
def load_config():
    config_file = Path(__file__).parent / "config.json"
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "work_directories": {
            "本地": "/Users/mut/Documents/drl_sh/work_with_paper"
        },
        "default_directory": "本地"
    }

config = load_config()

# 初始化session state
if 'claude_conversation' not in st.session_state:
    st.session_state.claude_conversation = []
if 'task_running' not in st.session_state:
    st.session_state.task_running = False

# 标题
st.title("🤖 VLA论文分析平台")
st.markdown("欢迎使用VLA与Encoder前沿进展追踪工具！本工具可自动下载论文、生成分析、提取Figure并上传到飞书。")

# 侧边栏
with st.sidebar:
    st.header("⚙️ 配置")

    # 从配置文件读取工作目录列表
    work_dirs = config.get("work_directories", {})
    dir_names = list(work_dirs.keys()) + ["自定义"]

    # 选择工作目录
    default_idx = 0
    if config.get("default_directory") in dir_names:
        default_idx = dir_names.index(config["default_directory"])

    dir_choice = st.selectbox(
        "选择工作目录",
        dir_names,
        index=default_idx,
        help="选择要操作的目录（可在config.json中添加）"
    )

    if dir_choice == "自定义":
        work_dir = st.text_input(
            "输入工作目录路径",
            value="",
            placeholder="/path/to/work_with_paper",
            help="完整的绝对路径"
        )
    else:
        work_dir = work_dirs[dir_choice]
        st.info(f"📁 {work_dir}")

    # 检查目录是否存在
    if work_dir and os.path.exists(work_dir):
        st.success("✅ 目录可访问")
    elif work_dir:
        st.warning("⚠️ 目录不存在或无法访问")
        st.caption("提示：如果是远程目录，确保已挂载或有访问权限")

    st.markdown("---")

    # 飞书配置
    st.subheader("📤 飞书配置")
    feishu_enabled = st.checkbox("启用飞书通知", value=True)

    if feishu_enabled:
        open_id = st.text_input(
            "Open ID",
            value="ou_58d0096798aaa99071c5ba494c10f721",
            help="你的飞书Open ID"
        )

    st.markdown("---")

    # Debug模式（实时显示，不刷新页面）
    st.subheader("🐛 Debug模式")
    show_debug = st.checkbox(
        "显示Claude对话",
        value=False,
        help="实时显示Claude对话，不影响当前任务",
        key="debug_mode_checkbox"
    )

    # Debug对话框（固定在侧边栏）
    if show_debug and st.session_state.claude_conversation:
        with st.expander("💬 Claude对话", expanded=True):
            # 创建滚动容器
            conv_container = st.container()

            with conv_container:
                for msg in st.session_state.claude_conversation[-10:]:  # 最近10条
                    if msg["role"] == "user":
                        st.markdown(f"**👤 You**: `{msg['content']}`")
                    else:
                        st.markdown(f"**🤖 Claude**:")
                        with st.container():
                            st.text(msg['content'][:200] + "..." if len(msg['content']) > 200 else msg['content'])
                    st.markdown("---")

            # 清空按钮
            if st.button("🗑️ 清空对话", key="clear_conv"):
                st.session_state.claude_conversation = []
                st.rerun()

# 主界面 - Tabs
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📄 论文分析 (task_auto)",
    "📊 任务追踪 (task1/2/3)",
    "🔍 智能搜索 (search)",
    "☁️ 飞书上传",
    "📊 对比分析 (task_comp)",
    "💬 Claude对话",
    "📈 状态查看"
])

# ================================
# Tab 1: task_auto
# ================================
with tab1:
    st.header("📄 论文分析 (task_auto)")
    st.markdown("输入arXiv链接或PDF URL，自动下载、提取Figure、生成分析。")

    col1, col2 = st.columns([2, 1])

    with col1:
        # 输入链接
        links_input = st.text_area(
            "📎 PDF链接（支持多个，每行一个）",
            height=150,
            placeholder="https://arxiv.org/abs/2601.02456\nhttps://arxiv.org/abs/2312.14238\n...",
            help="支持arXiv链接或直接PDF URL"
        )

    with col2:
        # 目标目录
        target_dir = st.selectbox(
            "🎯 目标目录",
            ["task_1_vla", "task_2_encoder", "task_3_train_process", "自定义"],
            help="选择论文保存的目录"
        )

        if target_dir == "自定义":
            target_dir = st.text_input("输入自定义目录名称")

    st.markdown("---")

    # 可选参数
    st.subheader("⚙️ 可选参数")

    col_opt1, col_opt2, col_opt3 = st.columns(3)

    with col_opt1:
        enable_comp = st.checkbox(
            "📊 对比分析 (-comp)",
            help="生成横向对比文档"
        )

        if enable_comp:
            comp_mode = st.radio(
                "对比模式",
                ["完整分析+对比", "快速对比", "深度对比"],
                help="选择对比深度"
            )

    with col_opt2:
        enable_upload = st.checkbox(
            "☁️ 上传飞书 (-upload)",
            help="完成后自动上传到飞书"
        )

    with col_opt3:
        dpi = st.slider(
            "图片DPI",
            min_value=100,
            max_value=300,
            value=200,
            step=50,
            help="截图分辨率"
        )

    st.markdown("---")

    # 执行按钮
    if st.button("🚀 开始分析", type="primary", use_container_width=True):
        if not links_input.strip():
            st.error("请输入至少一个PDF链接")
        else:
            # 解析链接
            links = [link.strip() for link in links_input.split('\n') if link.strip()]

            # 构建命令（用引号包裹链接列表）
            links_str = ','.join(links)
            cmd = f'bash scripts/run_task_auto_simple.sh -link "{links_str}" -dir {target_dir}'

            # 添加参数
            if enable_comp:
                if comp_mode == "快速对比":
                    cmd += " -only-comp"
                elif comp_mode == "深度对比":
                    cmd += " -comp-deep-only"
                else:
                    cmd += " -comp"

            if enable_upload:
                cmd += " -upload"

            # 显示命令
            st.code(cmd, language="bash")

            # 执行
            with st.spinner("正在处理..."):
                try:
                    result = subprocess.run(
                        cmd,
                        shell=True,
                        cwd=work_dir,
                        capture_output=True,
                        text=True,
                        timeout=3600
                    )

                    if result.returncode == 0:
                        st.success("✅ 分析完成！")
                        st.text_area("执行输出", result.stdout, height=300)
                    else:
                        st.error("❌ 执行失败")
                        st.text_area("错误信息", result.stderr, height=300)

                except subprocess.TimeoutExpired:
                    st.error("⏱️ 执行超时（超过1小时）")
                except Exception as e:
                    st.error(f"❌ 执行错误: {e}")

# ================================
# Tab 2: 任务追踪
# ================================
with tab2:
    st.header("📊 任务追踪")

    col_task1, col_task2, col_task3 = st.columns(3)

    with col_task1:
        st.subheader("Task 1: VLA追踪")
        st.markdown("追踪HuggingFace VLM排行榜Top 5模型")

        if st.button("🚀 执行Task 1", use_container_width=True):
            with st.spinner("正在执行Task 1..."):
                result = subprocess.run(
                    "bash run.sh task1",
                    shell=True,
                    cwd=work_dir,
                    capture_output=True,
                    text=True,
                    timeout=3600
                )

                if result.returncode == 0:
                    st.success("✅ Task 1完成")
                    with st.expander("查看输出"):
                        st.text(result.stdout)
                else:
                    st.error("❌ 执行失败")
                    st.text(result.stderr)

    with col_task2:
        st.subheader("Task 2: Encoder追踪")
        st.markdown("追踪主流Vision Encoder进展")

        if st.button("🚀 执行Task 2", use_container_width=True):
            with st.spinner("正在执行Task 2..."):
                result = subprocess.run(
                    "bash run.sh task2",
                    shell=True,
                    cwd=work_dir,
                    capture_output=True,
                    text=True,
                    timeout=3600
                )

                if result.returncode == 0:
                    st.success("✅ Task 2完成")
                    with st.expander("查看输出"):
                        st.text(result.stdout)
                else:
                    st.error("❌ 执行失败")
                    st.text(result.stderr)

    with col_task3:
        st.subheader("Task 3: 训练流程追踪")
        st.markdown("追踪大规模训练技术")

        if st.button("🚀 执行Task 3", use_container_width=True):
            with st.spinner("正在执行Task 3..."):
                result = subprocess.run(
                    "bash run.sh task3",
                    shell=True,
                    cwd=work_dir,
                    capture_output=True,
                    text=True,
                    timeout=3600
                )

                if result.returncode == 0:
                    st.success("✅ Task 3完成")
                    with st.expander("查看输出"):
                        st.text(result.stdout)
                else:
                    st.error("❌ 执行失败")
                    st.text(result.stderr)

    st.markdown("---")

    # 执行全部
    if st.button("🔥 执行所有任务", type="primary", use_container_width=True):
        with st.spinner("正在执行所有任务..."):
            result = subprocess.run(
                "bash run.sh all",
                shell=True,
                cwd=work_dir,
                capture_output=True,
                text=True,
                timeout=7200
            )

            if result.returncode == 0:
                st.success("✅ 所有任务完成")
                st.text_area("执行输出", result.stdout, height=400)
            else:
                st.error("❌ 执行失败")
                st.text_area("错误信息", result.stderr, height=400)

# ================================
# Tab 3: 智能搜索
# ================================
with tab3:
    st.header("🔍 智能搜索 (search)")
    st.markdown("基于父子关键词结构进行智能文献搜索，支持联网搜索和知识库关联")

    st.info("💡 **搜索格式**：`{父关键词:{子关键词1,子关键词2}}`")

    # 搜索输入
    search_example = "{vla:{sim2real,simulation gap}}"
    search_input = st.text_area(
        "🔑 搜索关键词结构",
        height=100,
        value=search_example,
        help="格式：{父关键词:{子关键词1,子关键词2}, ...}"
    )

    col_s1, col_s2, col_s3 = st.columns(3)

    with col_s1:
        date_from = st.selectbox(
            "📅 起始年份",
            [2026, 2025, 2024, 2023, 2022],
            index=1,
            help="搜索该年份至今的文献"
        )

    with col_s2:
        paper_num = st.slider(
            "📚 每个父级搜索数量",
            min_value=3,
            max_value=15,
            value=6,
            help="每个父关键词搜索的论文数"
        )

    with col_s3:
        enable_next_skills = st.checkbox(
            "🔗 链式调用",
            value=False,
            help="搜索完成后自动调用task_auto分析"
        )

    if st.button("🔍 开始搜索", type="primary", use_container_width=True):
        if not search_input.strip():
            st.error("请输入搜索关键词")
        else:
            # 构建skill参数
            skill_args = [search_input]
            skill_args.append(f'-date_from {date_from}')
            skill_args.append(f'-paper_num {paper_num}')

            if enable_next_skills:
                skill_args.append('-next_skills {task_auto}')

            args_str = ' '.join(skill_args)

            with st.spinner("正在调用Claude执行搜索..."):
                claude_cmd = "/Users/mut/.nvm/versions/node/v22.22.0/bin/claude"

                try:
                    # 创建新环境（unset CLAUDECODE）
                    env = os.environ.copy()
                    env.pop('CLAUDECODE', None)

                    # 执行 /search skill
                    result = subprocess.run(
                        [claude_cmd, "skill", "search", args_str],
                        cwd=work_dir,
                        capture_output=True,
                        text=True,
                        timeout=1800,
                        env=env
                    )

                    if result.returncode == 0:
                        st.success("✅ 搜索完成！")
                        st.text_area("搜索结果", result.stdout, height=400)

                        # 显示生成的文件
                        st.info("📁 结果已保存，请查看对应目录")
                    else:
                        st.error("❌ 搜索失败")
                        st.text_area("错误", result.stderr, height=300)

                except subprocess.TimeoutExpired:
                    st.error("⏱️ 执行超时（超过30分钟）")
                except Exception as e:
                    st.error(f"❌ 调用Claude失败: {e}")

# ================================
# Tab 4: 飞书上传
# ================================
with tab4:
    st.header("☁️ 飞书上传")
    st.markdown("管理上传队列，批量上传文档到飞书云文档")

    # 查看队列
    st.subheader("📋 上传队列")

    queue_file = os.path.join(work_dir, ".feishu_upload_queue.json")

    if os.path.exists(queue_file):
        with open(queue_file, 'r', encoding='utf-8') as f:
            queue = json.load(f)

        if queue:
            # 显示队列
            for task in queue:
                col_q1, col_q2, col_q3 = st.columns([3, 1, 1])

                with col_q1:
                    status_icon = {
                        "pending": "⏳",
                        "completed": "✅",
                        "failed": "❌"
                    }.get(task.get("status", "pending"), "❓")

                    st.markdown(f"{status_icon} **{task['doc_name']}**")
                    st.caption(task['file_path'])

                with col_q2:
                    st.caption(f"状态: {task.get('status', 'pending')}")

                with col_q3:
                    if task.get('feishu_url'):
                        st.link_button("查看", task['feishu_url'])

            st.markdown("---")

            st.markdown("---")

            col_method1, col_method2 = st.columns(2)

            with col_method1:
                if st.button("📋 准备上传（生成HTML）", use_container_width=True):
                    # 批量准备文件
                    with st.spinner("正在准备上传文件..."):
                        result = subprocess.run(
                            "python3 .claude/skills/upload-feishu/batch_prepare.py --limit 10",
                            shell=True,
                            cwd=work_dir,
                            capture_output=True,
                            text=True
                        )

                        if result.returncode == 0:
                            st.success("✅ 准备完成！")
                            st.text(result.stdout)
                            st.info("📝 HTML文件已生成，请使用Claude Code执行 /upload-feishu 完成上传")
                        else:
                            st.error("❌ 准备失败")
                            st.text(result.stderr)

            with col_method2:
                if st.button("🤖 Claude一键上传", type="primary", use_container_width=True):
                    # 设置任务状态
                    st.session_state.task_running = True

                    with st.spinner("正在调用Claude执行上传..."):
                        try:
                            # 使用claude_executor执行
                            executor_path = os.path.join(work_dir, "web_ui/claude_executor.py")

                            # 记录发送的命令
                            st.session_state.claude_conversation.append({
                                "role": "user",
                                "content": "/upload-feishu",
                                "timestamp": datetime.now().isoformat()
                            })

                            result = subprocess.run(
                                ["python3", executor_path, "upload-feishu"],
                                cwd=work_dir,
                                capture_output=True,
                                text=True,
                                timeout=600
                            )

                            if result.returncode == 0:
                                # 解析结果
                                try:
                                    result_data = json.loads(result.stdout)

                                    # 记录Claude的回复
                                    if result_data.get("conversation"):
                                        for msg in result_data["conversation"]:
                                            if msg["role"] == "assistant":
                                                st.session_state.claude_conversation.append(msg)

                                    if result_data.get("success"):
                                        st.success("✅ Claude上传完成！")

                                        # 显示输出
                                        output = result_data.get("output", "")
                                        if "https://my.feishu.cn/docx/" in output:
                                            st.balloons()
                                            st.success("🎉 文档已上传到飞书！")

                                        # 主区域显示简要结果
                                        with st.expander("查看详细输出"):
                                            st.text(output)
                                    else:
                                        st.error("❌ 上传失败")
                                        st.text(result_data.get("error", "未知错误"))

                                except json.JSONDecodeError:
                                    # 如果不是JSON，直接显示输出
                                    st.warning("⚠️ 输出格式异常")
                                    st.text_area("原始输出", result.stdout, height=300)

                                    # 也记录到conversation
                                    st.session_state.claude_conversation.append({
                                        "role": "assistant",
                                        "content": result.stdout,
                                        "timestamp": datetime.now().isoformat()
                                    })
                            else:
                                st.error("❌ 执行失败")
                                st.text_area("错误", result.stderr, height=300)

                        except subprocess.TimeoutExpired:
                            st.error("⏱️ 执行超时（超过10分钟）")
                        except Exception as e:
                            st.error(f"❌ 错误: {e}")

                    # 任务完成
                    st.session_state.task_running = False

            st.markdown("---")

            # 说明
            st.info("""
            💡 **推荐流程**：

            1. 点击「准备上传」生成文件
            2. 复制 `/upload-feishu` 命令
            3. 在Claude Code终端执行
            4. Claude会自动完成上传、权限、通知

            **原因**：飞书的文档导入API在builtin端点，需要通过MCP调用。
            """)
        else:
            st.info("📭 上传队列为空")
    else:
        st.info("📭 上传队列文件不存在")

    st.markdown("---")

    # 管理队列
    st.subheader("🛠️ 队列管理")

    col_m1, col_m2, col_m3 = st.columns(3)

    with col_m1:
        if st.button("🔄 刷新队列", use_container_width=True):
            st.rerun()

    with col_m2:
        scan_dir = st.text_input("扫描目录", "task_1_vla")
        if st.button("📁 扫描目录", use_container_width=True):
            result = subprocess.run(
                f"python3 scripts/feishu_uploader.py scan {scan_dir}",
                shell=True,
                cwd=work_dir,
                capture_output=True,
                text=True
            )
            st.info(result.stdout)
            st.rerun()

    with col_m3:
        if st.button("🗑️ 清空队列", use_container_width=True):
            result = subprocess.run(
                "python3 scripts/feishu_uploader.py clear",
                shell=True,
                cwd=work_dir,
                capture_output=True,
                text=True
            )
            st.success("已清空")
            st.rerun()

# ================================
# Tab 5: 对比分析
# ================================
with tab5:
    st.header("🔍 对比分析 (task_comp)")
    st.markdown("输入技术关键词，联网搜索并生成对比分析")

    keywords_input = st.text_area(
        "🔑 技术关键词（每行一个）",
        height=150,
        placeholder="ViT\nCLIP\nDINOv2\n...",
        help="输入要对比的技术名称"
    )

    comp_target_dir = st.text_input("保存目录", "tech_comparison")

    if st.button("🔍 开始对比分析", type="primary", use_container_width=True):
        if not keywords_input.strip():
            st.error("请输入至少一个关键词")
        else:
            keywords = [kw.strip() for kw in keywords_input.split('\n') if kw.strip()]
            keywords_str = ','.join(keywords)

            with st.spinner("正在调用Claude执行对比分析..."):
                claude_cmd = "/Users/mut/.nvm/versions/node/v22.22.0/bin/claude"

                # 构建skill参数
                skill_args = f'-keywords "{keywords_str}" -dir {comp_target_dir}'

                try:
                    # 创建新环境（unset CLAUDECODE）
                    env = os.environ.copy()
                    env.pop('CLAUDECODE', None)

                    # 执行 /task_comp skill
                    result = subprocess.run(
                        [claude_cmd, "skill", "task_comp", skill_args],
                        cwd=work_dir,
                        capture_output=True,
                        text=True,
                        timeout=1800,
                        env=env
                    )

                    if result.returncode == 0:
                        st.success("✅ 对比分析完成！")
                        st.text_area("分析结果", result.stdout, height=400)

                        # 检查生成的文件
                        output_path = os.path.join(work_dir, comp_target_dir)
                        if os.path.exists(output_path):
                            st.info(f"📁 结果已保存到：{comp_target_dir}")

                            # 列出生成的文件
                            comparison_md = os.path.join(output_path, "comparison.md")
                            comparison_html = os.path.join(output_path, "comparison.html")

                            if os.path.exists(comparison_md):
                                st.success("✅ comparison.md 已生成")
                            if os.path.exists(comparison_html):
                                st.success("✅ comparison.html 已生成")
                                if st.button("🌐 查看HTML"):
                                    subprocess.run(["open", comparison_html])
                    else:
                        st.error("❌ 分析失败")
                        st.text_area("错误", result.stderr, height=300)

                except subprocess.TimeoutExpired:
                    st.error("⏱️ 执行超时（超过30分钟）")
                except Exception as e:
                    st.error(f"❌ 调用Claude失败: {e}")

# ================================
# Tab 6: Claude对话
# ================================
with tab6:
    st.header("💬 与Claude对话")
    st.markdown("直接与Claude Code交互，执行任何命令或提问")

    # 初始化聊天历史
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    # 显示聊天历史
    chat_container = st.container()

    with chat_container:
        for msg in st.session_state.chat_history:
            if msg['role'] == 'user':
                with st.chat_message("user"):
                    st.markdown(msg['content'])
            else:
                with st.chat_message("assistant"):
                    st.markdown(msg['content'])

    # 输入框
    user_input = st.chat_input("输入命令或问题（如：/upload-feishu）")

    if user_input:
        # 添加到历史
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_input
        })

        with st.spinner("Claude正在处理..."):
            try:
                # 使用executor执行
                executor_path = os.path.join(work_dir, "web_ui/claude_executor.py")

                # 提取skill名称（如果是/xxx格式）
                if user_input.startswith('/'):
                    parts = user_input[1:].split(' ', 1)
                    skill_name = parts[0]
                    skill_args = parts[1] if len(parts) > 1 else ""

                    result = subprocess.run(
                        ["python3", executor_path, skill_name, skill_args] if skill_args else ["python3", executor_path, skill_name],
                        cwd=work_dir,
                        capture_output=True,
                        text=True,
                        timeout=1800
                    )
                else:
                    # 普通对话（暂不支持）
                    result = subprocess.CompletedProcess(
                        args=[],
                        returncode=0,
                        stdout=json.dumps({
                            "success": True,
                            "output": "💡 提示：请使用 /skill_name 格式执行skill\n\n可用skill：\n- /task_auto\n- /upload-feishu\n- /search\n- /task_comp\n- /task1, /task2, /task3"
                        }),
                        stderr=""
                    )

                # 解析结果
                if result.returncode == 0:
                    try:
                        result_data = json.loads(result.stdout)
                        response = result_data.get('output', result.stdout)
                    except:
                        response = result.stdout
                else:
                    response = f"❌ 执行失败：\n{result.stderr}"

                # 添加回复到历史
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': response
                })

                st.rerun()

            except Exception as e:
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': f"❌ 错误：{e}"
                })
                st.rerun()

    # 清空对话按钮
    col_c1, col_c2 = st.columns([1, 4])
    with col_c1:
        if st.button("🗑️ 清空对话"):
            st.session_state.chat_history = []
            st.rerun()

# ================================
# Tab 7: 状态查看
# ================================
with tab7:
    st.header("📈 状态查看")

    if st.button("🔄 刷新状态"):
        st.rerun()

    # 显示各task目录的状态
    st.subheader("📊 Task状态")

    for task_name in ["task_1_vla", "task_2_encoder", "task_3_train_process"]:
        task_path = os.path.join(work_dir, task_name)

        if os.path.exists(task_path):
            # 统计论文数量
            analysis_dirs = list(Path(task_path).glob("*/analysis"))
            paper_count = len(analysis_dirs)

            # 统计已完成的
            completed = 0
            for analysis_dir in analysis_dirs:
                if (analysis_dir / "after_read_paper.md").exists():
                    completed += 1

            col_s1, col_s2, col_s3 = st.columns([2, 1, 1])

            with col_s1:
                st.markdown(f"**{task_name}**")

            with col_s2:
                st.metric("论文数", paper_count)

            with col_s3:
                st.metric("已完成", completed)
        else:
            st.info(f"{task_name} 目录不存在")

    st.markdown("---")

    # 最近的分析
    st.subheader("📝 最近分析的论文")

    # 查找最近修改的分析文件
    analysis_files = []
    for task_dir in ["task_1_vla", "task_2_encoder", "task_3_train_process"]:
        task_path = Path(work_dir) / task_dir
        if task_path.exists():
            for md_file in task_path.glob("*/analysis/*.md"):
                if md_file.name not in ['README.md', 'figures_index.md']:
                    mtime = md_file.stat().st_mtime
                    analysis_files.append({
                        'file': md_file,
                        'name': md_file.stem,
                        'mtime': mtime,
                        'task': task_dir
                    })

    # 排序并显示最近10个
    analysis_files.sort(key=lambda x: x['mtime'], reverse=True)

    for item in analysis_files[:10]:
        col_r1, col_r2, col_r3 = st.columns([3, 1, 1])

        with col_r1:
            st.markdown(f"**{item['name']}**")
            st.caption(f"{item['task']}")

        with col_r2:
            mtime_str = datetime.fromtimestamp(item['mtime']).strftime("%m-%d %H:%M")
            st.caption(mtime_str)

        with col_r3:
            # 查看按钮
            html_file = item['file'].parent / f"{item['name']}_with_images.html"
            if html_file.exists():
                if st.button("📄 查看", key=f"view_{item['name']}"):
                    st.markdown(f"[打开HTML](file://{html_file})")

# 页脚
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 0.9em;'>
    <p>VLA论文分析平台 v1.0 |
    <a href='https://github.com/OpenGVLab/work_with_paper' target='_blank'>GitHub</a> |
    Powered by Claude Code</p>
</div>
""", unsafe_allow_html=True)
