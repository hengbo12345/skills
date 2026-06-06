import sys
import json
from typing import Dict, Any

def export_translation_result(alignment: Dict, metadata: Dict) -> Dict:
    """
    导出翻译结果为 JSON 格式
    
    Args:
        alignment: 对齐数据
        metadata: 元数据
    
    Returns:
        翻译结果 JSON
    """
    result = {
        'metadata': metadata,
        'sentences': {}
    }
    
    # 统计有批注的句子
    noted_sentences = 0
    
    for sent_id, sent_data in alignment.items():
        result['sentences'][sent_id] = {
            's': sent_data['s'],
            'd': sent_data.get('d', sent_data.get('d1', '')),
            'n': sent_data.get('n', '')
        }
        
        if sent_data.get('n'):
            noted_sentences += 1
    
    result['metadata']['noted_sentences'] = noted_sentences
    
    return result

def export_proofreading_report(alignment: Dict, metadata: Dict) -> Dict:
    """
    导出校对报告为 JSON 格式
    
    Args:
        alignment: 对齐数据
        metadata: 元数据
    
    Returns:
        校对报告 JSON
    """
    result = {
        'metadata': metadata,
        'sentences': alignment,
        'issues': {
            'terminology': [],
            'grammar': [],
            'fluency': []
        }
    }
    
    # 统计有批注的句子
    annotated_sentences = 0
    
    for sent_id, sent_data in alignment.items():
        # 检查所有批注字段
        for key in sent_data.keys():
            if key.startswith('n') and sent_data[key]:
                annotated_sentences += 1
                
                # 根据批注内容分类
                note = sent_data[key]
                if '术语' in note:
                    result['issues']['terminology'].append(f'句子{sent_id}: {note}')
                elif '语法' in note:
                    result['issues']['grammar'].append(f'句子{sent_id}: {note}')
                elif '流畅' in note or '生硬' in note:
                    result['issues']['fluency'].append(f'句子{sent_id}: {note}')
                break
    
    result['metadata']['annotated_sentences'] = annotated_sentences
    
    return result

def main():
    """
    主函数：从命令行接收参数并输出结果
    """
    if len(sys.argv) != 3:
        print(json.dumps({'error': 'Usage: python json_exporter.py <alignment.json> <output_type>'}, ensure_ascii=False))
        sys.exit(1)
    
    alignment_path = sys.argv[1]
    output_type = sys.argv[2]  # 'translation' or 'proofreading'
    
    try:
        with open(alignment_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        alignment = data['sentences']
        metadata = data['metadata']
        
        if output_type == 'translation':
            result = export_translation_result(alignment, metadata)
        elif output_type == 'proofreading':
            result = export_proofreading_report(alignment, metadata)
        else:
            print(json.dumps({'error': f'Unknown output type: {output_type}'}, ensure_ascii=False))
            sys.exit(1)
        
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    except Exception as e:
        print(json.dumps({'error': str(e)}, ensure_ascii=False))
        sys.exit(1)

if __name__ == '__main__':
    main()
