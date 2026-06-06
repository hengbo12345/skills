// ~/.openclaw/workspace/skills/translation-workflow/utils/error-handler.js

class TranslationError extends Error {
  constructor(message, code, details = {}) {
    super(message);
    this.name = 'TranslationError';
    this.code = code;
    this.details = details;
  }
}

class ErrorHandler {
  constructor() {
    this.errorCategories = {
      FILE_FORMAT_ERROR: {
        code: 'FILE_FORMAT_ERROR',
        message: '仅支持 .docx 格式',
        userMessage: '❌ 仅支持 .docx 格式'
      },
      PANDOC_NOT_INSTALLED: {
        code: 'PANDOC_NOT_INSTALLED',
        message: '请先安装 Pandoc',
        userMessage: '❌ 请先安装 Pandoc'
      },
      FILE_TOO_LARGE: {
        code: 'FILE_TOO_LARGE',
        message: '文件过大',
        userMessage: '⚠️ 文件较大（>50MB），是否继续？'
      },
      CONVERSION_FAILED: {
        code: 'CONVERSION_FAILED',
        message: '文档转换失败',
        userMessage: '❌ 文档转换失败，请检查文件'
      },
      API_CALL_FAILED: {
        code: 'API_CALL_FAILED',
        message: 'API 调用失败',
        userMessage: '⚠️ API 调用失败，稍后重试'
      },
      INVALID_PARAMETER: {
        code: 'INVALID_PARAMETER',
        message: '参数无效',
        userMessage: '❌ 参数无效，请检查'
      }
    };
  }

  /**
   * 处理错误
   * @param {Error} error - 错误对象
   * @returns {string} 用户提示消息
   */
  handleError(error) {
    if (error instanceof TranslationError) {
      const category = this.errorCategories[error.code];
      return category ? category.userMessage : '❌ 发生错误';
    }
    
    // 处理系统错误
    if (error.code === 'ENOENT') {
      return '❌ 文件不存在';
    }
    
    if (error.code === 'EACCES') {
      return '❌ 权限不足';
    }
    
    // 默认错误消息
    return '❌ 发生未知错误';
  }

  /**
   * 创建特定错误
   * @param {string} code - 错误代码
   * @param {string} message - 错误消息
   * @param {object} details - 错误详情
   * @returns {TranslationError}
   */
  createError(code, message, details = {}) {
    const category = this.errorCategories[code];
    if (!category) {
      throw new Error(`Unknown error code: ${code}`);
    }
    return new TranslationError(message, code, details);
  }

  /**
   * 验证文件格式
   * @param {string} filename - 文件名
   * @returns {boolean}
   */
  validateFileFormat(filename) {
    return filename.toLowerCase().endsWith('.docx');
  }

  /**
   * 检查文件大小
   * @param {string} filepath - 文件路径
   * @param {number} maxSize - 最大大小（字节）
   * @returns {Promise<boolean>}
   */
  async checkFileSize(filepath, maxSize = 50 * 1024 * 1024) { // 默认 50MB
    const fs = require('fs').promises;
    try {
      const stats = await fs.stat(filepath);
      return stats.size > maxSize;
    } catch (error) {
      return false;
    }
  }
}

module.exports = new ErrorHandler();
module.exports.TranslationError = TranslationError;
