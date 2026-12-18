# DirScope 目录空间报告器

Python 3.9+ 命令行工具。扫描目录并按扩展名汇总文件数和逻辑字节数，只使用标准库。

```powershell
python dirscope.py demo
python dirscope.py demo --json
python -m unittest -v
```

示例包含 3 个文件、12 字节。扩展名转小写，只取最后一段。硬链接按目录条目计数。扫描跳过目录内部的符号链接与 Windows 重解析点。扫描错误退出码为 1 并保留已获得的结果。参数错误退出码为 2。

各扩展功能的使用方法见 docs 目录。项目采用 MIT 许可证。
