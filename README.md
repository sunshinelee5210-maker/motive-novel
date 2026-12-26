# 立场长篇写作技能

本项目使用Grok Build辅助开发完成。

这个技能用来写长篇小说。它不训练模型，也不模仿某一位作家的句子。它管的是故事怎么立住：

- 每个人有自己的出身、所求和底线
- 关系是双向的，而且会因为具体事件改变
- 情节从各人的目的相撞里产生
- 伏笔要写清谁知情、谁误会、何时能揭开
- 写完一章后，检查人物、关系和前后衔接

## 文件

- `motive-novel/SKILL.md`：写作时要遵守的流程
- `motive-novel/templates.md`：人物卡、关系、细纲和伏笔的写法
- `motive-novel/checks.md`：写完后的检查项
- `motive-novel/scripts/check_novel.py`：检查书稿账目是否齐全
- `examples/渡口/`：一份能通过检查的示例书稿

## 怎么用

把 `motive-novel` 目录作为写作技能使用。新开一本书时，按 `templates.md` 建目录。

检查示例书稿：

```bash
python motive-novel/scripts/check_novel.py examples/渡口
```

需要先有 Python。检查脚本不依赖额外安装的库。
