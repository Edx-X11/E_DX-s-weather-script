// Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// Editor tool for E_DX's Weather Board.
//   Tools > E_DX > Weather Board > Create Weather Board   (also GameObject > E_DX > Weather Board)
// Builds a world-space canvas set up for VRChat (VRC UI Shape, Default layer,
// no button navigation), adds the EDXWeatherBoard Udon script and wires every
// field and button. It also creates the script's UdonSharp program asset.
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

    private static readonly Color Background = new Color32(0x16, 0x0C, 0x12, 0xF2);
    private static readonly Color Panel = new Color32(0x24, 0x13, 0x1B, 0xFF);
    private static readonly Color Rose = new Color32(0xE7, 0xA3, 0xAD, 0xFF);
    private static readonly Color TextMain = new Color32(0xF1, 0xDF, 0xE3, 0xFF);
    private static readonly Color TextDim = new Color32(0xB9, 0xA0, 0xA7, 0xFF);
    private static readonly Color ButtonColor = new Color32(0x33, 0x1A, 0x26, 0xFF);

    private static Font _font;

    // Make the program asset as soon as the package is imported, so the first
    // "Create" click doesn't have to wait for UdonSharp to compile.
    static EDXWeatherBoardBuilder()
    {
        EditorApplication.delayCall += () => EnsureProgramAsset(false);
    }

    [MenuItem("Tools/E_DX/Weather Board/Create Weather Board", false, 0)]
    [MenuItem("GameObject/E_DX/Weather Board", false, 10)]
    public static void CreateBoard()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode)
        {
            EditorUtility.DisplayDialog("E_DX Weather Board", "Leave Play Mode first.", "OK");
            return;
        }
        if (EnsureProgramAsset(true) == null) return;

        _font = LoadFont();

        // Root: world-space canvas set up the way VRChat needs
        var root = new GameObject("E_DX Weather Board", typeof(RectTransform));
        Undo.RegisterCreatedObjectUndo(root, "Create E_DX Weather Board");
        root.layer = 0;   // Default: the UI layer can't be clicked in VRChat
        var rootRect = (RectTransform)root.transform;
        rootRect.sizeDelta = new Vector2(Width, Height);
        rootRect.localScale = Vector3.one * MetresPerPixel;
        PlaceInFrontOfSceneCamera(root.transform);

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

        // Board component, then buttons that call into it
        var board = UdonSharpUndo.AddComponent<EDXWeatherBoard>(root);
        UdonBehaviour backing = UdonSharpEditorUtility.GetBackingUdonBehaviour(board);
        if (backing == null || backing.programSource == null)
        {
            Debug.LogError("[E_DX Weather Board] The Udon program wasn't assigned. Let UdonSharp finish compiling, then try again.");
            return;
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
        Undo.RecordObject(board, "Wire E_DX Weather Board");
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
        PrefabUtility.RecordPrefabInstancePropertyModifications(board);

        EnsureEventSystem();
        EditorSceneManager.MarkSceneDirty(root.scene);
        Selection.activeGameObject = root;
        EditorGUIUtility.PingObject(root);
        Debug.Log("[E_DX Weather Board] Created. For 'My location', paste your Cloudflare worker URL into Location Url on the board. Then press Play (ClientSim) or Build & Test.");
    }

    [MenuItem("Tools/E_DX/Weather Board/Open Weather Data Page", false, 20)]
    public static void OpenDataPage()
    {
        Application.OpenURL("https://edx-x11.github.io/E_DX-s-weather-script/");
    }

    // ------------------------------------------------------------ program asset

    private static UdonSharpProgramAsset EnsureProgramAsset(bool interactive)
    {
        var existing = UdonSharpEditorUtility.GetUdonSharpProgramAsset(typeof(EDXWeatherBoard));
        if (existing != null) return existing;

        MonoScript script = null;
        string scriptPath = null;
        foreach (string guid in AssetDatabase.FindAssets("EDXWeatherBoard t:MonoScript"))
        {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            var ms = AssetDatabase.LoadAssetAtPath<MonoScript>(path);
            if (ms != null && ms.GetClass() == typeof(EDXWeatherBoard))
            {
                script = ms;
                scriptPath = path;
                break;
            }
        }
        if (script == null)
        {
            if (interactive)
                EditorUtility.DisplayDialog("E_DX Weather Board", "EDXWeatherBoard.cs wasn't found or has compile errors. Check the Console.", "OK");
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
            Debug.Log("[E_DX Weather Board] Created UdonSharp program asset: " + assetPath);
        }
        UdonSharpCompilerV1.CompileSync();

        if (UdonSharpEditorUtility.GetUdonSharpProgramAsset(typeof(EDXWeatherBoard)) == null)
        {
            if (interactive)
                EditorUtility.DisplayDialog("E_DX Weather Board",
                    "The Udon program asset was just created and UdonSharp is still picking it up. Wait a moment, then use the menu again.", "OK");
            return null;
        }
        return asset;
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
