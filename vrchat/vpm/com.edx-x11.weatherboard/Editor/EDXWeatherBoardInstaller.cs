// Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// E_DX Weather Board - VCC package installer (by EDX_X11, GPL-3.0)
//
// The board's UdonSharp scripts are copied from this package into
// Assets/EDX/WeatherBoard/, the same place and the same file GUIDs as the
// .unitypackage. Under Assets they compile in Unity's default assembly, which
// UdonSharp handles with no extra assembly setup. This happens automatically
// when VCC adds or updates the package. Your own edits to those files are
// backed up to Assets/EDX/WeatherBoard/Backup~/ before an update replaces them.
#if UNITY_EDITOR
using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using PackageInfo = UnityEditor.PackageManager.PackageInfo;

[InitializeOnLoad]
internal static class EDXWeatherBoardInstaller
{
    private const string MarkerRelative = "EDX/WeatherBoard/.edx-weatherboard-version";   // dot files are ignored by Unity

    static EDXWeatherBoardInstaller()
    {
        EditorApplication.delayCall += () => Install(false);
    }

    [MenuItem("Tools/E_DX/Weather Board/Reinstall Board Scripts", false, 40)]
    private static void Reinstall()
    {
        Install(true);
    }

    private static void Install(bool force)
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode) return;
        PackageInfo info = PackageInfo.FindForAssembly(typeof(EDXWeatherBoardInstaller).Assembly);
        if (info == null) return;

        string source = Path.Combine(info.resolvedPath, "Installer~", "Assets");
        if (!Directory.Exists(source))
        {
            Debug.LogError("[E_DX Weather Board] The package is incomplete (Installer~ is missing). Reinstall it from VCC.");
            return;
        }

        string marker = Path.Combine(Application.dataPath, MarkerRelative);
        string installed = File.Exists(marker) ? File.ReadAllText(marker).Trim() : null;
        if (!force && installed == info.version) return;

        string backupRoot = Path.Combine(Application.dataPath, "EDX", "WeatherBoard", "Backup~", DateTime.Now.ToString("yyyyMMdd-HHmmss"));
        int copied = 0, backedUp = 0;
        foreach (string file in Directory.GetFiles(source, "*", SearchOption.AllDirectories).OrderBy(f => f, StringComparer.Ordinal))
        {
            string relative = file.Substring(source.Length).TrimStart('/', '\\');
            string destination = Path.Combine(Application.dataPath, relative);
            byte[] bytes = File.ReadAllBytes(file);
            if (File.Exists(destination))
            {
                byte[] current = File.ReadAllBytes(destination);
                if (current.SequenceEqual(bytes)) continue;
                if (!destination.EndsWith(".meta", StringComparison.Ordinal))
                {
                    string backup = Path.Combine(backupRoot, relative);
                    Directory.CreateDirectory(Path.GetDirectoryName(backup));
                    File.WriteAllBytes(backup, current);
                    backedUp++;
                }
            }
            Directory.CreateDirectory(Path.GetDirectoryName(destination));
            File.WriteAllBytes(destination, bytes);
            copied++;
        }

        Directory.CreateDirectory(Path.GetDirectoryName(marker));
        File.WriteAllText(marker, info.version);
        AssetDatabase.Refresh();

        string what = installed == null ? "installed" : (installed == info.version ? "reinstalled" : $"updated from {installed}");
        Debug.Log($"[E_DX Weather Board] {info.version} {what}: {copied} file(s) copied to Assets/EDX/WeatherBoard" +
                  (backedUp > 0 ? $", {backedUp} edited file(s) backed up to Assets/EDX/WeatherBoard/Backup~" : "") + ".");
        if (installed == null && copied > 0)
        {
            EditorUtility.DisplayDialog("E_DX Weather Board",
                "The weather board is installed.\n\nWhen UdonSharp finishes compiling, drag \"EDX Weather Board.prefab\" from Assets/EDX/WeatherBoard into your scene, or use:\nTools > E_DX > Weather Board > Create Weather Board",
                "OK");
        }
    }
}
#endif
