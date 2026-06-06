# tests/translation-workflow/test_json_exporter.py

import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../.openclaw/workspace/skills/translation-workflow/utils'))

from json_exporter import export_translation_result, export_proofreading_report

def test_export_translation_result():
    """测试翻译结果导出"""
    alignment = {
        '1': {'s': '原文1', 'd': '译文1', 'n': ''},
        '2': {'s': '原文2', 'd': '译文2', 'n': 'NOTE: 不确定'}
    }
    
    metadata = {
        'source_file': 'test.docx',
        'target_language': '英语'
    }
    
    result = export_translation_result(alignment, metadata)
    
    assert 'metadata' in result
    assert 'sentences' in result
    assert result['metadata']['noted_sentences'] == 1
    assert result['sentences']['1']['s'] == '原文1'
    assert result['sentences']['1']['d'] == '译文1'
    assert result['sentences']['2']['n'] == 'NOTE: 不确定'

def test_export_translation_result_with_d1():
    """测试使用 d1 字段的翻译结果导出"""
    alignment = {
        '1': {'s': '原文1', 'd1': '译文1', 'n': ''}
    }
    
    metadata = {
        'source_file': 'test.docx',
        'target_language': '英语'
    }
    
    result = export_translation_result(alignment, metadata)
    
    assert result['sentences']['1']['d'] == '译文1'

def test_export_proofreading_report():
    """测试校对报告导出"""
    alignment = {
        '1': {'s': '原文1', 'd1': '译文1', 'n1': 'NOTE: 术语不一致'},
        '2': {'s': '原文2', 'd2': '译文2', 'n2': 'NOTE: 语法错误'},
        '3': {'s': '原文3', 'd': '译文3', 'n': 'NOTE: 不流畅'}
    }
    
    metadata = {
        'source_file': 'test.docx',
        'drafts': ['draft1.docx', 'draft2.docx']
    }
    
    result = export_proofreading_report(alignment, metadata)
    
    assert 'metadata' in result
    assert 'sentences' in result
    assert 'issues' in result
    assert result['metadata']['annotated_sentences'] == 3
    assert len(result['issues']['terminology']) == 1
    assert len(result['issues']['grammar']) == 1
    assert len(result['issues']['fluency']) == 1

def test_export_proofreading_report_no_annotations():
    """测试无批注的校对报告导出"""
    alignment = {
        '1': {'s': '原文1', 'd1': '译文1'},
        '2': {'s': '原文2', 'd2': '译文2'}
    }
    
    metadata = {
        'source_file': 'test.docx',
        'drafts': ['draft1.docx', 'draft2.docx']
    }
    
    result = export_proofreading_report(alignment, metadata)
    
    assert result['metadata']['annotated_sentences'] == 0
    assert len(result['issues']['terminology']) == 0
    assert len(result['issues']['grammar']) == 0
    assert len(result['issues']['fluency']) == 0

if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
