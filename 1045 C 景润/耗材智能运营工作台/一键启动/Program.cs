using System.Diagnostics;
using System.Net.Sockets;
using System.Windows.Forms;

namespace JingrunWorkbenchLauncher;

internal static class Program
{
    private const int WorkbenchPort = 4173;
    private const int MockApiPort = 8710;

    [STAThread]
    private static async Task Main()
    {
        ApplicationConfiguration.Initialize();

        var launcherDirectory = AppContext.BaseDirectory.TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar);
        var projectDirectory = Directory.GetParent(launcherDirectory)?.FullName;
        if (string.IsNullOrWhiteSpace(projectDirectory) || !File.Exists(Path.Combine(projectDirectory, "serve-workbench.js")))
        {
            MessageBox.Show("未找到工作台文件。请保持“景润耗材工作台启动.exe”位于项目的“一键启动”文件夹内。", "启动失败", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return;
        }

        var nodePath = FindNode(launcherDirectory, projectDirectory);
        if (nodePath is null)
        {
            MessageBox.Show("未检测到 Node.js，无法启动本地工作台。请安装 Node.js 后再次双击启动器。", "启动失败", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return;
        }

        try
        {
            if (!await IsPortOpen(WorkbenchPort))
                StartNode(nodePath, Path.Combine(projectDirectory, "serve-workbench.js"), projectDirectory);

            var mockDirectory = Path.Combine(projectDirectory, "mock-api");
            if (!await IsPortOpen(MockApiPort))
                StartNode(nodePath, Path.Combine(mockDirectory, "server.js"), mockDirectory);

            var isReady = await WaitForPort(WorkbenchPort, 8000) && await WaitForPort(MockApiPort, 8000);
            if (!isReady)
            {
                MessageBox.Show("服务未能在 8 秒内启动。请查看工作台目录下的日志文件，确认端口 4173、8710 未被其他程序占用。", "启动超时", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            Process.Start(new ProcessStartInfo("http://127.0.0.1:4173/") { UseShellExecute = true });
        }
        catch (Exception exception)
        {
            MessageBox.Show($"启动工作台时发生错误：\n{exception.Message}", "启动失败", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private static string? FindNode(string launcherDirectory, string projectDirectory)
    {
        var configuredPath = Environment.GetEnvironmentVariable("JINGRUN_NODE_PATH");
        var candidates = new[]
        {
            // 首选随启动器一起分发的便携运行时，复制到另一台电脑后无需安装 Node.js。
            Path.Combine(launcherDirectory, "runtime", "node.exe"),
            configuredPath,
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), "nodejs", "node.exe"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), "nodejs", "node.exe")
        };

        return candidates.FirstOrDefault(path => !string.IsNullOrWhiteSpace(path) && File.Exists(path));
    }

    private static void StartNode(string nodePath, string scriptPath, string workingDirectory)
    {
        var startInfo = new ProcessStartInfo
        {
            FileName = nodePath,
            WorkingDirectory = workingDirectory,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        startInfo.ArgumentList.Add(scriptPath);
        Process.Start(startInfo);
    }

    private static async Task<bool> WaitForPort(int port, int timeoutMilliseconds)
    {
        var endAt = DateTime.UtcNow.AddMilliseconds(timeoutMilliseconds);
        while (DateTime.UtcNow < endAt)
        {
            if (await IsPortOpen(port)) return true;
            await Task.Delay(250);
        }
        return false;
    }

    private static async Task<bool> IsPortOpen(int port)
    {
        using var client = new TcpClient();
        try
        {
            await client.ConnectAsync("127.0.0.1", port).WaitAsync(TimeSpan.FromMilliseconds(300));
            return true;
        }
        catch
        {
            return false;
        }
    }
}
