# ~/.openclaw/workspace/skills/translation-workflow/utils/batch_splitter.py

import sys
import json
import re
from typing import List, Dict

def detect_content_type(markdown_content: str, position: int) -> str:
    """
    检测内容类型

    Args:
        markdown_content: Markdown 内容
        position: 当前位置

    Returns:
        内容类型（引言/正文/附录/表格）
    """
    lines = markdown_content.split('\n')

    # 简单实现：根据标题层级和位置判断
    # 检查是否在引言部分
    if position < len(markdown_content) * 0.1:
        return "引言"

    # 检查是否在附录部分
    if position > len(markdown_content) * 0.9:
        return "附录"

    # 检查是否在表格区域
    nearby_text = markdown_content[max(0, position-500):position+500]
    if '|' in nearby_text and nearby_text.count('|') > 10:
        return "表格"

    # 默认为正文
    return "正文"

def split_by_semantic(markdown_content: str, max_words: int = 3000) -> List[Dict]:
    """
    按语义和结构拆分 Markdown 内容

    Args:
        markdown_content: Markdown 内容
        max_words: 每批最大字数，默认 3000

    Returns:
        批次列表，每个批次包含 id, type, text, word_count, start, end
    """
    # 按段落拆分
    paragraphs = re.split(r'\n\n+', markdown_content)

    batches = []
    current_batch = []
    current_chars = 0  # 使用字符数而非词数（中文更适合字符数）
    batch_id = 1

    for para in paragraphs:
        para_chars = len(para)  # 使用字符数

        # 如果当前段落超过限制，需要进一步分割
        if para_chars > max_words:
            # 保存当前批次
            if current_batch:
                batch_text = '\n\n'.join(current_batch)
                content_type = detect_content_type(batch_text, sum(len(p) for p in current_batch[:len(current_batch)//2]))
                batches.append({
                    'id': batch_id,
                    'type': content_type,
                    'text': batch_text,
                    'word_count': current_chars
                })
                current_batch = []
                current_chars = 0
                batch_id += 1

            # 将大段落按句子分割成多批
            # 尝试按句号分割
            sentences = re.split(r'[。！？.!?]+', para)
            sentences = [s.strip() for s in sentences if s.strip()]

            temp_batch = []
            temp_chars = 0

            for sent in sentences:
                sent_chars = len(sent)
                if temp_chars + sent_chars > max_words and temp_batch:
                    # 保存临时批次
                    batch_text = ''.join(temp_batch)
                    content_type = detect_content_type(batch_text, len(batch_text) // 2)
                    batches.append({
                        'id': batch_id,
                        'type': content_type,
                        'text': batch_text,
                        'word_count': temp_chars
                    })
                    temp_batch = []
                    temp_chars = 0
                    batch_id += 1

                temp_batch.append(sent)
                temp_chars += sent_chars

            # 保存剩余内容
            if temp_batch:
                batch_text = ''.join(temp_batch)
                content_type = detect_content_type(batch_text, len(batch_text) // 2)
                batches.append({
                    'id': batch_id,
                    'type': content_type,
                    'text': batch_text,
                    'word_count': temp_chars
                })
                batch_id += 1

            continue

        # 如果加入当前段落会超过限制，保存当前批次
        if current_chars + para_chars > max_words:
            batch_text = '\n\n'.join(current_batch)
            content_type = detect_content_type(batch_text, sum(len(p) for p in current_batch[:len(current_batch)//2]))
            batches.append({
                'id': batch_id,
                'type': content_type,
                'text': batch_text,
                'word_count': current_chars
            })
            current_batch = []
            current_chars = 0
            batch_id += 1

        # 加入当前段落
        current_batch.append(para)
        current_chars += para_chars

    # 保存最后一批
    if current_batch:
        batch_text = '\n\n'.join(current_batch)
        content_type = detect_content_type(batch_text, sum(len(p) for p in current_batch[:len(current_batch)//2]))
        batches.append({
            'id': batch_id,
            'type': content_type,
            'text': batch_text,
            'word_count': current_chars
        })

    # 计算每个批次的起止位置
    position = 0
    for batch in batches:
        batch['start'] = position
        batch['end'] = position + len(batch['text'])
        position = batch['end']

    return batches

def main():
    """
    主函数：从命令行接收参数并输出批次信息
    """
    if len(sys.argv) != 2:
        print(json.dumps({'error': 'Usage: python batch_splitter.py <input_markdown>'}, ensure_ascii=False))
        sys.exit(1)

    input_path = sys.argv[1]

    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()

        batches = split_by_semantic(content, max_words=3000)

        # 计算总字数
        total_words = sum(batch['word_count'] for batch in batches)

        result = {
            'total_batches': len(batches),
            'total_words': total_words,
            'batches': batches
        }

        print(json.dumps(result, ensure_ascii=False, indent=2))

    except Exception as e:
        print(json.dumps({'error': str(e)}, ensure_ascii=False))
        sys.exit(1)

if __name__ == '__main__':
    main()
