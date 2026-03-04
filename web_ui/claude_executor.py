#!/usr/bin/env python3
"""
claude_executor.py
在独立进程中执行Claude skill，捕获所有输出

使用：
    python3 claude_executor.py <skill_name> [args]
"""

import subprocess
import sys
import os
import json
from datetime import datetime


def execute_skill(skill_name, args=""):
    """
    在独立进程中执行Claude skill

    Args:
        skill_name: skill名称（如 upload-feishu）
        args: skill参数

    Returns:
        {
            "success": bool,
            "output": str,
            "error": str,
            "conversation": [...]  # Claude对话记录
        }
    """
    claude_cmd = "/Users/mut/.nvm/versions/node/v22.22.0/bin/claude"

    # 创建独立环境
    env = os.environ.copy()
    env.pop('CLAUDECODE', None)  # 解除嵌套限制
    env['CLAUDE_HEADLESS'] = '1'  # 无头模式
    env['CLAUDE_AUTO_APPROVE'] = '1'  # 自动批准
    env['CLAUDE_PERMISSION_MODE'] = 'auto'  # 自动权限模式
    env['WEB_UI_MODE'] = 'true'  # Web UI调用标识

    # 构建输入
    if args:
        input_cmd = f"/{skill_name} {args}"
    else:
        input_cmd = f"/{skill_name}"

    print(f"执行: {input_cmd}")

    conversation = []

    try:
        # 执行Claude命令
        process = subprocess.Popen(
            [claude_cmd],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
            cwd=os.getcwd()
        )

        # 发送命令，并预先发送多个"y"自动批准
        # 预发50个"y"，足够处理所有批准请求
        auto_approve = "\n".join(["y"] * 50)
        full_input = f"{input_cmd}\n{auto_approve}\n"

        stdout, stderr = process.communicate(input=full_input, timeout=1800)

        # 解析输出
        conversation.append({
            "role": "user",
            "content": input_cmd,
            "timestamp": datetime.now().isoformat()
        })

        conversation.append({
            "role": "assistant",
            "content": stdout,
            "timestamp": datetime.now().isoformat()
        })

        return {
            "success": process.returncode == 0,
            "output": stdout,
            "error": stderr,
            "conversation": conversation,
            "returncode": process.returncode
        }

    except subprocess.TimeoutExpired:
        process.kill()
        return {
            "success": False,
            "output": "",
            "error": "执行超时（30分钟）",
            "conversation": conversation
        }
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": str(e),
            "conversation": conversation
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方式: python3 claude_executor.py <skill_name> [args]")
        print("\n示例:")
        print("  python3 claude_executor.py upload-feishu")
        print('  python3 claude_executor.py search "{vla:{sim2real}}"')
        sys.exit(1)

    skill_name = sys.argv[1]
    args = sys.argv[2] if len(sys.argv) > 2 else ""

    result = execute_skill(skill_name, args)

    # 输出JSON结果
    print(json.dumps(result, ensure_ascii=False, indent=2))

    sys.exit(0 if result["success"] else 1)
