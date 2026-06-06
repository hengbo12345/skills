# ~/.openclaw/workspace/skills/translation-workflow/utils/sentence_aligner.py

import sys
import json
import re
from typing import Dict, List

def split_into_sentences(text: str) -> List[str]:
    """
    将文本拆分为句子（简单实现，可替换为更复杂的 NLP 库）

    Args:
        text: 输入文本

    Returns:
        句子列表
    """
    # 简单实现：按句号、问号、感叹号拆分
    sentences = re.split(r'[。！？.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences

def align_sentences(source_text: str, draft_texts: List[str]) -> Dict:
    """
    对齐原文和多个翻译初稿的句子

    Args:
        source_text: 原文
        draft_texts: 翻译初稿列表

    Returns:
        对齐数据，key 为句子编号（从 1 开始）
    """
    source_sentences = split_into_sentences(source_text)
    draft_sentences_list = [split_into_sentences(dt) for dt in draft_texts]

    result = {}

    for i, source_sent in enumerate(source_sentences):
        sentence_data = {
            's': source_sent,
            'n': ''
        }

        # 添加各个翻译初稿
        for j, draft_sentences in enumerate(draft_sentences_list):
            if i < len(draft_sentences):
                sentence_data[f'd{j+1}'] = draft_sentences[i]
            else:
                sentence_data[f'd{j+1}'] = ''

        # 如果所有初稿的句子都一致，合并为 'd'
        if len(draft_texts) == 1:
            sentence_data['d'] = sentence_data.get('d1', '')
        else:
            # 检查是否所有初稿一致
            d_values = [sentence_data.get(f'd{j+1}', '') for j in range(len(draft_texts))]
            if len(set(d_values)) == 1 and d_values[0]:
                sentence_data['d'] = d_values[0]
                # 移除 d1, d2...
                for j in range(len(draft_texts)):
                    if f'd{j+1}' in sentence_data:
                        del sentence_data[f'd{j+1}']

        result[str(i+1)] = sentence_data

    return result

def main():
    """
    主函数：从命令行接收参数并输出对齐结果
    """
    if len(sys.argv) < 3:
        print(json.dumps({'error': 'Usage: python sentence_aligner.py <source_md> <draft1_md> [draft2_md ...]'}, ensure_ascii=False))
        sys.exit(1)

    source_path = sys.argv[1]
    draft_paths = sys.argv[2:]

    try:
        with open(source_path, 'r', encoding='utf-8') as f:
            source_text = f.read()

        draft_texts = []
        for draft_path in draft_paths:
            with open(draft_path, 'r', encoding='utf-8') as f:
                draft_texts.append(f.read())

        alignment = align_sentences(source_text, draft_texts)

        result = {
            'metadata': {
                'source_file': source_path,
                'draft_files': draft_paths,
                'total_sentences': len(alignment)
            },
            'sentences': alignment
        }

        print(json.dumps(result, ensure_ascii=False, indent=2))

    except Exception as e:
        print(json.dumps({'error': str(e)}, ensure_ascii=False))
        sys.exit(1)

if __name__ == '__main__':
    main()
