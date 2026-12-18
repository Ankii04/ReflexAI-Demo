using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Automation;

// A fixed task on a newly started Microsoft Calculator. No arbitrary typing.
internal static class PrivateCalculator {
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern short GetAsyncKeyState(int key);
    static bool BelongsToCalculator(AutomationElement element) {
        if (element == null || element.Current.IsOffscreen || !element.Current.IsEnabled) return false;
        using (var p = Process.GetProcessById(element.Current.ProcessId)) {
            string path = p.MainModule.FileName;
            string prefix = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles),
                @"WindowsApps\Microsoft.WindowsCalculator_");
            return path.StartsWith(prefix, StringComparison.OrdinalIgnoreCase)
                && (p.ProcessName.Equals("CalculatorApp",StringComparison.OrdinalIgnoreCase)
                  || p.ProcessName.Equals("Calculator",StringComparison.OrdinalIgnoreCase));
        }
    }
    static AutomationElement Find(IntPtr hwnd, string id) {
        return AutomationElement.FromHandle(hwnd).FindFirst(TreeScope.Descendants,
            new PropertyCondition(AutomationElement.AutomationIdProperty,id));
    }
    static void Check(IntPtr hwnd, AutomationElement target, int pid) {
        if (!BelongsToCalculator(target) || target.Current.ProcessId != pid ||
            GetForegroundWindow()!=hwnd || GetAsyncKeyState(0x77)<0)
            throw new InvalidOperationException("Calculator focus or identity changed");
    }
    public static void Run() {
        foreach (string name in new[]{"CalculatorApp","Calculator","calc"})
            if (Process.GetProcessesByName(name).Length>0)
                throw new InvalidOperationException("Close existing Calculator before this demo");
        Process.Start(Path.Combine(Environment.SystemDirectory,"calc.exe"));
        IntPtr hwnd=IntPtr.Zero;
        int pid=0;
        for (int n=0;n<80;n++) {
            Thread.Sleep(75);
            hwnd=GetForegroundWindow();
            if (hwnd==IntPtr.Zero) continue;
            var root=AutomationElement.FromHandle(hwnd);
            using (var app=Process.GetProcessById(root.Current.ProcessId)) {
                if (app.ProcessName!="CalculatorApp" && app.ProcessName!="Calculator" &&
                    !(app.ProcessName=="ApplicationFrameHost" && root.Current.Name=="Calculator"))
                    continue;
            }
            var result=Find(hwnd,"CalculatorResults");
            if (BelongsToCalculator(result)) {
                pid=result.Current.ProcessId;
                break;
            }
        }
        if (pid==0) throw new InvalidOperationException("No supported foreground Calculator");
        foreach (var id in new[]{"clearButton","num2Button","num4Button","num5Button",
                                  "multiplyButton","num1Button","num8Button","equalButton"}) {
            var target=Find(hwnd,id);
            Check(hwnd,target,pid);
            ((InvokePattern)target.GetCurrentPattern(InvokePattern.Pattern)).Invoke();
            Thread.Sleep(70);
        }
        for(int n=0;n<15;n++) {
            var result=Find(hwnd,"CalculatorResults");
            Check(hwnd,result,pid);
            if (System.Text.RegularExpressions.Regex.IsMatch(result.Current.Name,@"^[^0-9+\-]*4[, .\u00a0\u202f]?410\s*$")) {
                Console.WriteLine("Verified: 245 x 18 = 4410");
                return;
            }
            Thread.Sleep(75);
        }
        throw new InvalidOperationException("Result not verified");
    }
}
