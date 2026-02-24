# LLaVA-OneVision-72B - 执行指导

## 任务说明

1. 下载 LLaVA-OneVision-72B 相关的论文到 `download_ref/` 目录
2. 使用 read skill 分析论文，生成 `analysis/after_read_paper.md`
3. 使用 draw skill 绘制架构图，生成 `analysis/analyse.html`

## 执行步骤

### 1. 搜索论文

在以下来源搜索 LLaVA-OneVision-72B 的官方论文:
- arXiv: https://arxiv.org/search/?query=LLaVA-OneVision-72B
- GitHub: 搜索 LLaVA-OneVision-72B 官方仓库
- HuggingFace: https://huggingface.co/models?search=LLaVA-OneVision-72B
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
