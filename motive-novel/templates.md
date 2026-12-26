# 书稿结构与模板

一本书一个目录。人物、关系、伏笔用 YAML，方便检查；正文用 Markdown。

```text
书名/
  设定/
    总纲.yaml
    人物/
      角色编号.yaml
    关系.yaml
  大纲/
    细纲/
      001.yaml
  正文/
    001.md
  追踪/
    伏笔.yaml
    进度.yaml
```

## 总纲

```yaml
title: 书名
premise: 一句话说明各方为什么会被卷进同一件事
volumes:
  - id: 1
    name: 第一卷
    aims:
      - who: shen-yan
        wants: 此人此卷要做成的事
```

## 人物卡

文件名用角色编号，例如 `设定/人物/shen-yan.yaml`。

```yaml
id: shen-yan
name: 沈砚
identity: 眼下身份
background: 出身，以及这段出身如何影响他做事
wants: 此刻最要做成的事
fears: 最怕失去的东西
debts: 欠了谁，或被谁拿住
never: 绝不会做的事
knows:
  - 此刻确实知道的事
unknown:
  - 此刻还不知道、但会影响他判断的事
manner: 遇事先忍、先问，还是先动手
situation: 开场所在和眼前处境
```

## 关系

```yaml
relations:
  - from: shen-yan
    to: lu-qing
    view: 沈砚怎么看陆青
    debt: 有无亏欠，没有就写无
    guard: 防着对方什么
    touch: 什么事能让沈砚改变对陆青的态度
```

同一对人要写两条，分别记录双方看法。

## 章节细纲

```yaml
chapter: 1
title: 章名
scenes:
  - place: 地点
    cast: [shen-yan, lu-qing]
    aims:
      shen-yan: 沈砚此场要什么
      lu-qing: 陆青此场要什么
    collision: 两个目的怎样撞上
    info_changes:
      - who: lu-qing
        learns: 陆青新知道的事
        from: shen-yan
    foreshadow:
      plant: [F001]
      advance: []
      payoff: []
ending:
  result: 章末局面
  stance_changes:
    - who: shen-yan
      change: 立场有无变化；没有就写无
      cause: 若有变化，写当场原因
```

## 伏笔账

```yaml
items:
  - id: F001
    fact: 被埋下的事实
    planted_chapter: 1
    witnesses: [shen-yan]
    knowers: [shen-yan]
    mistaken: [lu-qing]
    reader_knows: false
    reveal_when: 什么条件下可以揭开
    payoff_chapter: null
    status: planted
```

`status` 只用 `planted`、`advanced`、`paid`。

## 进度

```yaml
last_chapter: 0
open_threads:
  - 尚未收住的事
next_commitments:
  - 下一章必须接住的事
```
