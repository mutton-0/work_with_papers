#!/usr/bin/env python3
"""
claude_chat.py
与Claude的交互式聊天会话
"""

import subprocess
import os
import time
from threading import Thread
from queue import Queue


class ClaudeChatSession:
    def __init__(self, work_dir):
        self.work_dir = work_dir
        self.process = None
        self.output_queue = Queue()
        self.is_running = False

    def start(self):
        """启动Claude会话"""
        claude_cmd = "/Users/mut/.nvm/versions/node/v22.22.0/bin/claude"

        # 创建环境
        env = os.environ.copy()
        env.pop('CLAUDECODE', None)
        env['CLAUDE_PERMISSION_MODE'] = 'auto'  # 自动批准

        self.process = subprocess.Popen(
            [claude_cmd],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
            cwd=self.work_dir,
            bufsize=1
        )

        self.is_running = True

        # 启动输出读取线程
        Thread(target=self._read_output, daemon=True).start()

    def _read_output(self):
        """读取Claude输出"""
        while self.is_running and self.process:
            line = self.process.stdout.readline()
            if line:
                self.output_queue.put(('stdout', line))
            elif self.process.poll() is not None:
                break

    def send(self, message):
        """发送消息给Claude"""
        if self.process and self.process.stdin:
            self.process.stdin.write(message + "\n")
            self.process.stdin.flush()

    def get_output(self):
        """获取所有待读取的输出"""
        outputs = []
        while not self.output_queue.empty():
            outputs.append(self.output_queue.get())
        return outputs

    def stop(self):
        """停止会话"""
        self.is_running = False
        if self.process:
            self.process.terminate()
            self.process.wait(timeout=5)
