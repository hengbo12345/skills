import { tool } from "@opencode-ai/plugin"
import path from "path"

export default tool({
  description: "从 DOCX 文件中提取所有段落文本（保留顺序），用于专利翻译。返回带 index 的 JSON 数组。",
  args: {
    inputDocx: tool.schema.string().describe("输入的 .docx 文件路径（相对于项目根目录）"),
  },
  async execute(args, context) {
    const scriptPath = path.join(context.worktree, "skills/patent-translation-proofreading/scripts/docx_helper.py")
    const inputPath = path.resolve(context.worktree, args.inputDocx)

    const result = await Bun.$`python3 ${scriptPath} extract ${inputPath}`.text()
    return result.trim()
  },
})
