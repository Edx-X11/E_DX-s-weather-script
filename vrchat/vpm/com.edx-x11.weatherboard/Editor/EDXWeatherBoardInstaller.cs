// Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// EDX Live Weather Board - VCC package installer (by Maddie/Matta (E_DX), GPL-3.0)
//
// The board's UdonSharp scripts are copied from this package into
// Assets/EDX Assets/Weather Board/, the same place and the same file GUIDs as the
// .unitypackage. Under Assets they compile in Unity's default assembly, which
// UdonSharp handles with no extra assembly setup. This happens automatically
// when VCC adds or updates the package. Your own edits to those files are
// backed up to Assets/EDX Assets/Weather Board/Backup~/ before an update replaces them.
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
    private const string MarkerRelative = "EDX Assets/Weather Board/.edx-weatherboard-version";   // dot files are ignored by Unity
    private const string OldFolder = "Assets/EDX/WeatherBoard";
    private const string HomeFolder = "Assets/EDX Assets/Weather Board";

    static EDXWeatherBoardInstaller()
    {
        EditorApplication.delayCall += () => Install(false);
    }

    [MenuItem("EDX Assets/Weather Board/Reinstall Board Scripts", false, 40)]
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
            Debug.LogError("[EDX Assets] The package is incomplete (Installer~ is missing). Reinstall it from VCC.");
            return;
        }

        // Older versions used Assets/EDX/WeatherBoard: move it first (keeps file IDs), or the
        // copy below would put a second board with the same IDs next to it.
        if (AssetDatabase.IsValidFolder(OldFolder) && !AssetDatabase.IsValidFolder(HomeFolder))
        {
            if (!AssetDatabase.IsValidFolder("Assets/EDX Assets")) AssetDatabase.CreateFolder("Assets", "EDX Assets");
            string moveError = AssetDatabase.MoveAsset(OldFolder, HomeFolder);
            if (!string.IsNullOrEmpty(moveError))
            {
                Debug.LogError("[EDX Assets] Couldn't move " + OldFolder + ": " + moveError + ". Delete it, then use EDX Assets > Weather Board > Reinstall Board Scripts.");
                return;
            }
        }

        string marker = Path.Combine(Application.dataPath, MarkerRelative);
        string installed = File.Exists(marker) ? File.ReadAllText(marker).Trim() : null;
        if (!force && installed == info.version) return;

        string backupRoot = Path.Combine(Application.dataPath, "EDX Assets", "Weather Board", "Backup~", DateTime.Now.ToString("yyyyMMdd-HHmmss"));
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
        Debug.Log($"[EDX Assets] {info.version} {what}: {copied} file(s) copied to Assets/EDX Assets/Weather Board" +
                  (backedUp > 0 ? $", {backedUp} edited file(s) backed up to Assets/EDX Assets/Weather Board/Backup~" : "") + ".");
        if (installed == null && copied > 0)
        {
            EditorUtility.DisplayDialog("EDX Assets: Weather Board",
                "The weather board is installed.\n\nWhen UdonSharp finishes compiling, drag \"EDX Weather Board.prefab\" from Assets/EDX Assets/Weather Board into your scene, or use the new EDX Assets menu:\nEDX Assets > Weather Board > Create Weather Board",
                "OK");
        }
    }
}
#endif
