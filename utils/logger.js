// ~/.openclaw/workspace/skills/translation-workflow/utils/logger.js

const fs = require('fs').promises;
const path = require('path');

class Logger {
  constructor(sessionId) {
    this.sessionId = sessionId;
    this.logDir = `/tmp/openclaw-translation-workflow/${sessionId}/logs`;
    this.logs = {
      session: null,
      conversion: null,
      translation: null,
      proofreading: null
    };
  }

  /**
   * 初始化日志
   * @returns {Promise<void>}
   */
  async init() {
    await fs.mkdir(this.logDir, { recursive: true });
    
    // 创建日志文件
    this.logs.session = fs.open(path.join(this.logDir, 'session.log'), 'a');
    this.logs.conversion = fs.open(path.join(this.logDir, 'conversion.log'), 'a');
    this.logs.translation = fs.open(path.join(this.logDir, 'translation.log'), 'a');
    this.logs.proofreading = fs.open(path.join(this.logDir, 'proofreading.log'), 'a');
  }

  /**
   * 记录日志
   * @param {string} level - 日志级别
   * @param {string} logType - 日志类型
   * @param {string} message - 日志消息
   * @returns {Promise<void>}
   */
  async log(level, logType, message) {
    const timestamp = new Date().toISOString().replace('T', ' ').substring(0, 19);
    const logMessage = `[${timestamp}] [${level}] ${message}\n`;
    
    const logFile = this.logs[logType];
    if (logFile) {
      await logFile.write(logMessage);
    }
  }

  /**
   * 记录 INFO 日志
   * @param {string} logType - 日志类型
   * @param {string} message - 日志消息
   */
  async info(logType, message) {
    await this.log('INFO', logType, message);
  }

  /**
   * 记录 ERROR 日志
   * @param {string} logType - 日志类型
   * @param {string} message - 日志消息
   */
  async error(logType, message) {
    await this.log('ERROR', logType, message);
  }

  /**
   * 记录 WARNING 日志
   * @param {string} logType - 日志类型
   * @param {string} message - 日志消息
   */
  async warn(logType, message) {
    await this.log('WARNING', logType, message);
  }

  /**
   * 关闭日志
   * @returns {Promise<void>}
   */
  async close() {
    for (const logFile of Object.values(this.logs)) {
      if (logFile) {
        await logFile.close();
      }
    }
  }
}

module.exports = Logger;
