// Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// Editor tool for E_DX's Weather Board.
//   EDX Assets > Weather Board > Create Weather Board   (also GameObject > EDX Assets > Weather Board)
// Builds a world-space canvas set up for VRChat (VRC UI Shape, Default layer,
// no button navigation), adds the EDXWeatherBoard Udon script and wires every
// field and button.
// When the project opens it makes the script's UdonSharp program asset and saves
// the board as a prefab, "EDX Weather Board.prefab", next to the script: drag it
// into any scene. Create Weather Board places a linked copy of that prefab.
#if UNITY_EDITOR
using System.IO;
using UdonSharp;
using UdonSharp.Compiler;
using UdonSharpEditor;
using UnityEditor;
using UnityEditor.Events;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Events;
using UnityEngine.UI;
using VRC.SDK3.Components;
using VRC.Udon;

[InitializeOnLoad]
public static class EDXWeatherBoardBuilder
{
    private const float Width = 1200f;
    private const float Height = 840f;
    private const float MetresPerPixel = 0.0015f;   // 1.8 m x 1.2 m

    private static readonly Color Background = new Color32(0x16, 0x0C, 0x12, 0xFF);   // solid: nothing behind the board shows through
    private static readonly Color Panel = new Color32(0x24, 0x13, 0x1B, 0xFF);
    private static readonly Color Rose = new Color32(0xE7, 0xA3, 0xAD, 0xFF);
    private static readonly Color TextMain = new Color32(0xF1, 0xDF, 0xE3, 0xFF);
    private static readonly Color TextDim = new Color32(0xB9, 0xA0, 0xA7, 0xFF);
    private static readonly Color ButtonColor = new Color32(0x33, 0x1A, 0x26, 0xFF);

    private static Font _font;

    // Bump this when the board's layout or wiring changes: the prefab is rebuilt
    // automatically (same file, same GUID, so boards already in scenes update too).
    private const string LayoutVersion = "2";   // 2: fixed-size temperature, solid background
    private const string PrefabName = "EDX Weather Board.prefab";
    // The layout version lives inside the prefab, as a hidden EditorOnly child (VRChat strips
    // EditorOnly objects from uploads), so a prefab shipped in a package is recognised as current.
    private const string LayoutMarkerPrefix = "_EDX Layout ";

    // On load: make the program asset, then the prefab, so both are ready to use.
    static EDXWeatherBoardBuilder()
    {
        EditorApplication.delayCall += () =>
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            MoveOldFolder();
            if (EnsureProgramAsset(false) == null) { QueueSetup(false); return; }
            if (!PrefabIsCurrent()) BuildPrefab(false);
        };
    }

    // ------------------------------------------------------------ waiting for UdonSharp

    private const double SetupTimeoutSeconds = 90;
    private static double _setupDeadline, _nextCheck, _nudgedAt;
    private static int _nudges;   // each nudge recompiles every UdonSharp script, so only a few
    private static bool _setupQueued, _createWhenReady;

    /// UdonSharp registers a new program asset a little after it's created. Rather than
    /// asking the person to try again, wait for it and finish the job by ourselves.
    private static void QueueSetup(bool createBoard)
    {
        _createWhenReady |= createBoard;
        if (_setupQueued) return;
        _setupQueued = true;
        double now = EditorApplication.timeSinceStartup;
        _setupDeadline = now + SetupTimeoutSeconds;
        _nextCheck = now + 1;
        _nudgedAt = 0;
        _nudges = 0;
        EditorApplication.update += SetupTick;
        Debug.Log("[EDX Assets] Setting up the weather board while UdonSharp gets ready" +
                  (createBoard ? "; it will appear in your scene by itself in a moment." : "..."));
    }

    private static void SetupTick()
    {
        double now = EditorApplication.timeSinceStartup;
        if (now < _nextCheck || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
        _nextCheck = now + 1;
        if (EditorApplication.isPlayingOrWillChangePlaymode) return;

        if (UdonSharpEditorUtility.GetUdonSharpProgramAsset(typeof(EDXWeatherBoard)) == null)
        {
            if (now > _setupDeadline)
            {
                StopSetup();
                Debug.LogWarning("[EDX Assets] UdonSharp hasn't picked up the weather board yet. Select " + BoardFolder() +
                                 "/EDXWeatherBoard.asset, click 'Compile All UdonSharp Programs' in the Inspector, " +
                                 "then use EDX Assets > Weather Board > Create Weather Board.");
                return;
            }
            if (_nudges < 3 && (_nudgedAt == 0 || now - _nudgedAt > 15)) NudgeUdonSharp(now);
            return;
        }

        bool create = _createWhenReady;
        StopSetup();
        if (!PrefabIsCurrent() && !BuildPrefab(false)) return;
        if (create) CreateBoard();
    }

    private static void StopSetup()
    {
        EditorApplication.update -= SetupTick;
        _setupQueued = false;
        _createWhenReady = false;
    }

    /// Ask UdonSharp to look again: clear its program-asset cache if this version has one
    /// (found by name, so a version without it is simply skipped), then compile.
    private static void NudgeUdonSharp(double now)
    {
        _nudgedAt = now;
        _nudges++;
        try
        {
            var clear = typeof(UdonSharpProgramAsset).GetMethod("ClearProgramAssetCache",
                System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic);
            if (clear != null && clear.GetParameters().Length == 0) clear.Invoke(null, null);
        }
        catch (System.Exception e)
        {
            Debug.LogWarning("[EDX Assets] Couldn't refresh UdonSharp's program list: " + e.Message);
        }
        AssetDatabase.Refresh();
        try { UdonSharpCompilerV1.CompileSync(); }
        catch (System.Exception e) { Debug.LogWarning("[EDX Assets] UdonSharp compile didn't run: " + e.Message); }
    }

    // ------------------------------------------------------------ menus

    [MenuItem("EDX Assets/Weather Board/Create Weather Board", false, 0)]
    [MenuItem("GameObject/EDX Assets/Weather Board", false, 10)]
    public static void CreateBoard()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode)
        {
            EditorUtility.DisplayDialog("EDX Assets: Weather Board", "Leave Play Mode first.", "OK");
            return;
        }
        if (EnsureProgramAsset(true) == null)
        {
            QueueSetup(true);   // finishes by itself as soon as UdonSharp is ready
            return;
        }
        if (!PrefabIsCurrent() && !BuildPrefab(true)) return;

        // A linked copy of the prefab, so later prefab updates reach this board too
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath());
        var board = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
        Undo.RegisterCreatedObjectUndo(board, "Create E_DX Weather Board");
        PlaceInFrontOfSceneCamera(board.transform);
        EnsureEventSystem();
        EditorSceneManager.MarkSceneDirty(board.scene);
        Selection.activeGameObject = board;
        EditorGUIUtility.PingObject(board);
        Debug.Log("[EDX Assets] Added to the scene. Press Play (ClientSim) or Build & Test to see live weather. " +
                  "You can also drag \"" + PrefabPath() + "\" into any scene.");
    }

    [MenuItem("EDX Assets/Weather Board/Rebuild Weather Board Prefab", false, 1)]
    public static void RebuildPrefabMenu()
    {
        if (EnsureProgramAsset(true) == null) { QueueSetup(false); return; }
        if (BuildPrefab(true)) SelectPrefab();
    }

    [MenuItem("EDX Assets/Weather Board/Show Weather Board Prefab", false, 2)]
    public static void SelectPrefab()
    {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath());
        if (prefab == null)
        {
            EditorUtility.DisplayDialog("EDX Assets: Weather Board", "The prefab hasn't been made yet. Use Rebuild Weather Board Prefab.", "OK");
            return;
        }
        Selection.activeObject = prefab;
        EditorGUIUtility.PingObject(prefab);
    }

    [MenuItem("EDX Assets/Weather Board/Open Weather Data Page", false, 20)]
    public static void OpenDataPage()
    {
        Application.OpenURL("https://edx-x11.github.io/E_DX-s-weather-script/");
    }

    [MenuItem("EDX Assets/Show EDX Assets Folder", false, 100)]
    public static void ShowFolder()
    {
        var folder = AssetDatabase.LoadAssetAtPath<Object>(RootFolder);
        if (folder != null) { Selection.activeObject = folder; EditorGUIUtility.PingObject(folder); }
    }

    [MenuItem("EDX Assets/Help and Source (GitHub)", false, 101)]
    public static void OpenHelp()
    {
        Application.OpenURL("https://github.com/Edx-X11/E_DX-s-weather-script#setup-vrchat-world-unity");
    }

    // ------------------------------------------------------------ folder

    private const string RootFolder = "Assets/EDX Assets";
    private const string HomeFolder = RootFolder + "/Weather Board";
    private const string OldFolder = "Assets/EDX/WeatherBoard";

    /// Older versions lived in Assets/EDX/WeatherBoard. Move that folder (same file IDs,
    /// so scenes and prefabs keep working) instead of leaving two copies of the board.
    private static void MoveOldFolder()
    {
        if (!AssetDatabase.IsValidFolder(OldFolder) || AssetDatabase.IsValidFolder(HomeFolder)) return;
        if (!AssetDatabase.IsValidFolder(RootFolder)) AssetDatabase.CreateFolder("Assets", "EDX Assets");
        string error = AssetDatabase.MoveAsset(OldFolder, HomeFolder);
        if (!string.IsNullOrEmpty(error))
        {
            Debug.LogWarning("[EDX Assets] Couldn't move " + OldFolder + " to " + HomeFolder + ": " + error);
            return;
        }
        if (AssetDatabase.FindAssets("", new[] { "Assets/EDX" }).Length == 0) AssetDatabase.DeleteAsset("Assets/EDX");
        Debug.Log("[EDX Assets] Moved the weather board to " + HomeFolder + ".");
    }

    // ------------------------------------------------------------ prefab

    private static string BoardFolder()
    {
        string scriptPath = FindBoardScriptPath();
        return scriptPath == null ? HomeFolder : Path.GetDirectoryName(scriptPath).Replace('\\', '/');
    }

    private static string PrefabPath()
    {
        return BoardFolder() + "/" + PrefabName;
    }

    private static bool PrefabIsCurrent()
    {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath());
        return prefab != null && prefab.transform.Find(LayoutMarkerPrefix + LayoutVersion) != null;
    }

    /// Builds the board in a hidden preview scene and saves it as the prefab.
    /// Saving over an existing prefab keeps its GUID, so boards in scenes stay linked.
    private static bool BuildPrefab(bool interactive)
    {
        var preview = EditorSceneManager.NewPreviewScene();
        try
        {
            GameObject root = BuildBoard(preview);
            if (root == null) return false;
            string path = PrefabPath();
            bool replacing = AssetDatabase.LoadAssetAtPath<GameObject>(path) != null;
            bool saved;
            PrefabUtility.SaveAsPrefabAsset(root, path, out saved);
            if (!saved)
            {
                Debug.LogError("[EDX Assets] Couldn't save the prefab at " + path);
                if (interactive) EditorUtility.DisplayDialog("EDX Assets: Weather Board", "Couldn't save the prefab. Check the Console.", "OK");
                return false;
            }
            Debug.Log("[EDX Assets] " + (replacing ? "Updated" : "Made") + " the prefab: " + path +
                      ". Drag it into any scene, or use EDX Assets > Weather Board > Create Weather Board.");
            return true;
        }
        finally
        {
            EditorSceneManager.ClosePreviewScene(preview);
        }
    }

    // ------------------------------------------------------------ the board itself

    /// Builds one complete, wired board in the given scene and returns its root.
    private static GameObject BuildBoard(UnityEngine.SceneManagement.Scene scene)
    {
        _font = LoadFont();

        // Root: world-space canvas set up the way VRChat needs
        var root = new GameObject("E_DX Weather Board", typeof(RectTransform));
        UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(root, scene);
        root.layer = 0;   // Default: the UI layer can't be clicked in VRChat

        var layoutMarker = new GameObject(LayoutMarkerPrefix + LayoutVersion);
        layoutMarker.tag = "EditorOnly";   // never uploaded
        layoutMarker.SetActive(false);
        layoutMarker.transform.SetParent(root.transform, false);
        var rootRect = (RectTransform)root.transform;
        rootRect.sizeDelta = new Vector2(Width, Height);
        rootRect.localScale = Vector3.one * MetresPerPixel;

        var canvas = root.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.WorldSpace;
        var scaler = root.AddComponent<CanvasScaler>();
        scaler.dynamicPixelsPerUnit = 10f;   // sharp text in world space
        root.AddComponent<GraphicRaycaster>();
        root.AddComponent<VRCUiShape>();

        // Layout (top-left origin, y grows downwards)
        Img(root, "Background", 0, 0, Width, Height, Background, true);
        var accent = Img(root, "Accent Bar", 0, 0, 14, Height, Rose, false);

        Txt(root, "Title", 40, 18, 500, 40, "E_DX WEATHER", 28, Rose, TextAnchor.MiddleLeft, FontStyle.Bold);
        var updated = Txt(root, "Updated", 400, 18, 760, 40, "", 22, TextDim, TextAnchor.MiddleRight);   // holds the Open-Meteo credit
        var place = Txt(root, "Place", 40, 70, 1120, 76, "Loading...", 62, TextMain, TextAnchor.MiddleLeft, FontStyle.Bold);
        var temp = Txt(root, "Temperature", 36, 140, 400, 200, "--", 170, TextMain, TextAnchor.MiddleLeft);
        // The big number keeps its size: Best Fit shrank it (Unity measures the font's full line height)
        temp.resizeTextForBestFit = false;
        temp.horizontalOverflow = HorizontalWrapMode.Overflow;
        temp.verticalOverflow = VerticalWrapMode.Overflow;
        var desc = Txt(root, "Description", 450, 160, 710, 66, "", 52, Rose, TextAnchor.MiddleLeft);
        var highLow = Txt(root, "High Low", 450, 230, 710, 50, "", 38, TextMain, TextAnchor.MiddleLeft);
        var clock = Txt(root, "Local Time", 450, 284, 710, 44, "", 32, TextDim, TextAnchor.MiddleLeft);
        var details = Txt(root, "Details", 40, 350, 1120, 46, "", 32, TextMain, TextAnchor.MiddleLeft);

        // 3-day forecast cards
        var dayTexts = new Text[3];
        var dayTemps = new Text[3];
        var dayDescs = new Text[3];
        var dayAccents = new Image[3];
        for (int i = 0; i < 3; i++)
        {
            float x = 40 + i * 380;
            var card = Img(root, "Forecast " + (i + 1), x, 412, 360, 180, Panel, false);
            dayAccents[i] = Img(card.gameObject, "Accent", 0, 0, 360, 8, Rose, false);
            dayTexts[i] = Txt(card.gameObject, "Day", 20, 18, 320, 44, "", 34, Rose, TextAnchor.MiddleLeft, FontStyle.Bold);
            dayTemps[i] = Txt(card.gameObject, "Temps", 20, 66, 320, 54, "", 42, TextMain, TextAnchor.MiddleLeft);
            dayDescs[i] = Txt(card.gameObject, "Description", 20, 124, 320, 40, "", 28, TextDim, TextAnchor.MiddleLeft);
        }

        // Board component (this also assigns its Udon program), then buttons that call into it
        var board = root.AddUdonSharpComponent<EDXWeatherBoard>();
        UdonBehaviour backing = UdonSharpEditorUtility.GetBackingUdonBehaviour(board);
        if (backing == null || backing.programSource == null)
        {
            Debug.LogError("[EDX Assets] The Udon program wasn't assigned. Let UdonSharp finish compiling, then try again.");
            Object.DestroyImmediate(root);
            return null;
        }

        var cityButtons = new GameObject[6];
        var cityTexts = new Text[6];
        var cityImages = new Image[6];
        for (int i = 0; i < 6; i++)
        {
            float x = 40 + i * 188;
            cityButtons[i] = Btn(root, "Place " + (i + 1), x, 614, 180, 66, "Place " + (i + 1), 28, backing, "_SelectCity" + i,
                out cityTexts[i], out cityImages[i]);
        }

        Text unused;
        Image unusedImg;
        Btn(root, "My Location Button", 40, 700, 220, 66, "My location", 30, backing, "_NearMe", out unused, out unusedImg);
        Btn(root, "Refresh Button", 270, 700, 200, 66, "Refresh", 30, backing, "_RefreshButton", out unused, out unusedImg);
        Text unitsText;
        Btn(root, "Units Button", 480, 700, 120, 66, "°C", 32, backing, "_ToggleUnits", out unitsText, out unusedImg);
        var status = Txt(root, "Status", 620, 694, 540, 82, "", 24, TextDim, TextAnchor.MiddleRight);
        var locationNote = Txt(root, "Location Note", 40, 782, 1120, 40, "", 22, TextDim, TextAnchor.MiddleLeft);

        // Wire the fields (Edit Mode: the C# component holds the saved data)
        board.placeText = place;
        board.tempText = temp;
        board.descText = desc;
        board.detailsText = details;
        board.highLowText = highLow;
        board.clockText = clock;
        board.updatedText = updated;
        board.statusText = status;
        board.unitsButtonText = unitsText;
        board.locationNoteText = locationNote;
        board.accentBar = accent;
        board.forecastDayTexts = dayTexts;
        board.forecastTempTexts = dayTemps;
        board.forecastDescTexts = dayDescs;
        board.forecastAccents = dayAccents;
        board.cityButtons = cityButtons;
        board.cityButtonTexts = cityTexts;
        board.cityButtonImages = cityImages;
        EditorUtility.SetDirty(board);
        return root;
    }

    // ------------------------------------------------------------ program asset

    private static string FindBoardScriptPath()
    {
        foreach (string guid in AssetDatabase.FindAssets("EDXWeatherBoard t:MonoScript"))
        {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            var ms = AssetDatabase.LoadAssetAtPath<MonoScript>(path);
            if (ms != null && ms.GetClass() == typeof(EDXWeatherBoard)) return path;
        }
        return null;
    }

    private static UdonSharpProgramAsset EnsureProgramAsset(bool interactive)
    {
        var existing = UdonSharpEditorUtility.GetUdonSharpProgramAsset(typeof(EDXWeatherBoard));
        if (existing != null) return existing;

        string scriptPath = FindBoardScriptPath();
        MonoScript script = scriptPath == null ? null : AssetDatabase.LoadAssetAtPath<MonoScript>(scriptPath);
        if (script == null)
        {
            if (interactive)
                EditorUtility.DisplayDialog("EDX Assets: Weather Board", "EDXWeatherBoard.cs wasn't found or has compile errors. Check the Console.", "OK");
            return null;
        }

        string assetPath = Path.ChangeExtension(scriptPath, ".asset").Replace('\\', '/');
        var asset = AssetDatabase.LoadAssetAtPath<UdonSharpProgramAsset>(assetPath);
        if (asset == null)
        {
            asset = ScriptableObject.CreateInstance<UdonSharpProgramAsset>();
            asset.sourceCsScript = script;
            AssetDatabase.CreateAsset(asset, assetPath);
            AssetDatabase.ImportAsset(assetPath, ImportAssetOptions.ForceSynchronousImport);
            Debug.Log("[EDX Assets] Created UdonSharp program asset: " + assetPath);
        }
        UdonSharpCompilerV1.CompileSync();

        // UdonSharp may need a moment to notice a brand-new program asset: the caller queues a retry
        return UdonSharpEditorUtility.GetUdonSharpProgramAsset(typeof(EDXWeatherBoard)) != null ? asset : null;
    }

    // ------------------------------------------------------------ UI helpers

    private static Font LoadFont()
    {
        Font f = null;
        try { f = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); } catch { }
        if (f == null)
        {
            try { f = Resources.GetBuiltinResource<Font>("Arial.ttf"); } catch { }
        }
        return f;
    }

    private static RectTransform Rect(GameObject parent, string name, float x, float y, float w, float h)
    {
        var go = new GameObject(name, typeof(RectTransform));
        go.layer = parent.layer;
        var rt = (RectTransform)go.transform;
        rt.SetParent(parent.transform, false);
        rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0f, 1f);
        rt.anchoredPosition = new Vector2(x, -y);
        rt.sizeDelta = new Vector2(w, h);
        return rt;
    }

    private static Image Img(GameObject parent, string name, float x, float y, float w, float h, Color color, bool raycast)
    {
        var img = Rect(parent, name, x, y, w, h).gameObject.AddComponent<Image>();
        img.color = color;
        img.raycastTarget = raycast;   // the background blocks clicks passing through the board
        return img;
    }

    private static Text Txt(GameObject parent, string name, float x, float y, float w, float h, string text, int size,
        Color color, TextAnchor align, FontStyle style = FontStyle.Normal)
    {
        var t = Rect(parent, name, x, y, w, h).gameObject.AddComponent<Text>();
        t.font = _font;
        t.text = text;
        t.fontSize = size;
        t.fontStyle = style;
        t.color = color;
        t.alignment = align;
        t.horizontalOverflow = HorizontalWrapMode.Wrap;
        t.verticalOverflow = VerticalWrapMode.Truncate;
        t.resizeTextForBestFit = true;   // long place names shrink instead of being cut off
        t.resizeTextMinSize = Mathf.Max(10, size / 2);
        t.resizeTextMaxSize = size;
        t.raycastTarget = false;
        t.supportRichText = false;   // weather text is shown as typed: tags like <size> in the data can't restyle the board
        return t;
    }

    private static GameObject Btn(GameObject parent, string name, float x, float y, float w, float h, string label, int size,
        UdonBehaviour target, string eventName, out Text labelText, out Image image)
    {
        image = Img(parent, name, x, y, w, h, ButtonColor, true);
        var button = image.gameObject.AddComponent<Button>();
        button.navigation = new Navigation { mode = Navigation.Mode.None };   // stops movement keys driving the UI
        button.targetGraphic = image;
        var colors = button.colors;
        colors.highlightedColor = new Color(1.25f, 1.15f, 1.2f);
        colors.pressedColor = new Color(0.8f, 0.7f, 0.75f);
        button.colors = colors;
        // Udon has no AddListener: wire a persistent OnClick -> UdonBehaviour.SendCustomEvent(eventName)
        UnityEventTools.AddStringPersistentListener(button.onClick, new UnityAction<string>(target.SendCustomEvent), eventName);
        labelText = Txt(image.gameObject, "Label", 0, 0, w, h, label, size, TextMain, TextAnchor.MiddleCenter);
        return image.gameObject;
    }

    private static void PlaceInFrontOfSceneCamera(Transform t)
    {
        var view = SceneView.lastActiveSceneView;
        if (view == null)
        {
            t.position = new Vector3(0f, 1.6f, 2f);
            return;
        }
        Vector3 pos = view.pivot;
        pos.y = Mathf.Max(pos.y, 1.6f);   // roughly eye height
        t.position = pos;
        // Canvas front faces -Z, so the board's +Z points away from the camera
        Vector3 forward = view.camera != null ? view.camera.transform.forward : Vector3.forward;
        forward.y = 0f;
        if (forward.sqrMagnitude > 0.001f) t.rotation = Quaternion.LookRotation(forward.normalized, Vector3.up);
    }

    private static void EnsureEventSystem()
    {
        if (Object.FindObjectOfType<EventSystem>() != null) return;
        var es = new GameObject("EventSystem", typeof(EventSystem), typeof(StandaloneInputModule));
        Undo.RegisterCreatedObjectUndo(es, "Create EventSystem");
    }
}
#endif
