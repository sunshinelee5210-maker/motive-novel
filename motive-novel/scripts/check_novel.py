"""检查一部立场长篇的人物、关系、细纲和伏笔是否接得上。"""

from __future__ import annotations

import sys
from pathlib import Path


REQUIRED_CHARACTER_FIELDS = (
    "id",
    "name",
    "identity",
    "background",
    "wants",
    "fears",
    "debts",
    "never",
    "knows",
    "unknown",
    "manner",
    "situation",
)


def parse_scalar(text: str):
    value = text.strip()
    if value in ("", "null", "~"):
        return None
    if value == "true":
        return True
    if value == "false":
        return False
    if value == "[]":
        return []
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part) for part in inner.split(",")]
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    if value.isdigit() or (value.startswith("-") and value[1:].isdigit()):
        return int(value)
    return value


def load_yaml(path: Path):
    """读取本技能用到的简单 YAML：字典、列表、缩进和单行数组。"""
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    lines = []
    for raw in raw_lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        lines.append((indent, raw.strip()))

    def parse_block(index: int, indent: int):
        if index >= len(lines):
            return None, index
        if lines[index][1].startswith("- "):
            items = []
            while index < len(lines) and lines[index][0] == indent and lines[index][1].startswith("- "):
                item_text = lines[index][1][2:]
                index += 1
                if item_text and ":" in item_text and not item_text.startswith("["):
                    key, rest = item_text.split(":", 1)
                    item = {key.strip(): parse_scalar(rest) if rest.strip() else None}
                    if index < len(lines) and lines[index][0] > indent:
                        nested, index = parse_block(index, lines[index][0])
                        if isinstance(nested, dict):
                            item.update(nested)
                    items.append(item)
                elif item_text:
                    items.append(parse_scalar(item_text))
                else:
                    nested, index = parse_block(index, lines[index][0] if index < len(lines) else indent)
                    items.append(nested)
            return items, index

        mapping = {}
        while index < len(lines) and lines[index][0] == indent and not lines[index][1].startswith("- "):
            key, rest = lines[index][1].split(":", 1)
            index += 1
            if rest.strip():
                mapping[key.strip()] = parse_scalar(rest)
            elif index < len(lines) and lines[index][0] > indent:
                nested, index = parse_block(index, lines[index][0])
                mapping[key.strip()] = nested
            else:
                mapping[key.strip()] = None
        return mapping, index

    if not lines:
        return {}
    data, _ = parse_block(0, lines[0][0])
    return data or {}


def main() -> int:
    if len(sys.argv) != 2:
        print("用法：python scripts/check_novel.py <书稿目录>")
        return 2

    book = Path(sys.argv[1])
    errors: list[str] = []

    people_dir = book / "设定" / "人物"
    relation_path = book / "设定" / "关系.yaml"
    foreshadow_path = book / "追踪" / "伏笔.yaml"
    progress_path = book / "追踪" / "进度.yaml"
    outline_dir = book / "大纲" / "细纲"
    chapter_dir = book / "正文"

    if not people_dir.is_dir():
        print(f"找不到人物目录：{people_dir}")
        return 1

    people = {}
    for path in sorted(people_dir.glob("*.yaml")):
        card = load_yaml(path)
        person_id = str(card.get("id") or "").strip()
        if not person_id:
            errors.append(f"{path.name} 缺少 id")
            continue
        for field in REQUIRED_CHARACTER_FIELDS:
            value = card.get(field)
            if value is None or value == "" or value == []:
                errors.append(f"{card.get('name') or person_id} 缺少 {field}")
        people[person_id] = card

    if len(people) < 2:
        errors.append("至少需要两个人物，情节才站得住")

    relations = load_yaml(relation_path).get("relations") if relation_path.exists() else None
    if not relations:
        errors.append("缺少关系.yaml，或关系列表为空")
        relations = []

    seen_directions = set()
    for item in relations:
        src = item.get("from")
        dst = item.get("to")
        if src not in people or dst not in people:
            errors.append(f"关系指向了不存在的人物：{src} -> {dst}")
            continue
        seen_directions.add((src, dst))
        for field in ("view", "debt", "guard", "touch"):
            if not item.get(field):
                errors.append(f"关系 {src} -> {dst} 缺少 {field}")

    for src, dst in list(seen_directions):
        if (dst, src) not in seen_directions:
            errors.append(f"关系缺少反向记录：{dst} -> {src}")

    foreshadow_items = []
    if foreshadow_path.exists():
        foreshadow_items = load_yaml(foreshadow_path).get("items") or []
    foreshadow_ids = set()
    for item in foreshadow_items:
        fid = item.get("id")
        if not fid:
            errors.append("有一条伏笔缺少 id")
            continue
        foreshadow_ids.add(fid)
        for field in ("fact", "planted_chapter", "reveal_when", "status"):
            if item.get(field) in (None, ""):
                errors.append(f"伏笔 {fid} 缺少 {field}")
        if item.get("status") not in ("planted", "advanced", "paid"):
            errors.append(f"伏笔 {fid} 的 status 只能是 planted、advanced 或 paid")
        for field in ("witnesses", "knowers", "mistaken"):
            for person_id in item.get(field) or []:
                if person_id not in people:
                    errors.append(f"伏笔 {fid} 的 {field} 含有未知人物 {person_id}")
        if item.get("status") == "paid" and not item.get("payoff_chapter"):
            errors.append(f"伏笔 {fid} 已回收，但没有 payoff_chapter")

    outline_files = sorted(outline_dir.glob("*.yaml")) if outline_dir.is_dir() else []
    written_chapters = []
    for path in outline_files:
        outline = load_yaml(path)
        chapter_no = outline.get("chapter")
        scenes = outline.get("scenes") or []
        if not scenes:
            errors.append(f"{path.name} 没有场次")
        for index, scene in enumerate(scenes, start=1):
            cast = scene.get("cast") or []
            aims = scene.get("aims") or {}
            if not cast:
                errors.append(f"第 {chapter_no} 章第 {index} 场没有出场人物")
            for person_id in cast:
                if person_id not in people:
                    errors.append(f"第 {chapter_no} 章出场人物没有人物卡：{person_id}")
                if not aims.get(person_id):
                    errors.append(f"第 {chapter_no} 章里 {person_id} 没有此场目的")
            if not scene.get("collision"):
                errors.append(f"第 {chapter_no} 章第 {index} 场没有写目的如何相撞")
            marks = scene.get("foreshadow") or {}
            for key in ("plant", "advance", "payoff"):
                for fid in marks.get(key) or []:
                    if fid not in foreshadow_ids:
                        errors.append(f"第 {chapter_no} 章引用了未登记的伏笔 {fid}")
        chapter_file = chapter_dir / f"{int(chapter_no):03d}.md"
        if chapter_file.exists():
            written_chapters.append(int(chapter_no))

    if progress_path.exists() and written_chapters:
        progress = load_yaml(progress_path)
        last_chapter = int(progress.get("last_chapter") or 0)
        newest = max(written_chapters)
        if last_chapter < newest:
            errors.append(f"进度停在第 {last_chapter} 章，但正文已写到第 {newest} 章")

    if errors:
        print("检查未通过：")
        for item in errors:
            print(f"- {item}")
        return 1

    print(f"检查通过：{len(people)} 个人物，{len(relations)} 条关系，{len(foreshadow_items)} 条伏笔。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
