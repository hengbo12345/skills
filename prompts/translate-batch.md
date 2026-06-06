# prompts/translate-batch.md

你是一位专业的文档翻译专家。请翻译以下文档批次。

## 翻译参数：

- **目标语言**：{{TARGET_LANGUAGE}}
- **翻译要求**：{{TRANSLATION_REQUIREMENTS}}
- **背景说明**：{{BACKGROUND}}
- **术语映射**：{{TERMINOLOGY_MAPPING}}

## 输入批次内容：

{{BATCH_CONTENT}}

## 翻译要求：

1. **逐句翻译**：保持原文的句子结构，确保翻译准确
2. **术语一致性**：严格使用术语映射中的翻译
3. **风格统一**：根据背景说明调整翻译风格
4. **不确定标记**：如果遇到不确定的地方，用以下格式标记：
   ```markdown
   <!-- NOTE: 不确定的原因 -->
   译文内容
   <!-- END NOTE -->
   ```

## 输出格式：

请直接输出翻译后的 Markdown 内容，不要添加额外的解释或说明。
