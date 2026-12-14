#!/usr/bin/env python3
"""工作站面板兼容入口。

旧版本硬编码 r6 配置并用本地 glob 扫远端路径，永远发现不了最新的 r11 训练。
现在统一复用 gen_progress_html.build_html() 的只读采集与「数据同步」逻辑，
保证本地面板和工作站面板不会一个显示 r11、另一个还停在 r6。

输出：tools/workstation_dashboard.html
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_progress_html as progress  # noqa: E402


def main():
    out = progress.build_html('workstation')
    path = os.path.join(progress.OD, 'tools', 'workstation_dashboard.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(out)
    print(path)


if __name__ == '__main__':
    main()
