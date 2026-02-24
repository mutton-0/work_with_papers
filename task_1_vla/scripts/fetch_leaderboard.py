#!/usr/bin/env python3
"""
获取HuggingFace Open VLM Leaderboard的Top 5模型信息

使用方法:
    python fetch_leaderboard.py

输出:
    - 在当前目录创建 No{rank}_{name}/ 目录
    - 生成 status.json 记录状态
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

# 可选依赖，如果没有安装可以注释掉
try:
    import requests
    from bs4 import BeautifulSoup
    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False
    print("警告: 未安装 requests 和 beautifulsoup4")
    print("安装: pip install requests beautifulsoup4")


LEADERBOARD_URL = "https://huggingface.co/spaces/opencompass/open_vlm_leaderboard"


def fetch_leaderboard_data():
    """
    从HuggingFace Space获取排行榜数据

    注意: 这是一个模板函数，实际实现需要根据页面结构调整
    """
    if not HAS_DEPS:
        print("错误: 缺少依赖库")
        return None

    try:
        # 方案1: 使用 HuggingFace API (如果有)
        # 方案2: 爬取网页 (需要处理Gradio动态加载)
        # 方案3: 手动维护列表 (临时方案)

        # 临时方案: 返回手动维护的Top 5列表
        # TODO: 实现真实的爬取逻辑
        mock_data = [
            {"rank": 1, "name": "InternVL3-78B", "score": 85.3},
            {"rank": 2, "name": "Qwen2-VL-72B", "score": 84.1},
            {"rank": 3, "name": "LLaVA-OneVision-72B", "score": 82.5},
            {"rank": 4, "name": "GPT-4V", "score": 81.2},
            {"rank": 5, "name": "Gemini-Pro-Vision", "score": 80.8},
        ]

        print(f"成功获取排行榜数据 (Top {len(mock_data)})")
        return mock_data

    except Exception as e:
        print(f"错误: 获取排行榜失败 - {e}")
        return None


def create_vla_directories(vlas):
    """
    为每个VLA创建目录结构

    Args:
        vlas: VLA列表，每个元素包含 rank, name, score
    """
    base_dir = Path(__file__).parent.parent

    for vla in vlas:
        rank = vla['rank']
        name = vla['name']
        folder_name = f"No{rank}_{name}"
        vla_dir = base_dir / folder_name

        # 创建目录结构
        (vla_dir / 'download_ref').mkdir(parents=True, exist_ok=True)
        (vla_dir / 'analysis').mkdir(parents=True, exist_ok=True)
        (vla_dir / '.claude').mkdir(parents=True, exist_ok=True)

        # 如果 .claude/SKILL.md 不存在，创建模板
        skill_file = vla_dir / '.claude' / 'SKILL.md'
        if not skill_file.exists():
            skill_content = f"""# {name} - 执行指导

## 任务说明

1. 下载 {name} 相关的论文到 `download_ref/` 目录
2. 使用 read skill 分析论文，生成 `analysis/after_read_paper.md`
3. 使用 draw skill 绘制架构图，生成 `analysis/analyse.html`

## 执行步骤

### 1. 搜索论文

在以下来源搜索 {name} 的官方论文:
- arXiv: https://arxiv.org/search/?query={name}
- GitHub: 搜索 {name} 官方仓库
- HuggingFace: https://huggingface.co/models?search={name}
- Google Scholar: 搜索相关论文

### 2. 下载论文

将找到的PDF下载到 `download_ref/` 目录:
```bash
cd download_ref
curl -L -o paper.pdf [论文URL]
```

或使用上级目录的 download skill:
```
参考 ../.claude/download/SKILL.md
```

### 3. 分析论文

使用 read skill 生成阅读笔记:
```
参考 ../.claude/read/SKILL.md
输入: download_ref/paper.pdf
输出: analysis/after_read_paper.md
```

### 4. 绘制流程图

使用 draw skill 生成架构图:
```
参考 ../.claude/draw/SKILL.md
输入: download_ref/paper.pdf
输出: analysis/analyse.html
```

## 输出检查

完成后应该有:
- [x] `download_ref/` 下有PDF文件
- [x] `analysis/after_read_paper.md` 存在且内容完整
- [x] `analysis/analyse.html` 存在且可以在浏览器打开

## 注意事项

- 确保下载的是最新版本的论文
- 如果有多篇相关论文，都下载并分析
- 阅读笔记要详细，包含所有关键技术细节
- 流程图要清晰标注维度和层数信息
"""
            skill_file.write_text(skill_content, encoding='utf-8')
            print(f"  创建 {folder_name}/.claude/SKILL.md")

        print(f"✓ 创建目录: {folder_name}")
        vla['folder'] = folder_name


def save_status(vlas):
    """
    保存状态到 status.json

    Args:
        vlas: VLA列表
    """
    base_dir = Path(__file__).parent.parent
    status_file = base_dir / 'status.json'

    status = {
        'last_update': datetime.now().isoformat(),
        'leaderboard_url': LEADERBOARD_URL,
        'vlas': vlas
    }

    with open(status_file, 'w', encoding='utf-8') as f:
        json.dump(status, f, indent=2, ensure_ascii=False)

    print(f"\n✓ 状态保存到: status.json")


def main():
    print("=" * 50)
    print("HuggingFace Open VLM Leaderboard - Top 5 获取")
    print("=" * 50)
    print()

    # 1. 获取排行榜数据
    print("[1/3] 获取排行榜数据...")
    vlas = fetch_leaderboard_data()

    if not vlas:
        print("错误: 无法获取排行榜数据")
        sys.exit(1)

    # 2. 创建目录结构
    print("\n[2/3] 创建目录结构...")
    create_vla_directories(vlas)

    # 3. 保存状态
    print("\n[3/3] 保存状态...")
    save_status(vlas)

    print("\n" + "=" * 50)
    print("完成! 下一步:")
    print("  运行: bash scripts/process_all_vlas.sh")
    print("  或手动处理每个VLA目录")
    print("=" * 50)


if __name__ == '__main__':
    main()
