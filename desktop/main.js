const { app, BrowserWindow, dialog } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const { autoUpdater } = require('electron-updater');
const { setupCrashReporter } = require('./crashReporter');

// Initialize local crash reporting before anything else
setupCrashReporter();

let mainWindow;
let backendProcess;

function setupAutoUpdater() {
  autoUpdater.logger = require('electron-log');
  autoUpdater.logger.transports.file.level = 'info';

  autoUpdater.on('update-available', () => {
    dialog.showMessageBox(mainWindow, {
      type: 'info',
      title: 'Update Available',
      message: 'A new version of Conclave is available. Downloading now...'
    });
  });

  autoUpdater.on('update-downloaded', () => {
    dialog.showMessageBox(mainWindow, {
      type: 'info',
      title: 'Update Ready',
      message: 'Update downloaded. Conclave will restart to install it.',
      buttons: ['Restart Now', 'Later']
    }).then((result) => {
      if (result.response === 0) {
        if (backendProcess) backendProcess.kill();
        autoUpdater.quitAndInstall();
      }
    });
  });

  autoUpdater.on('error', (err) => {
    console.error('Update Error:', err);
  });
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    title: "Conclave",
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true
    }
  });

  // In development, we can load localhost:3000
  // In production, we load the exported static Next.js files
  if (app.isPackaged) {
    mainWindow.loadFile(path.join(__dirname, 'frontend-build', 'index.html'));
  } else {
    // Fallback for development if frontend isn't exported yet
    mainWindow.loadURL('http://localhost:3000').catch(() => {
      mainWindow.loadFile(path.join(__dirname, 'frontend-build', 'index.html'));
    });
  }

  // Auto-updater
  if (app.isPackaged) {
    setupAutoUpdater();
    autoUpdater.checkForUpdatesAndNotify();
  }
}

function startBackend() {
  // Find the packaged backend binary
  let backendPath;
  if (app.isPackaged) {
    // In production, it's in resources/backend
    if (process.platform === 'win32') {
      backendPath = path.join(process.resourcesPath, 'backend', 'conclave-backend', 'conclave-backend.exe');
    } else {
      backendPath = path.join(process.resourcesPath, 'backend', 'conclave-backend', 'conclave-backend');
    }
  } else {
    // In dev, assuming we ran PyInstaller already
    if (process.platform === 'win32') {
      backendPath = path.join(__dirname, '..', 'backend', 'dist', 'conclave-backend', 'conclave-backend.exe');
    } else {
      backendPath = path.join(__dirname, '..', 'backend', 'dist', 'conclave-backend', 'conclave-backend');
    }
  }

  console.log("Starting backend at:", backendPath);
  
  backendProcess = spawn(backendPath, [], {
    detached: false,
    env: {
      ...process.env,
      // Pass a dynamic port if needed, hardcoded to 8000 for simplicity now
      PORT: "8000" 
    }
  });

  backendProcess.on('error', (err) => { console.error('Failed to start backend process:', err); });
  backendProcess.stdout.on('data', (data) => {
    console.log(`Backend stdout: ${data}`);
  });

  backendProcess.stderr.on('data', (data) => {
    console.error(`Backend stderr: ${data}`);
  });
}

app.whenReady().then(() => {
  startBackend();
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('will-quit', () => {
  if (backendProcess) {
    backendProcess.kill();
  }
});
