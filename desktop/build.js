const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

console.log("=== Conclave Desktop Builder ===");

const backendDir = path.join(__dirname, '..', 'backend');
const frontendDir = path.join(__dirname, '..', 'frontend');
const desktopDir = __dirname;

function run(cmd, cwd = desktopDir) {
  console.log(`\n> Running: ${cmd}`);
  execSync(cmd, { cwd, stdio: 'inherit' });
}

try {
  // 1. Build PyInstaller Backend
  console.log("\n[1/3] Building Python Backend (PyInstaller)...");
  // Assuming Windows for local build, change python path if needed. 
  // We use the virtual env python to ensure all packages are found.
  const pythonPath = process.platform === 'win32' 
    ? path.join(backendDir, 'venv', 'Scripts', 'python')
    : path.join(backendDir, 'venv', 'bin', 'python');
  
  run(`"${pythonPath}" -m PyInstaller build.spec --clean -y`, backendDir);

  // 2. Export Next.js Frontend
  console.log("\n[2/3] Building Next.js Frontend (Static Export)...");
  // Ensure next.config.ts has output: 'export' instead of 'standalone' for Electron
  const nextConfigPath = path.join(frontendDir, 'next.config.ts');
  let config = fs.readFileSync(nextConfigPath, 'utf8');
  if (config.includes('output: "standalone"')) {
      config = config.replace('output: "standalone"', 'output: "export"');
      fs.writeFileSync(nextConfigPath, config);
  }

  run("npm run build", frontendDir);

  // Copy exported 'out' folder to 'desktop/frontend-build'
  const sourceOut = path.join(frontendDir, 'out');
  const destOut = path.join(desktopDir, 'frontend-build');
  
  console.log(`Copying frontend build from ${sourceOut} to ${destOut}`);
  // Cross-platform copy
  if (process.platform === 'win32') {
    // If it exists, remove it
    if (fs.existsSync(destOut)) {
        run(`rmdir /s /q "${destOut}"`);
    }
    run(`xcopy "${sourceOut}" "${destOut}" /E /I /H /Y`);
  } else {
    run(`rm -rf "${destOut}"`);
    run(`cp -R "${sourceOut}" "${destOut}"`);
  }

  // 3. Build Electron App
  console.log("\n[3/3] Packaging Electron Application...");
  run("npm install", desktopDir);
  run("npm run dist", desktopDir);

  console.log("\n=== Build Complete! Installer is in desktop/dist ===");

} catch (error) {
  console.error("\nBuild Failed!");
  process.exit(1);
}
