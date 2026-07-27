const { app } = require('electron');
const fs = require('fs');
const path = require('path');

function setupCrashReporter() {
  const crashLogsDir = path.join(app.getPath('userData'), 'crash-logs');
  
  if (!fs.existsSync(crashLogsDir)) {
    fs.mkdirSync(crashLogsDir, { recursive: true });
  }

  const logCrash = (type, error) => {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const logPath = path.join(crashLogsDir, `crash-${timestamp}.log`);
    const content = `[${type}]\nTime: ${new Date().toISOString()}\nPlatform: ${process.platform}\nVersion: ${app.getVersion()}\n\nError: ${error?.stack || error}`;
    
    try {
      fs.writeFileSync(logPath, content, 'utf8');
      console.error(`Crash saved to: ${logPath}`);
    } catch (e) {
      console.error('Failed to write crash log', e);
    }
  };

  process.on('uncaughtException', (error) => {
    logCrash('uncaughtException', error);
  });

  process.on('unhandledRejection', (reason, promise) => {
    logCrash('unhandledRejection', reason);
  });

  app.on('render-process-gone', (event, webContents, details) => {
    logCrash('render-process-gone', `Reason: ${details.reason}, ExitCode: ${details.exitCode}`);
  });

  app.on('child-process-gone', (event, details) => {
    logCrash('child-process-gone', `Type: ${details.type}, Reason: ${details.reason}, ExitCode: ${details.exitCode}`);
  });
}

module.exports = { setupCrashReporter };
