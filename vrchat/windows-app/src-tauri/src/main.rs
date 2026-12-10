// Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
//
// The Windows app: a small native window (WebView2, built into Windows 10 and 11)
// that shows the same board page as the Edge version in ../desktop-app/index.html.
// The page keeps its own Content-Security-Policy, so it can still only talk to the
// three weather hosts. This file only adds the window and two safety rules:
//   - the window can't be navigated away from the board, and
//   - links (the Open-Meteo credit) open in your normal browser, https only.
// If anything it needs is missing (usually the WebView2 Runtime), it shows a
// friendly error box instead of vanishing.

// No console window behind the app in release builds.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use tauri::webview::NewWindowResponse;
use tauri::{AppHandle, Url, WebviewUrl, WebviewWindowBuilder};
use tauri_plugin_opener::OpenerExt;

const ERROR_TITLE: &str = "EDX Live Weather: something went missing";
const ISSUES_URL: &str = "https://github.com/Edx-X11/E_DX-s-weather-script/issues";

/// The error box shown when the app can't start or crashes.
fn error_text(detail: &str) -> String {
    format!(
        "E_DX stole your cookie, and E_DX broke something. Run!\n\n\
         EDX Live Weather couldn't start because something it needs is missing \
         or broken:\n\n    {detail}\n\n\
         How to fix it:\n\
         \u{2022} Usually it's the Microsoft Edge WebView2 Runtime. Install it from \
         Microsoft (search for \"WebView2 Runtime\"), then open the app again.\n\
         \u{2022} Or reinstall EDX Live Weather with the setup .exe or .msi.\n\n\
         Still broken? Tell E_DX at {ISSUES_URL}"
    )
}

/// Shows a native Windows message box (works even when no window could be made).
#[cfg(windows)]
fn show_error(detail: &str) {
    use windows_sys::Win32::UI::WindowsAndMessaging::{MessageBoxW, MB_ICONERROR, MB_OK};
    let wide = |s: &str| {
        s.encode_utf16()
            .chain(std::iter::once(0))
            .collect::<Vec<u16>>()
    };
    let text = wide(&error_text(detail));
    let title = wide(ERROR_TITLE);
    unsafe {
        MessageBoxW(
            std::ptr::null_mut(),
            text.as_ptr(),
            title.as_ptr(),
            MB_OK | MB_ICONERROR,
        );
    }
}

#[cfg(not(windows))]
fn show_error(detail: &str) {
    eprintln!("{ERROR_TITLE}\n\n{}", error_text(detail));
}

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
    // Crashes get the same friendly box instead of the app silently disappearing.
    std::panic::set_hook(Box::new(|info| {
        let detail = info
            .payload()
            .downcast_ref::<&str>()
            .map(|s| s.to_string())
            .or_else(|| info.payload().downcast_ref::<String>().cloned())
            .unwrap_or_else(|| "an unexpected crash".to_string());
        show_error(&detail);
    }));

    // Check for WebView2 before Tauri starts, so a missing or broken runtime gets
    // the friendly box rather than a bare "Error" window.
    if let Err(e) = tauri::webview_version() {
        show_error(&format!("the Microsoft Edge WebView2 Runtime ({e})"));
        std::process::exit(1);
    }

    let result = tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .setup(|app| {
            let nav = app.handle().clone();
            let popup = app.handle().clone();
            WebviewWindowBuilder::new(app, "main", WebviewUrl::App("index.html".into()))
                .title("EDX Live Weather")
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
        .run(tauri::generate_context!());

    if let Err(e) = result {
        show_error(&e.to_string());
        std::process::exit(1);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn url(s: &str) -> Url {
        Url::parse(s).expect("test URL should parse")
    }

    #[test]
    fn the_board_page_is_allowed() {
        assert!(is_app_page(&url("http://tauri.localhost/index.html")));
        assert!(is_app_page(&url("https://tauri.localhost/")));
        assert!(is_app_page(&url("tauri://localhost/index.html")));
    }

    #[test]
    fn other_sites_are_blocked() {
        for bad in [
            "https://example.com/",
            "https://open-meteo.com/",
            "http://tauri.localhost.evil.example/",
            "https://evil.example/?next=tauri.localhost",
            "https://evil.example/tauri.localhost",
            "file:///C:/Windows/System32/",
            "javascript:alert(1)",
            "data:text/html,hi",
            "ftp://tauri.localhost/",
        ] {
            assert!(!is_app_page(&url(bad)), "should be blocked: {bad}");
        }
    }

    #[test]
    fn the_error_box_says_what_broke() {
        let text = error_text("WebView2 Runtime not found");
        assert!(text.starts_with("E_DX stole your cookie, and E_DX broke something. Run!"));
        assert!(text.contains("WebView2 Runtime not found"));
        assert!(text.contains(ISSUES_URL));
        assert!(!text.contains("{detail}") && !text.contains("{ISSUES_URL}"));
    }
}
