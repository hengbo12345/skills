const { exec } = require('child_process');
const fs = require('fs');
const path = require('path');

class PandocWrapper {
  constructor() {
    this.execPath = 'pandoc';
  }

  async wordToMarkdown(inputPath, outputPath, mediaDir) {
    const command = `${this.execPath} "${inputPath}" -t markdown -o "${outputPath}" --extract-media="${mediaDir}" --quiet`;
    return this._exec(command);
  }

  async markdownToWord(inputPath, outputPath) {
    const command = `${this.execPath} "${inputPath}" -f markdown -o "${outputPath}" --quiet`;
    return this._exec(command);
  }

  async isAvailable() {
    try {
      await this._exec(`${this.execPath} --version`);
      return true;
    } catch (error) {
      return false;
    }
  }

  async getVersion() {
    const { stdout } = await this._exec(`${this.execPath} --version`);
    return stdout.split('\n')[0];
  }

  _exec(command) {
    return new Promise((resolve, reject) => {
      exec(command, (error, stdout, stderr) => {
        if (error) {
          reject(new Error(`Pandoc error: ${stderr || error.message}`));
        } else {
          resolve({ stdout, stderr });
        }
      });
    });
  }
}

module.exports = new PandocWrapper();
