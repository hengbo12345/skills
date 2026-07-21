import { tool } from "@opencode-ai/plugin"
import path from "path"

export default tool({
  description: "将翻译后的文本写回 DOCX 文件，**完整保留原格式**（字体、样式、表格等）。",
  args: {
    inputDocx: tool.schema.string().describe("原始 .docx 文件路径"),
    outputDocx: tool.schema.string().describe("输出的新 .docx 文件路径"),
    translationsJson: tool.schema.string().describe("translations.json 的内容（字符串）或文件路径"),
  },
  async execute(args, context) {
    const scriptPath = path.join(context.worktree, "skills/patent-translation-proofreading/scripts/docx_helper.py")
    const inputPath = path.resolve(context.worktree, args.inputDocx)
    const outputPath = path.resolve(context.worktree, args.outputDocx)

    let jsonArg = args.translationsJson
    // 如果是文件路径，则读取内容
    if (jsonArg.endsWith(".json")) {
      const fullJsonPath = path.resolve(context.worktree, jsonArg)
      jsonArg = await Bun.file(fullJsonPath).text()
    }

    const result = await Bun.$`python3 ${scriptPath} replace ${inputPath} ${outputPath} ${jsonArg}`.text()
    return `成功生成: ${outputPath}\n${result.trim()}`
  },
})
