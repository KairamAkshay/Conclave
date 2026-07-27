"""
Conclave — Hardware Scanner Service

Cross-platform hardware detection for Windows, macOS, and Linux.
Detects CPU, RAM, GPU/VRAM, CUDA, Disk, OS, and Ollama service state.

All detection is fault-tolerant: if a subsystem cannot be read, it returns
None rather than raising, so a partial scan is always returned.
"""

import json
import logging
import platform
import subprocess
import sys
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger(__name__)


# ── Data Containers ───────────────────────────────────────────────────────────

@dataclass
class CPUData:
    name: Optional[str] = None
    cores_physical: Optional[int] = None
    cores_logical: Optional[int] = None
    frequency_mhz: Optional[float] = None
    usage_percent: Optional[float] = None


@dataclass
class GPUData:
    available: bool = False
    name: Optional[str] = None
    vram_total_gb: Optional[float] = None
    vram_free_gb: Optional[float] = None
    cuda_available: bool = False
    cuda_version: Optional[str] = None
    cuda_device_count: int = 0


@dataclass
class MemoryData:
    total_gb: Optional[float] = None
    available_gb: Optional[float] = None
    usage_percent: Optional[float] = None


@dataclass
class DiskData:
    total_gb: Optional[float] = None
    free_gb: Optional[float] = None


@dataclass
class OllamaData:
    installed: bool = False
    version: Optional[str] = None
    running: bool = False
    models_count: int = 0


@dataclass
class HardwareScanData:
    """Complete hardware scan result."""
    # System
    os_name: str = ""
    os_version: str = ""
    os_architecture: Optional[str] = None
    hostname: Optional[str] = None
    python_version: Optional[str] = None
    # Subsystems
    cpu: CPUData = field(default_factory=CPUData)
    gpu: GPUData = field(default_factory=GPUData)
    memory: MemoryData = field(default_factory=MemoryData)
    disk: DiskData = field(default_factory=DiskData)
    ollama: OllamaData = field(default_factory=OllamaData)
    # Errors encountered during scan (non-fatal)
    scan_errors: list[str] = field(default_factory=list)


# ── Scanner ───────────────────────────────────────────────────────────────────

class HardwareScanner:
    """
    Detects system hardware capabilities in a fault-tolerant, cross-platform way.
    Each subsystem scanner catches its own exceptions so a failure in one
    does not abort the entire scan.
    """

    def scan(self) -> HardwareScanData:
        """
        Perform a full hardware scan and return a HardwareScanData result.
        Always returns a result; errors are captured in scan_errors.
        """
        logger.info("Starting hardware scan...")
        result = HardwareScanData()

        self._scan_system(result)
        self._scan_cpu(result)
        self._scan_memory(result)
        self._scan_disk(result)
        self._scan_gpu(result)
        self._scan_ollama(result)

        logger.info(
            "Hardware scan complete. Errors: %d", len(result.scan_errors)
        )
        return result

    # ── System ────────────────────────────────────────────────────────────────

    def _scan_system(self, data: HardwareScanData) -> None:
        try:
            import socket
            data.os_name = platform.system()
            data.os_version = platform.version()
            data.os_architecture = platform.machine()
            data.hostname = socket.gethostname()
            data.python_version = sys.version.split()[0]
        except Exception as e:
            self._record_error(data, "system", e)

    # ── CPU ───────────────────────────────────────────────────────────────────

    def _scan_cpu(self, data: HardwareScanData) -> None:
        try:
            import psutil
            data.cpu.cores_physical = psutil.cpu_count(logical=False)
            data.cpu.cores_logical = psutil.cpu_count(logical=True)
            freq = psutil.cpu_freq()
            if freq:
                data.cpu.frequency_mhz = round(freq.current, 1)
            # Take a 0.1s sample for CPU usage
            data.cpu.usage_percent = psutil.cpu_percent(interval=0.1)
        except Exception as e:
            self._record_error(data, "cpu_psutil", e)

        # CPU name — platform-specific
        try:
            data.cpu.name = self._get_cpu_name()
        except Exception as e:
            self._record_error(data, "cpu_name", e)

    def _get_cpu_name(self) -> Optional[str]:
        system = platform.system()
        if system == "Windows":
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            )
            name, _ = winreg.QueryValueEx(key, "ProcessorNameString")
            winreg.CloseKey(key)
            return str(name).strip()
        elif system == "Darwin":
            result = subprocess.run(
                ["sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True, text=True, timeout=5
            )
            return result.stdout.strip() or None
        elif system == "Linux":
            with open("/proc/cpuinfo", "r") as f:
                for line in f:
                    if "model name" in line:
                        return line.split(":")[1].strip()
        return platform.processor() or None

    # ── Memory ────────────────────────────────────────────────────────────────

    def _scan_memory(self, data: HardwareScanData) -> None:
        try:
            import psutil
            mem = psutil.virtual_memory()
            data.memory.total_gb = round(mem.total / (1024 ** 3), 2)
            data.memory.available_gb = round(mem.available / (1024 ** 3), 2)
            data.memory.usage_percent = mem.percent
        except Exception as e:
            self._record_error(data, "memory", e)

    # ── Disk ──────────────────────────────────────────────────────────────────

    def _scan_disk(self, data: HardwareScanData) -> None:
        try:
            import psutil
            # Use root partition on Linux/Mac, C:\ on Windows
            path = "C:\\" if platform.system() == "Windows" else "/"
            disk = psutil.disk_usage(path)
            data.disk.total_gb = round(disk.total / (1024 ** 3), 2)
            data.disk.free_gb = round(disk.free / (1024 ** 3), 2)
        except Exception as e:
            self._record_error(data, "disk", e)

    # ── GPU ───────────────────────────────────────────────────────────────────

    def _scan_gpu(self, data: HardwareScanData) -> None:
        """
        Try multiple GPU detection strategies in order of preference:
        1. py3nvml  — NVIDIA only, most accurate VRAM
        2. GPUtil   — NVIDIA via nvidia-smi subprocess
        3. Fallback for Apple Silicon / AMD
        """
        # Strategy 1: py3nvml (NVIDIA CUDA)
        if self._scan_gpu_nvml(data):
            return

        # Strategy 2: GPUtil (NVIDIA via nvidia-smi)
        if self._scan_gpu_gputil(data):
            return

        # Strategy 3: Apple Silicon MPS
        self._scan_gpu_apple(data)

    def _scan_gpu_nvml(self, data: HardwareScanData) -> bool:
        """Returns True if NVML detected a GPU successfully."""
        try:
            import pynvml
            pynvml.nvmlInit()
            count = pynvml.nvmlDeviceGetCount()
            if count == 0:
                pynvml.nvmlShutdown()
                return False

            # Use first GPU for primary stats
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)

            data.gpu.available = True
            data.gpu.name = pynvml.nvmlDeviceGetName(handle)
            if isinstance(data.gpu.name, bytes):
                data.gpu.name = data.gpu.name.decode("utf-8")
            data.gpu.vram_total_gb = round(mem_info.total / (1024 ** 3), 2)
            data.gpu.vram_free_gb = round(mem_info.free / (1024 ** 3), 2)
            data.gpu.cuda_available = True
            data.gpu.cuda_device_count = count

            # CUDA version from driver
            try:
                driver_version = pynvml.nvmlSystemGetDriverVersion()
                if isinstance(driver_version, bytes):
                    driver_version = driver_version.decode("utf-8")
                data.gpu.cuda_version = driver_version
            except Exception:
                pass

            pynvml.nvmlShutdown()
            logger.debug("GPU detected via NVML: %s", data.gpu.name)
            return True

        except Exception as e:
            logger.debug("NVML not available: %s", e)
            return False

    def _scan_gpu_gputil(self, data: HardwareScanData) -> bool:
        """Returns True if GPUtil detected a GPU successfully."""
        try:
            import GPUtil
            gpus = GPUtil.getGPUs()
            if not gpus:
                return False

            gpu = gpus[0]
            data.gpu.available = True
            data.gpu.name = gpu.name
            data.gpu.vram_total_gb = round(gpu.memoryTotal / 1024, 2)
            data.gpu.vram_free_gb = round(gpu.memoryFree / 1024, 2)
            data.gpu.cuda_available = True
            data.gpu.cuda_device_count = len(gpus)
            logger.debug("GPU detected via GPUtil: %s", data.gpu.name)
            return True

        except Exception as e:
            logger.debug("GPUtil not available: %s", e)
            return False

    def _scan_gpu_apple(self, data: HardwareScanData) -> None:
        """Detect Apple Silicon MPS GPU."""
        try:
            if platform.system() != "Darwin":
                return
            result = subprocess.run(
                ["system_profiler", "SPDisplaysDataType"],
                capture_output=True, text=True, timeout=10
            )
            output = result.stdout
            if "Apple M" in output or "Metal" in output:
                # Apple Silicon — unified memory, no dedicated VRAM
                data.gpu.available = True
                # Extract chip name
                for line in output.splitlines():
                    if "Chipset Model" in line:
                        data.gpu.name = line.split(":")[1].strip()
                        break
                data.gpu.cuda_available = False
                logger.debug("Apple Silicon GPU detected")
        except Exception as e:
            logger.debug("Apple GPU detection failed: %s", e)

    # ── Ollama ────────────────────────────────────────────────────────────────

    def _scan_ollama(self, data: HardwareScanData) -> None:
        """Detect Ollama installation and whether it's currently running."""
        # Check if ollama binary exists
        try:
            result = subprocess.run(
                ["ollama", "--version"],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                data.ollama.installed = True
                version_line = result.stdout.strip() or result.stderr.strip()
                # Extract version number e.g. "ollama version is 0.1.44"
                parts = version_line.split()
                if parts:
                    data.ollama.version = parts[-1]
        except FileNotFoundError:
            logger.debug("Ollama binary not found in PATH")
        except Exception as e:
            self._record_error(data, "ollama_version", e)

        # Check if Ollama HTTP API is running
        try:
            import urllib.request
            from app.core.config import settings
            req = urllib.request.urlopen(
                f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=3
            )
            if req.status == 200:
                data.ollama.running = True
                import json as _json
                body = _json.loads(req.read().decode())
                data.ollama.models_count = len(body.get("models", []))
        except Exception:
            logger.debug("Ollama HTTP API not reachable")

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _record_error(data: HardwareScanData, subsystem: str, exc: Exception) -> None:
        msg = f"{subsystem}: {type(exc).__name__}: {exc}"
        data.scan_errors.append(msg)
        logger.warning("Hardware scan warning [%s]: %s", subsystem, exc)

    def to_raw_json(self, data: HardwareScanData) -> str:
        """Serialize scan data to JSON string for DB storage."""
        import dataclasses
        return json.dumps(dataclasses.asdict(data), default=str)
