// ~/.openclaw/workspace/skills/translation-workflow/utils/wrapper.js

const { exec } = require('child_process');
const path = require('path');
const fs = require('fs');

class PythonWrapper {
  constructor() {
    this.pythonExec = 'python3';
  }

  /**
   * 执行 Python 脚本
   * @param {string} scriptName - Python 脚本文件名（相对于 utils/ 目录）
   * @param {string[]} args - 命令行参数
   * @returns {Promise<any>} - 解析后的 JSON 结果
   */
  async execute(scriptName, args = []) {
    const scriptPath = path.join(__dirname, scriptName);
    const command = `${this.pythonExec} ${scriptPath} ${args.join(' ')}`;
    
    try {
      const { stdout, stderr } = await this._exec(command);
      
      // 解析 JSON 输出
      const result = JSON.parse(stdout);
      
      // 如果有错误，抛出异常
      if (result.error) {
        throw new Error(`Python script error: ${result.error}`);
      }
      
      return result;
    } catch (error) {
      if (error.message.includes('JSON parse error')) {
        throw new Error(`Failed to parse Python output as JSON: ${error.message}`);
      }
      throw error;
    }
  }

  /**
   * 执行命令
   * @private
   * @param {string} command - 要执行的命令
   * @returns {Promise<{stdout: string, stderr: string}>}
   */
  _exec(command) {
    return new Promise((resolve, reject) => {
      exec(command, { encoding: 'utf8' }, (error, stdout, stderr) => {
        if (error) {
          reject(new Error(`Python execution error: ${stderr || error.message}`));
        } else {
          resolve({ stdout, stderr });
        }
      });
    });
  }

  /**
   * 检查 Python 是否可用
   * @returns {Promise<boolean>}
   */
  async isAvailable() {
    try {
      await this._exec(`${this.pythonExec} --version`);
      return true;
    } catch (error) {
      return false;
    }
  }
}

module.exports = new PythonWrapper();
