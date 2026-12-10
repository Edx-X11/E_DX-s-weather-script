// Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
//
// The Windows app: a small native window (WebView2, built into Windows 10 and 11)
// that shows the same board page as the Edge version in ../desktop-app/index.html.
// The page keeps its own Content-Security-Policy, so it can still only talk to the
// three weather hosts. This file only adds the window and two safety rules:
//   - the window can't be navigated away from the board, and
//   - links (the Open-Meteo credit) open in your normal browser, https only.

// No console window behind the app in release builds.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use tauri::webview::NewWindowResponse;
use tauri::{AppHandle, Url, WebviewUrl, WebviewWindowBuilder};
use tauri_plugin_opener::OpenerExt;

/// True for the app's own bundled page (tauri.localhost on Windows).
fn is_app_page(url: &Url) -> bool {
    match url.scheme() {
        "tauri" => true,
        "http" | "https" => url.host_str() == Some("tauri.localhost"),
        _ => false,
    }
}

/// Opens a link in the user's normal browser. Only https links are allowed.
fn open_in_browser(app: &AppHandle, url: &Url) {
    if url.scheme() == "https" {
        let _ = app.opener().open_url(url.as_str(), None::<&str>);
    }
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .setup(|app| {
            let nav = app.handle().clone();
            let popup = app.handle().clone();
            WebviewWindowBuilder::new(app, "main", WebviewUrl::App("index.html".into()))
                .title("E_DX Weather")
                .inner_size(900.0, 660.0)
                .min_inner_size(450.0, 330.0)
                .on_navigation(move |url| {
                    if is_app_page(url) {
                        true
                    } else {
                        open_in_browser(&nav, url);
                        false
                    }
                })
                .on_new_window(move |url, _features| {
                    open_in_browser(&popup, &url);
                    NewWindowResponse::Deny
                })
                .build()?;
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("EDX Live Weather couldn't start");
}
